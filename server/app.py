"""KidSafe API: query-scoped authorization and serialized SQLite write transactions."""
import asyncio
import base64
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from datetime import date, datetime, timezone, timedelta
from io import StringIO
import json
import csv
import ipaddress
from pathlib import Path
import secrets
import time
from uuid import uuid4
from zoneinfo import ZoneInfo

from fastapi import Depends, FastAPI, HTTPException, Query, Request, Response, WebSocket, WebSocketDisconnect
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.exceptions import RequestValidationError
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.responses import JSONResponse
from sqlalchemy import select, delete, func, text
from sqlalchemy.exc import IntegrityError

from .config import Settings
from .audit_summary import summarize_audit
from .database import Database
from .models import Account, Audit, Batch, Child, ChildTask, Command, Device, DeviceToken, Enrollment, HolidayCredit, RequestNote, Session, TimeDecision, Transfer
from .qr import qr_svg_data_uri
from .schemas import AckInput, AllocationInput, ChangePasswordInput, ChildAccountInput, ChildInput, CommandInput, Consent, Enroll, EventBatch, EyeBreakInput, Heartbeat, Login, MoreTimeRequest, PolicyInput, Refresh, TaskCompleteInput, TaskCreateInput, TaskSubmitInput, TotpCodeInput, TotpDisableInput, TotpLoginInput, TransferInput, UninstallAuthorizeInput, domain
from .schemas import ChildPasswordInput, DeclineRequest, DOMAIN_INPUT_ERROR, Register, WebRuleChange, website_domain
from .security import Crypto, canonical, digest, password_hash, password_needs_rehash, password_verify, secret, totp_secret, totp_uri, totp_verify


def now():
    return int(time.time())


def stamp(epoch=None):
    return datetime.fromtimestamp(now() if epoch is None else epoch, timezone.utc).isoformat()


def uid():
    return str(uuid4())


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    database = Database(settings.database_url)
    crypto = Crypto(settings.encryption_key, settings.signing_seed)
    database.migrate()
    with database.session() as db:
        db.execute(text('BEGIN IMMEDIATE'))
        # Upgrade early lab audit rows without changing their meaning.
        for model, fields in ((Audit, ("ip", "old", "new")), (Enrollment, ("consent_ip",))):
            for record in db.scalars(select(model)):
                for field in fields:
                    value = getattr(record, field)
                    try:
                        crypto.decrypt(value)
                    except Exception as exc:
                        try:
                            if field in ("old", "new"):
                                json.loads(value)
                            elif value not in ("unknown", "testclient"):
                                ipaddress.ip_address(value)
                        except ValueError:
                            raise ValueError("Stored audit data cannot be decrypted with the configured key") from exc
                        setattr(record, field, crypto.encrypt(value))
        # New signed fields require a new version: an existing agent correctly
        # rejects changed content carrying the same policy version.
        for child in db.scalars(select(Child).where(Child.deleted == False)):
            old = json.loads(child.policy)
            daily_limit = min(old['weekday_quota_sec'], old['weekend_quota_sec'])
            upgrade_quota = ('entertainment_quota_sec' not in old or 'entertainment_apps' not in old
                             or old['entertainment_quota_sec'] > daily_limit)
            if upgrade_quota or 'app_groups' not in old:
                upgraded = PolicyInput.model_validate({
                    **old, 'entertainment_quota_sec': min(old.get('entertainment_quota_sec', 3600), daily_limit)
                }).model_dump()
                child.policy, child.version = json.dumps(upgraded, ensure_ascii=False), child.version + 1
                action = 'upgrade_entertainment_policy' if upgrade_quota else 'upgrade_app_groups'
                db.add(Audit(id=uid(), child_id=child.id, actor='system', ts=stamp(), action=action,
                             ip=crypto.encrypt('unknown'), old=crypto.encrypt(json.dumps(old, ensure_ascii=False)),
                             new=crypto.encrypt(json.dumps(upgraded, ensure_ascii=False))))
        if db.execute(text("INSERT OR IGNORE INTO schema_versions(version) VALUES (4)")).rowcount:
            for child in db.scalars(select(Child).where(Child.deleted == False)):
                old = json.loads(child.policy)
                categories = old.get('blocked_categories', ['age_inappropriate'])
                if 'age_inappropriate' in categories and 'shopping' not in categories:
                    updated = {**old, 'blocked_categories': [*categories, 'shopping']}
                    child.policy = json.dumps(updated, ensure_ascii=False)
                    child.version += 1
                    db.add(Audit(id=uid(), child_id=child.id, actor='system', ts=stamp(), action='upgrade_web_categories',
                                 ip=crypto.encrypt('unknown'), old=crypto.encrypt(json.dumps(old)),
                                 new=crypto.encrypt(child.policy)))
    rate_windows = defaultdict(deque)
    totp_challenges: dict[str, dict] = {}
    sockets: dict[str, WebSocket] = {}
    category_path = Path(__file__).resolve().parents[1] / "docs" / "data" / "domain_categories.csv"
    category_rows = list(csv.DictReader(category_path.open(encoding="utf-8-sig"))) if category_path.exists() else []

    def retention():
        cutoff = stamp(now() - 90 * 86400)
        with database.session() as db:
            db.execute(text("DELETE FROM events WHERE ts < :cutoff"), {"cutoff": cutoff})
            db.execute(delete(TimeDecision).where(TimeDecision.request_ts < cutoff))
            db.execute(delete(RequestNote).where(RequestNote.request_ts < cutoff))
            db.execute(delete(ChildTask).where(ChildTask.created_at < cutoff))
            expired_credits = select(HolidayCredit.child_id).where(HolidayCredit.day < cutoff[:10])
            for child in db.scalars(select(Child).where(Child.id.in_(expired_credits))):
                child.version += 1
            db.execute(delete(HolidayCredit).where(HolidayCredit.day < cutoff[:10]))
            db.execute(delete(Batch).where(Batch.created < now() - 90 * 86400))
            db.execute(delete(Audit).where(Audit.ts < cutoff))
            db.execute(delete(Session).where(Session.expires < now()))
            # An expired refresh verifier remains cleanup-only until device erasure:
            # a long-offline machine must still retrieve a pending deletion.
            for token in db.scalars(select(DeviceToken).where(DeviceToken.expires < now())):
                device = db.get(Device, token.device_id)
                if token.kind != "refresh" or not device or device.deleted_ack:
                    db.delete(token)
            db.execute(delete(Enrollment).where(Enrollment.expires < now()))
            db.execute(delete(Command).where(Command.created < now() - 90 * 86400, Command.ack == True))
            for command in db.scalars(select(Command).where(Command.created < now() - 90 * 86400)):
                if json.loads(command.payload)["type"] not in ("delete_data", "reduce_budget"):
                    db.delete(command)
            cutoff_day = (datetime.now(timezone.utc) - timedelta(days=89)).date().isoformat()
            for device in db.scalars(select(Device)):
                usage = json.loads(device.usage)
                kept = {day: value for day, value in usage.items() if day >= cutoff_day}
                if kept != usage:
                    device.usage = json.dumps(kept)
                observed = json.loads(device.observed_apps)
                fresh = [item for item in observed if item.get("last_seen", 0) >= now() - 30 * 86400]
                if fresh != observed:
                    device.observed_apps = json.dumps(fresh, ensure_ascii=False)
            for transfer in db.scalars(select(Transfer).where(Transfer.applied == True)):
                if not db.scalar(select(Command.id).where(Command.key.in_([f"transfer:{transfer.id}", f"return:{transfer.id}"]))):
                    db.delete(transfer)

    @asynccontextmanager
    async def lifespan(_):
        async def clean():
            while True:
                await asyncio.to_thread(retention)
                await asyncio.sleep(3600)
        task = asyncio.create_task(clean())
        yield
        task.cancel()
        try:
            await task
        except asyncio.CancelledError:
            pass
        database.engine.dispose()

    app = FastAPI(title="KidSafe", version="1.0.0", lifespan=lifespan)
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=list(settings.allowed_hosts))
    app.state.database = database
    app.state.crypto = crypto
    app.state.settings = settings
    app.state.retention = retention

    @app.middleware("http")
    async def protect(request, call_next):
        if request.url.path.startswith("/api/"):
            identity = request.client.host if request.client else "unknown"
            bucket = "signup" if request.url.path == "/api/auth/register" else "auth" if request.url.path in ("/api/auth/login", "/api/auth/login/totp", "/api/device/enroll", "/api/device/refresh", "/api/device/uninstall-authorize") else "api"
            key = (identity, bucket)
            queue = rate_windows[key]
            current = now()
            while queue and queue[0] < current - 60:
                queue.popleft()
            if len(queue) >= ({"signup": 10, "auth": 30}.get(bucket, 300)):
                return Response("Rate limit exceeded", status_code=429, headers={"Retry-After": "60"})
            queue.append(current)
            # Bound dormant IP state; proxy headers are intentionally not trusted.
            if len(rate_windows) > 10000:
                for old in list(rate_windows):
                    if not rate_windows[old] or rate_windows[old][-1] < current - 60:
                        del rate_windows[old]
        response = await call_next(request)
        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "same-origin"
        response.headers["Content-Security-Policy"] = "default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'"
        response.headers["Strict-Transport-Security"] = "max-age=31536000"
        return response

    def db_session(request: Request):
        with database.session() as db:
            if request.method not in ("GET", "HEAD", "OPTIONS"):
                db.execute(text("BEGIN IMMEDIATE"))
            yield db

    def begin_write(db):
        # Lock before reading state; this avoids double enrollment, grant, refresh and transfer races.
        if not db.in_transaction():
            db.execute(text("BEGIN IMMEDIATE"))

    def account(request: Request, db=Depends(db_session)):
        token = request.cookies.get("kidsafe_session", "")
        session = db.get(Session, digest(token))
        if not session or session.expires <= now():
            raise HTTPException(401, "Authentication required")
        actor = db.get(Account, session.account_id)
        if not actor:
            raise HTTPException(401, "Authentication required")
        if request.method not in ("GET", "HEAD", "OPTIONS"):
            if digest(request.headers.get("X-CSRF-Token", "")) != session.csrf_hash:
                raise HTTPException(403, "CSRF token required")
            origin = request.headers.get("origin")
            if origin and origin.rstrip("/") != str(request.base_url).rstrip("/"):
                raise HTTPException(403, "Cross-origin mutation rejected")
        return actor

    def parent(actor=Depends(account)):
        if actor.role not in ("parent", "admin"):
            raise HTTPException(403, "Parent permission required")
        return actor

    def owned(db, actor, child_id, write=False):
        query = select(Child).where(Child.id == child_id, Child.deleted == False)
        if actor.role == "parent":
            query = query.where(Child.parent_id == actor.id)
        elif actor.role == "child-view" and not write:
            query = query.where(Child.id == actor.child_id)
        elif actor.role != "admin":
            raise HTTPException(403, "Permission denied")
        result = db.scalar(query)
        if not result:
            raise HTTPException(404, "Child not found")
        return result

    def device_auth(request: Request, db=Depends(db_session)):
        raw = request.headers.get("Authorization", "")
        token = db.get(DeviceToken, digest(raw.removeprefix("Bearer ")))
        if not raw.startswith("Bearer ") or not token or token.kind != "access" or token.expires <= now():
            raise HTTPException(401, "Device access token required")
        device = db.get(Device, token.device_id)
        if device and request.url.path == "/api/device/events" and db.get(Child, device.child_id).deleted:
            raise HTTPException(410, "Child data deleted; discard old queue")
        cleanup_route = request.url.path == "/api/device/heartbeat" or (request.url.path.startswith("/api/device/commands/") and request.url.path.endswith("/ack"))
        if not device or (device.revoked and not cleanup_route):
            raise HTTPException(401, "Device revoked")
        return device

    def _encrypt_reason(value: str) -> str:
        return f"enc:{crypto.encrypt(value)}" if value else ""

    def _decrypt_reason(value: str) -> str:
        if not value:
            return ""
        if value.startswith("enc:"):
            return crypto.decrypt(value[4:])
        return value

    def _check_preauth_csrf(request: Request):
        origin = request.headers.get("origin")
        sec_fetch = request.headers.get("sec-fetch-site")
        if sec_fetch == "cross-site":
            raise HTTPException(403, "Phiên đăng nhập đã hết hạn. Tải lại trang rồi thử lại.")
        if origin and origin.rstrip("/") != str(request.base_url).rstrip("/"):
            raise HTTPException(403, "Cross-origin mutation rejected")
        cookie = request.cookies.get("kidsafe_login_csrf", "")
        if cookie or origin or sec_fetch:
            header = request.headers.get("X-CSRF-Token", "")
            if not cookie or not secrets.compare_digest(digest(cookie), digest(header)):
                raise HTTPException(403, "Phiên đăng nhập đã hết hạn. Tải lại trang rồi thử lại.")

    def audit(db, request, actor, child_id, action, old=None, new=None):
        db.add(Audit(id=uid(), child_id=child_id, actor=actor.id, ts=stamp(),
                     ip=crypto.encrypt(request.client.host if request.client else "unknown"), action=action,
                     old=crypto.encrypt(json.dumps(old, ensure_ascii=False)), new=crypto.encrypt(json.dumps(new, ensure_ascii=False))))

    def _split_budget(total_sec, active_devices, target_id):
        if total_sec <= 0:
            return 0
        if not active_devices or len(active_devices) <= 1:
            return int(total_sec)
        if not any(d.id == target_id for d in active_devices):
            return 0
        weights = [max(0, d.weekday_sec) for d in active_devices]
        total_weight = sum(weights)
        if total_weight <= 0:
            weights = [1] * len(active_devices)
            total_weight = len(active_devices)
        shares = [(total_sec * w) // total_weight for w in weights]
        remainder = total_sec - sum(shares)
        order = sorted(range(len(active_devices)), key=lambda i: (-((total_sec * weights[i]) % total_weight), active_devices[i].id))
        for i in order[:remainder]:
            shares[i] += 1
        for d, share in zip(active_devices, shares):
            if d.id == target_id:
                return share
        return 0

    def policy_for(child, device, db):
        payload = PolicyInput.model_validate_json(child.policy).model_dump()
        if payload["holiday_dates"]:
            credits = db.scalars(select(HolidayCredit).where(HolidayCredit.device_id == device.id))
            payload["holiday_credit_sec"] = {row.day: row.seconds for row in credits if row.day in payload["holiday_dates"]}
        else:
            # Preserve the signed representation of pre-calendar policies.
            del payload["holiday_dates"]
        active_devices = sorted(
            [d for d in db.scalars(select(Device).where(Device.child_id == child.id)) if not d.revoked and not d.deleted_ack],
            key=lambda d: d.id,
        )
        ent_cap = _split_budget(payload.get("entertainment_quota_sec", 0), active_devices, device.id)
        group_caps = {
            key: _split_budget(group["quota_sec"], active_devices, device.id)
            for key, group in payload.get("app_groups", {}).items()
            if group.get("enabled", True) and group.get("mode") == "custom" and group.get("quota_sec") is not None
        }
        alloc = {"weekday_sec": device.weekday_sec, "weekend_sec": device.weekend_sec, "entertainment_sec": ent_cap}
        if group_caps:
            alloc["group_sec"] = group_caps
        payload.update(policy_id=f"{child.id}:{child.version}", version=child.version, child_id=child.id,
                       device_id=device.id, allocation=alloc,
                       offline_mode="keep_last", offline_after_days=3)
        if device.allocation_effective_date:
            payload["allocation"].update(effective_date=device.allocation_effective_date,
                                         previous_weekday_sec=device.previous_weekday_sec,
                                         previous_weekend_sec=device.previous_weekend_sec)
        payload["blocked_domains"] = sorted(set(payload["blocked_domains"]) | {row["domain"] for row in category_rows if row["category"] in payload["blocked_categories"]})
        return crypto.envelope(payload)

    def reserved(device, today):
        if device.allocation_effective_date and device.allocation_effective_date > today:
            return (max(device.weekday_sec, device.previous_weekday_sec), max(device.weekend_sec, device.previous_weekend_sec))
        return device.weekday_sec, device.weekend_sec

    def unreserved_share(policy, devices, today):
        shares = [reserved(device, today) for device in devices]
        return {"weekday_sec": max(0, policy["weekday_quota_sec"] - sum(s[0] for s in shares)),
                "weekend_sec": max(0, policy["weekend_quota_sec"] - sum(s[1] for s in shares))}

    def assign_returned_share(device, peers, policy, tomorrow):
        """Give a replacement the rights a deleted installation returned for tomorrow."""
        if device.allocation_effective_date or not any(d.deleted_ack and d.allocation_effective_date == tomorrow for d in peers):
            return
        weekday = policy["weekday_quota_sec"] - sum(reserved(d, tomorrow)[0] for d in peers)
        weekend = policy["weekend_quota_sec"] - sum(reserved(d, tomorrow)[1] for d in peers)
        if weekday > device.weekday_sec or weekend > device.weekend_sec:
            device.previous_weekday_sec, device.previous_weekend_sec = device.weekday_sec, device.weekend_sec
            device.weekday_sec, device.weekend_sec = max(device.weekday_sec, weekday), max(device.weekend_sec, weekend)
            device.allocation_effective_date = tomorrow

    def reserve_holidays(db, child, policy):
        # Owners of a cached policy can still spend a previously signed credit.
        # Keep each reservation even if a parent removes and re-adds the date.
        today = datetime.now(ZoneInfo(policy["timezone"])).date().isoformat()
        devices = db.scalars(select(Device).where(Device.child_id == child.id).order_by(Device.id)).all()
        credits = {(r.day, r.device_id): r for r in db.scalars(select(HolidayCredit).where(
            HolidayCredit.child_id == child.id, HolidayCredit.day >= today))}
        extra = max(0, policy["weekend_quota_sec"] - policy["weekday_quota_sec"])
        dates = {day for day in policy.get("holiday_dates", []) if day >= today and date.fromisoformat(day).weekday() < 5}
        for day in dates | {day for day, _ in credits}:
            available = extra - sum(row.seconds for (d, _), row in credits.items() if d == day)
            if available < 0:
                raise HTTPException(409, "Một máy còn giữ giờ ngày lễ đã cấp. Hãy giữ phần chênh lệch đã dành cho ngày đó.")
            if day not in dates or not available:
                continue
            for device in devices:
                if device.revoked or available == 0:
                    continue
                if device.allocation_effective_date and day < device.allocation_effective_date:
                    weekday, weekend = device.previous_weekday_sec, device.previous_weekend_sec
                else:
                    weekday, weekend = device.weekday_sec, device.weekend_sec
                record = credits.get((day, device.id))
                held = record.seconds if record else 0
                amount = min(available, weekend - weekday - held)
                if amount > 0:
                    if record:
                        record.seconds += amount
                    else:
                        db.add(HolidayCredit(day=day, device_id=device.id, child_id=child.id, seconds=amount))
                    available -= amount

    def tokens(db, device):
        access, refresh = secret(), secret()
        db.add_all([DeviceToken(token_hash=digest(access), device_id=device.id, kind="access", expires=now() + 900),
                    DeviceToken(token_hash=digest(refresh), device_id=device.id, kind="refresh", expires=now() + 30 * 86400)])
        return {"device_id": device.id, "child_id": device.child_id, "access_token": access,
                "refresh_token": refresh, "expires_in": 900,
                "signing_public_key": crypto.envelope({})["public_key"]}

    def make_command(db, device, kind, key, *, issued=None, **extra):
        device.sequence += 1
        issued = now() if issued is None else issued
        expires = extra.pop("expires_at", stamp(issued + 86400))
        payload = {"id": uid(), "sequence": device.sequence, "type": kind, "device_id": device.id,
                   "issued_at": stamp(issued), "expires_at": expires, **extra}
        command = Command(id=payload["id"], child_id=device.child_id, device_id=device.id, key=key,
                          payload=json.dumps(payload), created=now())
        db.add(command)
        return command

    def command_expired(payload, current):
        return (payload["type"] not in ("delete_data", "reduce_budget")
                and datetime.fromisoformat(payload["expires_at"]).timestamp() <= current)

    def reduced_seconds(row, payload):
        if row.applied_seconds is not None:
            return row.applied_seconds
        return int(payload.get("applied_seconds", payload["seconds"]))

    def pending(db, device):
        # delete_data remains deliverable until ACK even if deletion was requested while offline.
        rows = db.scalars(select(Command).where(Command.device_id == device.id, Command.ack == False).order_by(Command.created, Command.id)).all()
        valid = [json.loads(row.payload) for row in rows]
        valid.sort(key=lambda value: value["sequence"])
        current = now()
        return [crypto.envelope(value) for value in valid if not command_expired(value, current)
                and (value["type"] != "reduce_time" or device.time_reduction_supported)]

    async def push(device_id, body=None):
        socket = sockets.get(device_id)
        if socket:
            try:
                if body is None:
                    with database.session() as db:
                        device = db.get(Device, device_id)
                        body = {"commands": pending(db, device)}
                await socket.send_json(body)
            except (RuntimeError, WebSocketDisconnect):
                sockets.pop(device_id, None)

    @app.get("/health")
    def health():
        return {"status": "ok", "product": "KidSafe"}

    @app.exception_handler(RequestValidationError)
    async def invalid_input(request, error):
        if request.url.path == '/api/auth/register':
            # Do not reflect password inputs in Pydantic's default error payload.
            return JSONResponse({'detail': 'Thông tin chưa hợp lệ. Kiểm tra tên, tài khoản và mật khẩu (ít nhất 10 ký tự).'}, status_code=422)
        return await request_validation_exception_handler(request, error)

    @app.post('/api/auth/register', status_code=201)
    def register(body: Register, request: Request, db=Depends(db_session)):
        cookie = request.cookies.get('kidsafe_signup_csrf', '')
        header = request.headers.get('X-CSRF-Token', '')
        origin = request.headers.get('origin')
        if (not cookie or not secrets.compare_digest(digest(cookie), digest(header))
                or request.headers.get('sec-fetch-site') == 'cross-site'
                or (origin and origin.rstrip('/') != str(request.base_url).rstrip('/'))):
            raise HTTPException(403, 'Phiên tạo tài khoản đã hết hạn. Tải lại trang rồi thử lại.')
        if body.password != body.confirm_password:
            raise HTTPException(400, 'Hai mật khẩu chưa khớp.')
        if db.scalar(select(Account.id).where(Account.username == body.username)):
            raise HTTPException(409, 'Tên tài khoản đã được sử dụng. Hãy chọn tên khác.')
        actor = Account(id=uid(), username=body.username, display_name_enc=crypto.encrypt(body.name),
                        password=password_hash(body.password), role='parent')
        db.add(actor)
        try:
            db.flush()
        except IntegrityError:
            raise HTTPException(409, 'Tên tài khoản đã được sử dụng. Hãy chọn tên khác.')
        return {'ok': True}

    @app.post("/api/auth/login")
    def login(body: Login, request: Request, response: Response, db=Depends(db_session)):
        _check_preauth_csrf(request)
        begin_write(db)
        actor = db.scalar(select(Account).where(Account.username == body.username))
        # Consume a normal password-hash check even when the username does not exist.
        if not actor:
            password_hash(body.password if len(body.password) >= 10 else body.password + "_" * 10)
            raise HTTPException(401, "Invalid credentials")
        if actor.locked_until > now():
            raise HTTPException(423, "Account temporarily locked")
        if not password_verify(body.password, actor.password):
            actor.failures += 1
            if actor.failures >= 5:
                actor.locked_until = now() + 900
                actor.failures = 0
            db.commit()  # Failure counters must survive the HTTP exception rollback.
            raise HTTPException(401, "Invalid credentials")
        if password_needs_rehash(actor.password):
            actor.password = password_hash(body.password)
        actor.failures, actor.locked_until = 0, 0
        if actor.totp_enabled:
            if not body.totp_code:
                current = now()
                if len(totp_challenges) > 10000:
                    for old_key in [k for k, v in totp_challenges.items() if v["expires"] <= current]:
                        del totp_challenges[old_key]
                challenge = secret()
                totp_challenges[challenge] = {"account_id": actor.id, "expires": current + 300, "attempts": 0}
                return {"totp_required": True, "challenge": challenge, "expires_in": 300}
            secret_b32 = crypto.decrypt(actor.totp_secret_enc)
            step = totp_verify(secret_b32, body.totp_code, last_step=actor.totp_last_step)
            if step is None:
                actor.failures += 1
                if actor.failures >= 5:
                    actor.locked_until = now() + 900
                    actor.failures = 0
                db.commit()
                raise HTTPException(401, "Mã xác thực 6 chữ số chưa đúng hoặc đã hết hạn.")
            actor.totp_last_step = step
        token, csrf = secret(), secret()
        db.add(Session(token_hash=digest(token), account_id=actor.id, csrf_hash=digest(csrf), expires=now() + 43200))
        response.set_cookie("kidsafe_session", token, max_age=43200, secure=settings.secure_cookie, httponly=True, samesite="lax", path="/")
        return {"csrf_token": csrf, "role": actor.role, "expires_in": 43200}

    @app.post("/api/auth/login/totp")
    def login_totp(body: TotpLoginInput, request: Request, response: Response, db=Depends(db_session)):
        _check_preauth_csrf(request)
        begin_write(db)
        entry = totp_challenges.get(body.challenge)
        if not entry or entry["expires"] <= now():
            totp_challenges.pop(body.challenge, None)
            raise HTTPException(401, "Phiên xác thực 2 bước đã hết hạn. Vui lòng đăng nhập lại.")
        actor = db.get(Account, entry["account_id"])
        if not actor or not actor.totp_enabled:
            totp_challenges.pop(body.challenge, None)
            raise HTTPException(401, "Phiên xác thực 2 bước không hợp lệ.")
        if actor.locked_until > now():
            totp_challenges.pop(body.challenge, None)
            raise HTTPException(423, "Account temporarily locked")
        secret_b32 = crypto.decrypt(actor.totp_secret_enc)
        step = totp_verify(secret_b32, body.code, last_step=actor.totp_last_step)
        if step is None:
            entry["attempts"] += 1
            if entry["attempts"] >= 5:
                totp_challenges.pop(body.challenge, None)
            actor.failures += 1
            if actor.failures >= 5:
                actor.locked_until = now() + 900
                actor.failures = 0
            db.commit()
            raise HTTPException(401, "Mã xác thực 6 chữ số chưa đúng hoặc đã hết hạn.")
        totp_challenges.pop(body.challenge, None)
        actor.failures, actor.locked_until, actor.totp_last_step = 0, 0, step
        token, csrf = secret(), secret()
        db.add(Session(token_hash=digest(token), account_id=actor.id, csrf_hash=digest(csrf), expires=now() + 43200))
        response.set_cookie("kidsafe_session", token, max_age=43200, secure=settings.secure_cookie, httponly=True, samesite="lax", path="/")
        return {"csrf_token": csrf, "role": actor.role, "expires_in": 43200}

    @app.get("/api/auth/me")
    def me(actor=Depends(account)):
        return {"id": actor.id, "username": actor.username, "role": actor.role, "child_id": actor.child_id,
                "name": crypto.decrypt(actor.display_name_enc) if actor.display_name_enc else actor.username,
                "totp_enabled": bool(actor.totp_enabled)}

    @app.post("/api/auth/password")
    def change_password(body: ChangePasswordInput, request: Request, actor=Depends(account), db=Depends(db_session)):
        if actor.role == "child-view":
            raise HTTPException(403, "Parent permission required")
        if not password_verify(body.current_password, actor.password):
            raise HTTPException(401, "Mật khẩu hiện tại chưa đúng.")
        if body.new_password != body.confirm_password:
            raise HTTPException(400, "Hai mật khẩu mới chưa khớp.")
        actor.password = password_hash(body.new_password)
        current_hash = digest(request.cookies.get("kidsafe_session", ""))
        db.execute(delete(Session).where(Session.account_id == actor.id, Session.token_hash != current_hash))
        return {"ok": True}

    @app.post("/api/auth/totp/setup")
    def totp_setup(actor=Depends(parent), db=Depends(db_session)):
        if actor.totp_enabled:
            raise HTTPException(409, "Xác thực 2 bước (TOTP) đang bật. Hãy tắt trước khi tạo khóa mới.")
        raw_secret = totp_secret()
        actor.totp_secret_enc = crypto.encrypt(raw_secret)
        actor.totp_last_step = 0
        uri = totp_uri(raw_secret, actor.username)
        return {"secret": raw_secret, "otpauth_uri": uri, "qr_data_uri": qr_svg_data_uri(uri)}

    @app.post("/api/auth/totp/enable")
    def totp_enable(body: TotpCodeInput, actor=Depends(parent), db=Depends(db_session)):
        if actor.totp_enabled:
            raise HTTPException(409, "Xác thực 2 bước đã được bật.")
        if not actor.totp_secret_enc:
            raise HTTPException(400, "Chưa khởi tạo mã bí mật TOTP. Hãy bấm Thiết lập trước.")
        step = totp_verify(crypto.decrypt(actor.totp_secret_enc), body.code)
        if step is None:
            raise HTTPException(400, "Mã xác thực 6 chữ số chưa đúng hoặc đã hết hạn.")
        actor.totp_enabled = True
        actor.totp_last_step = step
        return {"totp_enabled": True}

    @app.post("/api/auth/totp/disable")
    def totp_disable(body: TotpDisableInput, actor=Depends(parent), db=Depends(db_session)):
        if not actor.totp_enabled:
            raise HTTPException(409, "Xác thực 2 bước chưa được bật.")
        if not password_verify(body.password, actor.password):
            raise HTTPException(401, "Mật khẩu hiện tại chưa đúng.")
        step = totp_verify(crypto.decrypt(actor.totp_secret_enc), body.code, last_step=actor.totp_last_step)
        if step is None:
            raise HTTPException(400, "Mã xác thực 6 chữ số chưa đúng hoặc đã hết hạn.")
        actor.totp_enabled = False
        actor.totp_secret_enc = ""
        actor.totp_last_step = 0
        return {"totp_enabled": False}

    @app.get("/api/auth/csrf")
    def csrf_token(request: Request, actor=Depends(account), db=Depends(db_session)):
        origin = request.headers.get("origin")
        if origin and origin.rstrip("/") != str(request.base_url).rstrip("/"):
            raise HTTPException(403, "Cross-origin request rejected")
        csrf = secret()
        db.get(Session, digest(request.cookies.get("kidsafe_session", ""))).csrf_hash = digest(csrf)
        return {"csrf_token": csrf}

    @app.post("/api/auth/logout")
    def logout(request: Request, response: Response, actor=Depends(account), db=Depends(db_session)):
        db.execute(delete(Session).where(Session.token_hash == digest(request.cookies.get("kidsafe_session", ""))))
        response.delete_cookie("kidsafe_session", path="/", secure=settings.secure_cookie, httponly=True, samesite="lax")
        return {"ok": True}

    @app.get("/api/children")
    def children(actor=Depends(account), db=Depends(db_session)):
        query = select(Child).where(Child.deleted == False)
        if actor.role == "parent":
            query = query.where(Child.parent_id == actor.id)
        elif actor.role == "child-view":
            query = query.where(Child.id == actor.child_id)
        return [{"id": row.id, "name": crypto.decrypt(row.name_enc), "version": row.version} for row in db.scalars(query)]

    @app.post("/api/children", status_code=201)
    def create_child(body: ChildInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = Child(id=uid(), parent_id=actor.id, name_enc=crypto.encrypt(body.name), policy=PolicyInput().model_dump_json())
        db.add(child)
        audit(db, request, actor, child.id, "create_child", new={"id": child.id})
        return {"id": child.id, "name": body.name}

    @app.patch("/api/children/{child_id}")
    def rename_child(child_id: str, body: ChildInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        old_name = crypto.decrypt(child.name_enc)
        if old_name != body.name:
            child.name_enc = crypto.encrypt(body.name)
            audit(db, request, actor, child.id, "rename_child", old={"name": old_name}, new={"name": body.name})
        return {"id": child.id, "name": body.name}

    @app.get("/api/children/{child_id}/policy")
    def read_policy(child_id: str, actor=Depends(account), db=Depends(db_session)):
        child = owned(db, actor, child_id)
        policy = PolicyInput.model_validate_json(child.policy).model_dump()
        domains = set(policy['blocked_domains']) | {row['domain'] for row in category_rows if row['category'] in policy['blocked_categories']}
        apps = {rule['name'].casefold() for rule in policy['apps']} | set(policy['entertainment_apps'])
        apps.update(rule['name'].casefold() for group in policy['app_groups'].values() for rule in group['apps'])
        active_pause = child.pause_until if child.pause_until > now() else 0
        return {"version": child.version, "policy": policy,
                "preferences": {"eye_break_enabled": bool(child.eye_break_enabled), "pause_until": active_pause},
                "stats": {"controlled_app_count": len(apps), "blocked_domain_count": len(domains)}}

    def child_login(db, child_id):
        return db.scalar(select(Account).where(Account.child_id == child_id, Account.role == "child-view"))

    @app.get("/api/children/{child_id}/account")
    def read_child_account(child_id: str, actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id, True)
        target = child_login(db, child_id)
        return {"username": target.username if target else None}

    @app.post("/api/children/{child_id}/account", status_code=201)
    def create_child_account(child_id: str, body: ChildAccountInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id, True)
        if db.scalar(select(Account).where(Account.username == body.username)):
            raise HTTPException(409, "Username already exists")
        if child_login(db, child_id):
            raise HTTPException(409, "Child-view account already exists")
        result = Account(id=uid(), username=body.username, password=password_hash(body.password), role="child-view", child_id=child_id)
        db.add(result)
        audit(db, request, actor, child_id, "create_child_account", new={"account_id": result.id, "username": result.username})
        return {"id": result.id, "username": result.username, "role": result.role}

    @app.put("/api/children/{child_id}/account/password")
    def reset_child_password(child_id: str, body: ChildPasswordInput, request: Request,
                             actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id, True)
        target = child_login(db, child_id)
        if not target:
            raise HTTPException(404, "Hồ sơ này chưa có tài khoản đăng nhập cho con.")
        target.password = password_hash(body.password)
        target.failures = target.locked_until = 0
        db.execute(delete(Session).where(Session.account_id == target.id))
        audit(db, request, actor, child_id, "reset_child_password",
              new={"username": target.username, "sessions_revoked": True})
        return {"username": target.username}

    @app.get("/api/children/deletions")
    def deletion_summary(actor=Depends(parent), db=Depends(db_session)):
        deleted = select(Child.id).where(Child.deleted == True)
        if actor.role == "parent":
            deleted = deleted.where(Child.parent_id == actor.id)
        pending_count = db.scalar(select(func.count(Device.id)).where(
            Device.child_id.in_(deleted), Device.deleted_ack == False))
        return {"pending_devices": pending_count}

    @app.get("/api/children/{child_id}/deletion-status")
    def deletion_status(child_id: str, actor=Depends(parent), db=Depends(db_session)):
        query = select(Child).where(Child.id == child_id)
        if actor.role != "admin":
            query = query.where(Child.parent_id == actor.id)
        record = db.scalar(query)
        if not record:
            raise HTTPException(404, "Child not found")
        devices = db.scalars(select(Device).where(Device.child_id == child_id)).all()
        return {"server_deleted": record.deleted, "pending_devices": [d.id for d in devices if not d.deleted_ack] if record.deleted else [],
                "complete": record.deleted and all(d.deleted_ack for d in devices)}

    @app.put("/api/children/{child_id}/policy")
    async def write_policy(child_id: str, body: PolicyInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        expected = request.headers.get("If-Match")
        if expected not in (None, "*", f'"{child.version}"'):
            raise HTTPException(
                412, "Quy tắc đã thay đổi. Sao chép nội dung đang nhập nếu cần, bấm Làm mới rồi chỉnh lại.",
            )
        old = json.loads(child.policy)
        if "holiday_dates" not in body.model_fields_set:
            body.holiday_dates = old.get("holiday_dates", [])
        if "app_groups" not in body.model_fields_set:
            body.app_groups = PolicyInput.model_validate(old).app_groups
        updated = body.model_dump()
        quota_fields = ("weekday_quota_sec", "weekend_quota_sec")
        timezone_changed = updated["timezone"] != old["timezone"]
        decreases = tuple(i for i, field in enumerate(quota_fields) if updated[field] < old[field] or timezone_changed)
        quota_changed = any(updated[field] != old[field] for field in quota_fields)
        if decreases or quota_changed:
            devices = db.scalars(select(Device).where(Device.child_id == child.id)).all()
        if decreases:
            today = datetime.now(ZoneInfo(body.timezone)).date().isoformat()
            held_shares = [reserved(device, today) for device in devices]
            if any(sum(share[i] for share in held_shares) > updated[quota_fields[i]] for i in decreases):
                raise HTTPException(409, "Hãy trả phần giờ máy đang giữ trong Thiết bị & ghép đôi trước khi giảm hạn mức.")
        # If the only active machine holds the whole existing quota, increases
        # follow that machine. An explicitly split budget remains parent-managed.
        if quota_changed:
            remaining_devices = [device for device in devices if not device.deleted_ack]
            if len(remaining_devices) == 1 and not remaining_devices[0].revoked and not remaining_devices[0].allocation_effective_date:
                device = remaining_devices[0]
                for period in ("weekday", "weekend"):
                    field, quota_field = period + "_sec", period + "_quota_sec"
                    if getattr(device, field) == old[quota_field]:
                        setattr(device, field, updated[quota_field])
        if quota_changed or timezone_changed or updated["holiday_dates"] != old.get("holiday_dates", []):
            reserve_holidays(db, child, updated)
        child.policy, child.version = body.model_dump_json(), child.version + 1
        audit(db, request, actor, child_id, "update_policy", old, updated)
        db.commit()
        await push_child_view(child.id, sync_policy=True)
        return {"version": child.version}

    @app.get("/api/children/{child_id}/web/domain")
    def normalize_website(child_id: str, host: str = Query(min_length=1, max_length=254),
                          actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id, True)
        try:
            return {"domain": website_domain(host)}
        except ValueError as error:
            raise HTTPException(422, DOMAIN_INPUT_ERROR) from error

    @app.patch("/api/children/{child_id}/web")
    async def update_website_rules(child_id: str, body: WebRuleChange, request: Request,
                                   actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        policy = PolicyInput.model_validate_json(child.policy).model_dump()
        previous = {key: policy[key] for key in ("blocked_categories", "blocked_domains", "safesearch")}
        updated = previous.copy()
        if body.action == "category":
            categories = dict.fromkeys(previous["blocked_categories"])
            if body.enabled:
                categories[body.category] = None
            else:
                categories.pop(body.category, None)
            updated["blocked_categories"] = list(categories)
        elif body.action == "safesearch":
            updated["safesearch"] = body.enabled
        else:
            try:
                # Remove the exact stored rule, including legacy subdomain entries.
                name = website_domain(body.host) if body.action == "add_domain" else domain(body.host)
            except ValueError as error:
                raise HTTPException(422, DOMAIN_INPUT_ERROR) from error
            domains = previous["blocked_domains"]
            if body.action == "remove_domain":
                updated["blocked_domains"] = [value for value in domains if value != name]
            elif name not in domains:
                if len(domains) >= 2000:
                    raise HTTPException(422, "Danh sách đã đạt giới hạn 2000 tên miền.")
                updated["blocked_domains"] = [*domains, name]
        if updated != previous:
            policy.update(updated)
            child.policy, child.version = json.dumps(policy, ensure_ascii=False), child.version + 1
            audit(db, request, actor, child.id, "update_web_rules", previous, updated)
            db.commit()
            await push_child_view(child.id, sync_policy=True)
        return {"version": child.version, **updated}

    @app.get("/api/web/catalog")
    def web_catalog(q: str = "", category: str = "", limit: int = Query(default=60, ge=1, le=250), actor=Depends(account)):
        counts = defaultdict(int)
        preset_categories = set()
        for row in category_rows:
            cat = row.get("category", "unclassified")
            counts[cat] += 1
            if row.get("default_block_6_11", "").strip().lower() == "true":
                preset_categories.add(cat)
        needle = q.strip().lower()
        filtered = []
        for row in category_rows:
            if category and row.get("category") != category:
                continue
            if needle and needle not in row.get("domain", "").lower():
                continue
            filtered.append({
                "domain": row.get("domain", ""),
                "category": row.get("category", "unclassified"),
                "default_block_6_11": row.get("default_block_6_11", "").strip().lower() == "true",
            })
            if len(filtered) >= limit:
                break
        return {
            "total": len(category_rows),
            "counts": dict(counts),
            "default_6_11_categories": sorted(preset_categories) or ["age_inappropriate", "social"],
            "items": filtered,
        }

    @app.post("/api/children/{child_id}/web/preset-6-11")
    async def apply_web_preset(child_id: str, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        policy = PolicyInput.model_validate_json(child.policy).model_dump()
        previous = {key: policy[key] for key in ("blocked_categories", "blocked_domains", "safesearch")}
        preset = sorted({row["category"] for row in category_rows if row.get("default_block_6_11", "").strip().lower() == "true"})
        if not preset:
            preset = ["age_inappropriate", "social"]
        updated = {**previous, "blocked_categories": preset, "safesearch": True}
        if updated != previous:
            policy.update(updated)
            child.policy, child.version = json.dumps(policy, ensure_ascii=False), child.version + 1
            audit(db, request, actor, child.id, "apply_web_preset_6_11", previous, updated)
            db.commit()
            await push_child_view(child.id, sync_policy=True)
        return {"version": child.version, **updated}

    @app.post("/api/children/{child_id}/enroll-codes", status_code=201)
    def enroll_code(child_id: str, body: Consent, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        code = "".join(secrets.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(8))
        db.add(Enrollment(code_hash=digest(code), child_id=child.id, expires=now() + 600,
                          consent_at=stamp(), consent_ip=crypto.encrypt(request.client.host if request.client else "unknown")))
        audit(db, request, actor, child_id, "parental_consent", new={"consent": True, "expires_in": 600})
        policy = json.loads(child.policy)
        today = datetime.now(ZoneInfo(policy['timezone'])).date().isoformat()
        devices = db.scalars(select(Device).where(Device.child_id == child.id)).all()
        carryover = child.carryover_sec if child.carryover_day == today else 0
        return {"code": code, "expires_in": 600, "available_share": unreserved_share(policy, devices, today),
                "carryover_sec": carryover}

    @app.get("/api/children/{child_id}/devices")
    def devices(child_id: str, actor=Depends(account), db=Depends(db_session)):
        owned(db, actor, child_id)
        rows = db.scalars(select(Device).where(Device.child_id == child_id)).all()
        state_commands = {}
        current = now()
        for row in db.scalars(select(Command).where(Command.child_id == child_id)):
            payload = json.loads(row.payload)
            if payload.get("type") not in ("lock", "unlock", "normal"):
                continue
            if not row.ack and command_expired(payload, current):
                continue
            prev = state_commands.get(row.device_id)
            if not prev or payload.get("sequence", 0) > prev[0]:
                state_commands[row.device_id] = (payload.get("sequence", 0), payload, row.ack)
        result = []
        for d in rows:
            entry = state_commands.get(d.id)
            mode, mode_pending = "normal", False
            if entry:
                _, payload, ack = entry
                kind = payload["type"]
                if kind == "unlock":
                    exp = payload.get("expires_at")
                    if exp and datetime.fromisoformat(exp).timestamp() > current:
                        mode, mode_pending = "unlock", not ack
                elif kind == "lock":
                    mode, mode_pending = "lock", not ack
                else:
                    mode, mode_pending = "normal", not ack
            result.append({
                "id": d.id, "name": crypto.decrypt(d.name_enc), "last_seen": d.last_seen, "revoked": d.revoked,
                "deleted_ack": d.deleted_ack,
                "reported_policy_version": d.reported_policy_version, "status": d.status,
                "time_reduction_supported": d.time_reduction_supported,
                "control_mode": mode, "control_pending": mode_pending,
                "allocation": {"weekday_sec": d.weekday_sec, "weekend_sec": d.weekend_sec,
                               "effective_date": d.allocation_effective_date, "previous_weekday_sec": d.previous_weekday_sec,
                               "previous_weekend_sec": d.previous_weekend_sec},
                "usage": json.loads(d.usage),
            })
        return result

    @app.post("/api/device/enroll", status_code=201)
    def enroll(body: Enroll, db=Depends(db_session)):
        begin_write(db)
        code = db.get(Enrollment, digest(body.code))
        if not code or code.expires <= now():
            raise HTTPException(400, "Invalid or expired enrollment code")
        child = db.get(Child, code.child_id)
        if not child or child.deleted:
            raise HTTPException(400, "Invalid enrollment")
        old_device = db.scalar(select(Device).where(Device.fingerprint_hash == digest(body.fingerprint)))
        if old_device:
            if not old_device.deleted_ack:
                raise HTTPException(409, "Device already enrolled; revoke and clear it before re-enrollment")
            old_device.fingerprint_hash = digest(f"deleted:{old_device.id}:{old_device.fingerprint_hash}")
            db.flush()
        policy = json.loads(child.policy)
        existing = db.scalars(select(Device).where(Device.child_id == child.id)).all()
        today = datetime.now(ZoneInfo(policy["timezone"])).date().isoformat()
        device = Device(id=uid(), child_id=child.id, fingerprint_hash=digest(body.fingerprint), name_enc=crypto.encrypt(body.name),
                        **unreserved_share(policy, existing, today))
        db.add(device)
        db.flush()
        tomorrow = (date.fromisoformat(today) + timedelta(days=1)).isoformat()
        assign_returned_share(device, existing, policy, tomorrow)
        if policy.get("holiday_dates"):
            # Enrollment can allocate previously unreserved holiday credits.
            reserve_holidays(db, child, policy)
            child.version += 1
        if child.carryover_day == today and child.carryover_sec > 0:
            local_now = datetime.now(ZoneInfo(policy["timezone"]))
            midnight = local_now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
            make_command(db, device, "add_time", f"carryover:{device.id}:{today}:{uid()}",
                         seconds=min(86400, child.carryover_sec), day=today, carryover=True,
                         expires_at=stamp(midnight.timestamp()))
            child.carryover_day = ""
            child.carryover_sec = 0
        db.delete(code)
        result = tokens(db, device)
        result["policy"] = policy_for(child, device, db)
        return result

    @app.post("/api/device/refresh")
    def refresh(body: Refresh, db=Depends(db_session)):
        begin_write(db)
        token = db.get(DeviceToken, digest(body.refresh_token))
        if not token or token.kind != "refresh" or token.device_id != body.device_id:
            raise HTTPException(401, "Invalid refresh token")
        device = db.get(Device, body.device_id)
        if not device:
            raise HTTPException(401, "Device revoked")
        cleanup = any(json.loads(c.payload)["type"] == "delete_data" for c in db.scalars(select(Command).where(Command.device_id == device.id, Command.ack == False)))
        if token.expires <= now() and not cleanup:
            raise HTTPException(401, "Refresh token expired")
        if device.revoked and not cleanup:
            raise HTTPException(401, "Device revoked")
        db.execute(delete(DeviceToken).where(DeviceToken.device_id == device.id))
        return tokens(db, device)

    @app.get("/api/device/policy")
    def device_policy(device=Depends(device_auth), db=Depends(db_session)):
        child = db.get(Child, device.child_id)
        if child.deleted:
            raise HTTPException(410, "Data deletion pending; acknowledge delete command")
        return policy_for(child, device, db)

    @app.post("/api/device/uninstall-authorize")
    async def uninstall_authorize(body: UninstallAuthorizeInput, request: Request, db=Depends(db_session)):
        begin_write(db)
        device = db.get(Device, body.device_id)
        child = db.get(Child, device.child_id) if device else None
        actor = db.get(Account, child.parent_id) if child else None
        if not device or not child or not actor or device.deleted_ack or (body.username and actor.username != body.username):
            password_hash(body.password if len(body.password) >= 10 else body.password + "_" * 10)
            raise HTTPException(401, "Invalid credentials")
        if actor.locked_until > now():
            raise HTTPException(423, "Account temporarily locked")
        if not password_verify(body.password, actor.password):
            actor.failures += 1
            if actor.failures >= 5:
                actor.locked_until = now() + 900
                actor.failures = 0
            db.commit()
            raise HTTPException(401, "Invalid credentials")
        if password_needs_rehash(actor.password):
            actor.password = password_hash(body.password)
        if actor.totp_enabled:
            if not body.totp_code:
                actor.failures = actor.locked_until = 0
                return {"authorized": False, "totp_required": True}
            secret_b32 = crypto.decrypt(actor.totp_secret_enc)
            step = totp_verify(secret_b32, body.totp_code, last_step=actor.totp_last_step)
            if step is None:
                actor.failures += 1
                if actor.failures >= 5:
                    actor.locked_until = now() + 900
                    actor.failures = 0
                db.commit()
                raise HTTPException(401, "Mã xác thực 6 chữ số chưa đúng hoặc đã hết hạn.")
            actor.totp_last_step = step
        actor.failures, actor.locked_until = 0, 0
        old_revoked = bool(device.revoked)
        local_now = datetime.now(ZoneInfo(json.loads(child.policy)["timezone"]))
        tomorrow = (local_now.date() + timedelta(days=1)).isoformat()
        device.previous_weekday_sec, device.previous_weekend_sec = device.weekday_sec, device.weekend_sec
        device.weekday_sec, device.weekend_sec = 0, 0
        device.allocation_effective_date = tomorrow
        device.revoked = True
        device.deleted_ack = True
        device.observed_apps = "[]"
        device.status = "uninstalled"
        device.fingerprint_hash = digest(f"uninstalled:{device.id}")
        db.execute(delete(HolidayCredit).where(HolidayCredit.device_id == device.id, HolidayCredit.day >= tomorrow))
        db.execute(delete(DeviceToken).where(DeviceToken.device_id == device.id))
        db.execute(delete(Command).where(Command.device_id == device.id, Command.ack == False))
        audit(db, request, actor, child.id, "device_uninstall",
              old={"device_id": device.id, "revoked": old_revoked},
              new={"device_id": device.id, "revoked": True, "source": "child_machine"})
        db.commit()
        if device.id in sockets:
            await sockets[device.id].close(code=1008)
            sockets.pop(device.id, None)
        return {"authorized": True, "device_id": device.id}

    @app.post("/api/device/heartbeat")
    def heartbeat(body: Heartbeat, device=Depends(device_auth), db=Depends(db_session)):
        if body.device_id != device.id:
            raise HTTPException(403, "Device binding mismatch")
        child = db.get(Child, device.child_id)
        if device.revoked:
            return {"server_time": stamp(), "policy_version": child.version, "commands": pending(db, device),
                    "deletion_pending": True, "entertainment_other_sec": 0,
                    "entertainment_peer_delta_sec": 0, "group_other_sec": {}}
        device.last_seen = now()
        device.reported_policy_version, device.status = body.policy_version, body.status
        device.time_reduction_supported = body.time_reduction_supported
        entertainment_other_sec = 0
        entertainment_peer_delta_sec = 0
        group_other_sec = defaultdict(int)
        if not child.deleted:
            today = datetime.now(ZoneInfo(json.loads(child.policy)["timezone"])).date()
            try:
                usage_day = datetime.strptime(body.usage_date, "%Y-%m-%d").date()
            except ValueError:
                raise HTTPException(422, "Invalid usage_date")
            if usage_day > today or usage_day < today - timedelta(days=90) or body.quota_used_sec + body.exception_used_sec > 86400:
                raise HTTPException(422, "Usage counter outside daily or retention bounds")
            usage = json.loads(device.usage)
            previous = usage.get(body.usage_date, {"normal_sec": 0, "exception_sec": 0})
            usage[body.usage_date] = {"normal_sec": max(previous["normal_sec"], body.quota_used_sec),
                                      "exception_sec": max(previous["exception_sec"], body.exception_used_sec)}
            if body.entertainment_used_sec is not None or 'entertainment_sec' in previous:
                usage[body.usage_date]['entertainment_sec'] = max(previous.get('entertainment_sec', 0), body.entertainment_used_sec or 0)
            if body.group_used_sec is not None or 'group_sec' in previous:
                prior_groups = previous.get('group_sec', {})
                incoming_groups = body.group_used_sec or {}
                usage[body.usage_date]['group_sec'] = {
                    key: max(prior_groups.get(key, 0), incoming_groups.get(key, 0))
                    for key in prior_groups.keys() | incoming_groups.keys()
                }
            usage = {day: val for day, val in usage.items() if day >= (datetime.now(timezone.utc) - timedelta(days=90)).date().isoformat()}
            device.usage = json.dumps(usage)
            if body.observed_apps is not None and not device.revoked:
                existing_obs = {}
                seen_now = now()
                cutoff = seen_now - 30 * 86400
                try:
                    for item in json.loads(device.observed_apps or "[]"):
                        if int(item.get("last_seen", 0)) >= cutoff:
                            existing_obs[f"{item['name'].casefold()}:{item['sha256'].lower()}"] = item
                except (ValueError, TypeError, KeyError):
                    existing_obs = {}
                for entry in body.observed_apps:
                    sha = entry.sha256.lower()
                    item_seen = min(seen_now, int(entry.last_seen)) if entry.last_seen is not None else seen_now
                    if item_seen < cutoff:
                        continue
                    key = f"{entry.name.casefold()}:{sha}"
                    prev_seen = int(existing_obs.get(key, {}).get("last_seen", 0))
                    existing_obs[key] = {
                        "name": entry.name, "sha256": sha, "last_seen": max(prev_seen, item_seen),
                    }
                merged = sorted(existing_obs.values(), key=lambda x: x.get("last_seen", 0), reverse=True)[:200]
                device.observed_apps = json.dumps(merged, ensure_ascii=False)
            if (body.entertainment_used_sec is not None or body.group_used_sec is not None) and not device.revoked:
                other_usage = db.scalars(select(Device.usage).where(Device.child_id == child.id, Device.id != device.id))
                for value in other_usage:
                    peer = json.loads(value).get(body.usage_date, {})
                    entertainment_other_sec += peer.get('entertainment_sec', 0)
                    for key, seconds in peer.get('group_sec', {}).items():
                        group_other_sec[key] += seconds
                for cmd_row in db.scalars(select(Command).where(Command.child_id == child.id, Command.device_id != device.id, Command.ack == True)):
                    cmd_payload = json.loads(cmd_row.payload)
                    if (
                        cmd_payload.get("type") in ("add_time", "reduce_time")
                        and cmd_payload.get("target") == "entertainment"
                        and cmd_payload.get("day") == body.usage_date
                        and not cmd_row.key.startswith("carryover:")
                    ):
                        if cmd_payload["type"] == "add_time":
                            entertainment_peer_delta_sec += int(cmd_payload.get("seconds", 0))
                        else:
                            entertainment_peer_delta_sec -= reduced_seconds(cmd_row, cmd_payload)
        return {"server_time": stamp(), "policy_version": child.version, "commands": pending(db, device),
                "deletion_pending": child.deleted or device.revoked, "entertainment_other_sec": entertainment_other_sec,
                "entertainment_peer_delta_sec": entertainment_peer_delta_sec,
                "group_other_sec": dict(group_other_sec)}

    @app.post("/api/device/events")
    def events(body: EventBatch, request: Request, device=Depends(device_auth), db=Depends(db_session)):
        child = db.get(Child, device.child_id)
        if child.deleted:
            raise HTTPException(410, "Child data deleted; discard old queue")
        key = request.headers.get("Idempotency-Key", "")
        if not 8 <= len(key) <= 128:
            raise HTTPException(400, "Idempotency-Key length must be 8–128")
        value = [event.model_dump(mode="json") for event in body.events]
        content = {"events": value}
        if body.request_notes:
            content["request_notes"] = body.request_notes
        content_hash = digest(canonical(content).decode())
        old = db.scalar(select(Batch).where(Batch.device_id == device.id, Batch.key == key))
        if old:
            if old.body_hash != content_hash:
                raise HTTPException(409, "Idempotency key reused with different content")
            return {"accepted": len(value), "duplicate": True}
        for index, event in enumerate(body.events):
            if event.device_id != device.id or event.child_id != child.id:
                raise HTTPException(403, "Event ownership mismatch")
            try:
                prefix, policy_version = event.policy_id.rsplit(":", 1)
                if prefix != child.id or not 1 <= int(policy_version) <= child.version:
                    raise ValueError
            except ValueError:
                raise HTTPException(422, "Event policy_id must identify a valid version of this child's policy")
            if event.ts.timestamp() < now() - 90 * 86400 or event.ts.timestamp() > now() + 300:
                raise HTTPException(422, "Event timestamp outside retention or clock tolerance")
            if event.type in ("domain_query", "blocked_domain"):
                subject = domain(event.subject)
                # tldextract uses its bundled Public Suffix List without network access.
                import tldextract
                extracted = tldextract.TLDExtract(suffix_list_urls=(), cache_dir=None)(subject)
                if not extracted.suffix or subject != extracted.top_domain_under_public_suffix:
                    raise HTTPException(422, "Domain subject must be a registered domain per Public Suffix List")
            data = event.model_dump(mode="json")
            data["ts"] = event.ts.isoformat()
            if str(index) in body.request_notes:
                db.add(RequestNote(device_id=device.id, child_id=child.id, request_ts=data["ts"],
                                   message_enc=crypto.encrypt(body.request_notes[str(index)])))
            db.execute(text("INSERT INTO events(ts,device_id,child_id,type,subject,duration_sec,policy_id) VALUES(:ts,:device_id,:child_id,:type,:subject,:duration_sec,:policy_id)"), data)
        db.add(Batch(id=uid(), device_id=device.id, key=key, body_hash=content_hash, created=now()))
        try:
            db.flush()
        except IntegrityError:
            raise HTTPException(409, "Concurrent batch retry; retry request")
        return {"accepted": len(value), "duplicate": False}

    def request_details(db, child_id, device_id, ts):
        row = db.execute(text("""SELECT duration_sec, subject FROM events WHERE child_id=:child
            AND device_id=:device AND type='unlock_request' AND ts=:ts ORDER BY rowid DESC LIMIT 1"""),
            {"child": child_id, "device": device_id, "ts": ts}).mappings().one_or_none()
        if row is None:
            raise HTTPException(404, "Yêu cầu xin thêm giờ không còn tồn tại.")
        return requested_duration(row["duration_sec"]), row["subject"]

    def request_minutes(db, child_id, device_id, ts):
        return request_details(db, child_id, device_id, ts)[0]

    def requested_duration(seconds):
        # Early agents sent a zero-duration request for the original 15-minute grant.
        return seconds if 60 <= seconds <= 86400 and seconds % 60 == 0 else 900

    @app.post("/api/children/{child_id}/requests/decline")
    async def decline_request(child_id: str, body: DeclineRequest, request: Request, actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id, True)
        device = db.scalar(select(Device).where(Device.id == body.device_id, Device.child_id == child_id, Device.revoked == False))
        if not device:
            raise HTTPException(404, "Device not found")
        request_minutes(db, child_id, device.id, body.request_ts)
        previous = db.get(TimeDecision, (device.id, body.request_ts))
        if previous and not previous.approved and _decrypt_reason(previous.reason) == body.reason:
            return {"status": "declined"}
        legacy_key = f":request-{device.id}-{body.request_ts}"
        if previous or db.scalar(select(Command.id).where(Command.device_id == device.id,
                                                          Command.key.endswith(legacy_key, autoescape=True))):
            raise HTTPException(409, "Yêu cầu đã có phản hồi.")
        db.add(TimeDecision(device_id=device.id, request_ts=body.request_ts, child_id=child_id,
                            approved=False, reason=_encrypt_reason(body.reason)))
        audit(db, request, actor, child_id, "decline_time_request", old={"status": "pending"},
              new={"status": "declined", **body.model_dump()})
        db.commit()
        await push(device.id, {"sync_child_view": True})
        return {"status": "declined"}

    @app.get("/api/children/{child_id}/apps/observed")
    def list_observed_apps(child_id: str, actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id)
        devices = db.scalars(select(Device).where(Device.child_id == child_id, Device.revoked == False)).all()
        cutoff = now() - 30 * 86400
        merged: dict[str, dict] = {}
        for dev in devices:
            dev_name = crypto.decrypt(dev.name_enc)
            try:
                items = json.loads(dev.observed_apps or "[]")
            except ValueError:
                items = []
            for item in items:
                name = str(item.get("name", "")).strip()
                sha = str(item.get("sha256", "")).lower()
                item_seen = int(item.get("last_seen", 0))
                if not name or len(sha) != 64 or item_seen < cutoff:
                    continue
                key = f"{name.casefold()}:{sha}"
                bucket = merged.setdefault(key, {"name": name, "sha256": sha, "devices": [], "last_seen": 0})
                if dev_name not in bucket["devices"]:
                    bucket["devices"].append(dev_name)
                bucket["last_seen"] = max(bucket["last_seen"], item_seen)
        result = sorted(merged.values(), key=lambda x: (-x["last_seen"], x["name"].casefold()))
        return [{"name": r["name"], "sha256": r["sha256"], "devices": r["devices"]} for r in result[:200]]

    @app.post("/api/children/{child_id}/commands", status_code=201)
    async def command(child_id: str, body: CommandInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        device = db.scalar(select(Device).where(Device.id == body.device_id, Device.child_id == child.id, Device.revoked == False))
        if not device:
            raise HTTPException(404, "Device not found")
        key = request.headers.get("Idempotency-Key", "")
        if not 8 <= len(key) <= 128:
            raise HTTPException(400, "Idempotency-Key required")
        approval_prefix = f"request-{device.id}-"
        approval = body.type == "add_time" and key.startswith("request-")
        if approval and not key.startswith(approval_prefix):
            raise HTTPException(409, "Yêu cầu xin thêm giờ không thuộc thiết bị này.")
        approval_ts = key.removeprefix(approval_prefix) if approval else None
        decision = db.get(TimeDecision, (device.id, approval_ts)) if approval else None
        if decision and (not decision.approved or _decrypt_reason(decision.reason) != body.reason):
            raise HTTPException(409, "Yêu cầu đã có phản hồi.")
        previous = db.scalar(select(Command).where(Command.device_id == device.id,
                                                    Command.key.endswith(f":{key}", autoescape=True))) if approval else None
        key = f"{actor.id}:{key}"
        if not previous:
            previous = db.scalar(select(Command).where(Command.key == key))
        if previous:
            payload = json.loads(previous.payload)
            if (
                previous.device_id != device.id
                or payload["type"] != body.type
                or (body.minutes is not None and payload.get("seconds") != body.minutes * 60)
                or (body.type in ("add_time", "reduce_time") and not approval and (
                    payload.get("target", "normal") != body.target
                    or (body.reason or "") != payload.get("reason", "")
                ))
            ):
                raise HTTPException(409, "Idempotency key conflict")
            return crypto.envelope(payload)
        if body.type == "reduce_time":
            if not device.time_reduction_supported:
                raise HTTPException(409, "Máy chưa xác nhận hỗ trợ giảm giờ. Hãy cập nhật KidSafe và đợi máy đồng bộ.")
            if body.target == "games":
                games = PolicyInput.model_validate_json(child.policy).app_groups["games"]
                if not games.enabled or games.mode not in ("entertainment", "custom"):
                    raise HTTPException(409, "Hãy bật nhóm Trò chơi và đặt quỹ giờ cho nhóm trước.")
        if body.type == "unlock":
            recent = [{**json.loads(row.payload), "_ack": row.ack} for row in db.scalars(select(Command).where(Command.child_id == child_id, Command.created >= now() - 86400))]
            for override in recent:
                if override["type"] != "unlock" or override["device_id"] == device.id or datetime.fromisoformat(override["expires_at"]).timestamp() <= now():
                    continue
                canceled = any(item["_ack"] and item["device_id"] == override["device_id"] and item["type"] in ("lock", "normal", "delete_data") and item["sequence"] > override["sequence"] for item in recent)
                if not canceled:
                    raise HTTPException(409, "Đã có một máy được mở khóa tạm thời. Hãy khóa máy đó trước khi mở máy khác.")
        extras = {}
        issued = now()
        if body.type in ("unlock", "add_time", "reduce_time"):
            local = datetime.fromtimestamp(issued, ZoneInfo(json.loads(child.policy)["timezone"]))
            if body.type == "unlock":
                midnight = local.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
                extras = {"mode": "until_midnight", "expires_at": stamp(midnight.timestamp())}
            else:
                seconds = 900 if body.minutes is None else body.minutes * 60
                target = body.target
                if approval_ts is not None:
                    req_seconds, req_subject = request_details(db, child.id, device.id, approval_ts)
                    if body.minutes is None:
                        seconds = req_seconds
                    if req_subject == "entertainment_time":
                        target = "entertainment"
                    db.add(TimeDecision(device_id=device.id, request_ts=approval_ts, child_id=child.id,
                                        approved=True, reason=_encrypt_reason(body.reason)))
                extras = {"seconds": seconds, "day": local.date().isoformat()}
                if body.type == "reduce_time":
                    midnight = local.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
                    extras["expires_at"] = stamp(midnight.timestamp())
                if target != "normal":
                    extras["target"] = target
                if approval_ts is not None:
                    extras.update(request_ts=approval_ts, requested_minutes=req_seconds // 60)
                if body.reason:
                    extras["reason"] = body.reason
        row = make_command(db, device, body.type, key, issued=issued, **extras)
        details = json.loads(row.payload)
        if approval:
            details.update(request_ts=approval_ts)
        if body.reason:
            details["reason"] = body.reason
        audit(db, request, actor, child_id, f"command_{body.type}",
              old={"type": body.type, "device_id": device.id, "status": "requested"}, new=details)
        db.commit()
        await push(device.id)
        return crypto.envelope(json.loads(row.payload))

    @app.get("/api/children/{child_id}/commands")
    def list_commands(child_id: str, offset: int = 0, limit: int = 50, actor=Depends(account), db=Depends(db_session)):
        owned(db, actor, child_id)
        if offset < 0 or not 1 <= limit <= 100:
            raise HTTPException(422, "Invalid pagination")
        rows = db.scalars(select(Command).where(Command.child_id == child_id)
                          .order_by(Command.created.desc()).offset(offset).limit(limit))
        current = now()
        result = []
        for row in rows:
            payload = json.loads(row.payload)
            kind = payload["type"]
            expired = not row.ack and command_expired(payload, current)
            result.append({"id": row.id, "device_id": row.device_id, "type": kind, "created": row.created,
                           "ack": row.ack, "expired": expired, "payload": payload,
                           **({"applied_seconds": reduced_seconds(row, payload)} if row.ack and kind == "reduce_time" else {})})
        return result

    @app.post("/api/children/{child_id}/requests", status_code=201)
    def more_time(child_id: str, body: MoreTimeRequest, request: Request, actor=Depends(account), db=Depends(db_session)):
        child = owned(db, actor, child_id)
        if actor.role != "child-view":
            raise HTTPException(403, "Child-view permission required")
        key = request.headers.get("Idempotency-Key", "")
        if not 8 <= len(key) <= 128:
            raise HTTPException(400, "Idempotency-Key required")
        seconds = body.minutes * 60
        subject = body.kind

        def request_hash(device_id):
            identity = f"request:{child.id}:{device_id}"
            suffix = "" if seconds == 900 and subject == "more_time" else f":{subject}:{seconds}"
            return digest(identity + suffix)

        batches = select(Batch).join(Device, Device.id == Batch.device_id).where(
            Device.child_id == child.id, Batch.key == f"web:{key}")
        if body.device_id is not None:
            batches = batches.where(Batch.device_id == body.device_id)
        previous = db.scalar(batches)
        if previous:
            if previous.body_hash != request_hash(previous.device_id):
                raise HTTPException(409, "Idempotency key conflict")
            return {"accepted": True, "duplicate": True}
        query = select(Device).where(Device.child_id == child.id, Device.revoked == False)
        if body.device_id is not None:
            query = query.where(Device.id == body.device_id)
        device = db.scalar(query.order_by(Device.last_seen.desc(), Device.id).limit(1))
        if not device:
            raise HTTPException(404, "Nhờ bố mẹ ghép máy để em có thể xin thêm giờ nhé.")
        db.execute(text("INSERT INTO events VALUES(:ts,:device_id,:child_id,'unlock_request',:subject,:seconds,:policy_id)"),
                   {"ts": datetime.now(timezone.utc).isoformat(timespec="microseconds"), "device_id": device.id,
                    "child_id": child.id, "subject": subject, "seconds": seconds, "policy_id": f"{child.id}:{child.version}"})
        db.add(Batch(id=uid(), device_id=device.id, key=f"web:{key}", body_hash=request_hash(device.id), created=now()))
        return {"accepted": True, "duplicate": False}

    @app.post("/api/children/{child_id}/budget-transfers", status_code=201)
    async def transfer(child_id: str, body: TransferInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        donor = db.scalar(select(Device).where(Device.id == body.donor_id, Device.child_id == child.id, Device.revoked == False))
        recipient = db.scalar(select(Device).where(Device.id == body.recipient_id, Device.child_id == child.id, Device.revoked == False))
        if not donor or not recipient or donor.id == recipient.id:
            raise HTTPException(422, "Distinct active devices required")
        if db.scalar(select(Transfer).where(((Transfer.donor_id.in_([donor.id, recipient.id])) | (Transfer.recipient_id.in_([donor.id, recipient.id]))), Transfer.applied == False)):
            raise HTTPException(409, "A device already has a pending transfer")
        if body.weekday_sec == 0 and body.weekend_sec == 0:
            raise HTTPException(422, "Transfer must move a positive budget")
        if body.weekday_sec > donor.weekday_sec or body.weekend_sec > donor.weekend_sec:
            raise HTTPException(409, "Insufficient reserved budget")
        today = datetime.now(ZoneInfo(json.loads(child.policy)["timezone"])).date()
        if any(d.allocation_effective_date and d.allocation_effective_date > today.isoformat() for d in (donor, recipient)):
            raise HTTPException(409, "Wait until the previous recurring allocation becomes effective")
        if db.scalar(select(Transfer).where(Transfer.recipient_id == recipient.id, Transfer.applied == False)):
            raise HTTPException(409, "Recipient already has a pending transfer")
        effective_date = (today + timedelta(days=1)).isoformat()
        transfer_id = uid()
        db.add(Transfer(id=transfer_id, child_id=child_id, donor_id=donor.id, recipient_id=recipient.id,
                        weekday_sec=body.weekday_sec, weekend_sec=body.weekend_sec, effective_date=effective_date))
        row = make_command(db, donor, "reduce_budget", f"transfer:{transfer_id}", transfer_id=transfer_id,
                           weekday_sec=donor.weekday_sec - body.weekday_sec, weekend_sec=donor.weekend_sec - body.weekend_sec,
                           effective_date=effective_date)
        audit(db, request, actor, child_id, "budget_transfer_requested", new={"id": transfer_id, **body.model_dump()})
        db.commit()
        await push(donor.id)
        return {"id": transfer_id, "status": "awaiting_donor_ack", "command": crypto.envelope(json.loads(row.payload))}

    @app.put("/api/children/{child_id}/allocation")
    async def allocation(child_id: str, body: AllocationInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        device = db.scalar(select(Device).where(Device.id == body.device_id, Device.child_id == child_id, Device.revoked == False))
        if not device:
            raise HTTPException(404, "Device not found")
        policy = json.loads(child.policy)
        today = datetime.now(ZoneInfo(policy["timezone"])).date()
        if device.allocation_effective_date and device.allocation_effective_date > today.isoformat():
            raise HTTPException(409, "Previous allocation becomes effective tomorrow")
        if db.scalar(select(Transfer).where((Transfer.donor_id == device.id) | (Transfer.recipient_id == device.id), Transfer.applied == False)):
            raise HTTPException(409, "Allocation has a pending transfer")
        decreases = body.weekday_sec < device.weekday_sec or body.weekend_sec < device.weekend_sec
        increases = body.weekday_sec > device.weekday_sec or body.weekend_sec > device.weekend_sec
        if decreases and increases:
            raise HTTPException(422, "Split increases and decreases into separate acknowledged changes")
        old = {"weekday_sec": device.weekday_sec, "weekend_sec": device.weekend_sec}
        if not decreases:
            others = db.scalars(select(Device).where(Device.child_id == child_id, Device.id != device.id)).all()
            if body.weekday_sec + sum(reserved(d, today.isoformat())[0] for d in others) > policy["weekday_quota_sec"] or body.weekend_sec + sum(reserved(d, today.isoformat())[1] for d in others) > policy["weekend_quota_sec"]:
                raise HTTPException(409, "Shared quota is still reserved by another device")
            device.weekday_sec, device.weekend_sec = body.weekday_sec, body.weekend_sec
            device.allocation_effective_date = ""
            reserve_holidays(db, child, policy)
            child.version += 1
            audit(db, request, actor, child_id, "allocate_unreserved_budget", old, body.model_dump())
            return {"status": "applied", "version": child.version}
        transfer_id = uid()
        effective_date = (today + timedelta(days=1)).isoformat()
        db.add(Transfer(id=transfer_id, child_id=child_id, donor_id=device.id, recipient_id="",
                        weekday_sec=device.weekday_sec - body.weekday_sec, weekend_sec=device.weekend_sec - body.weekend_sec,
                        effective_date=effective_date))
        row = make_command(db, device, "reduce_budget", f"return:{transfer_id}", transfer_id=transfer_id,
                           weekday_sec=body.weekday_sec, weekend_sec=body.weekend_sec, effective_date=effective_date)
        audit(db, request, actor, child_id, "return_budget_requested", old, body.model_dump())
        db.commit()
        await push(device.id)
        return {"status": "awaiting_donor_ack", "effective_date": effective_date, "command": crypto.envelope(json.loads(row.payload))}

    @app.post("/api/device/commands/{command_id}/ack")
    async def ack(command_id: str, request: Request, body: AckInput | None = None, device=Depends(device_auth), db=Depends(db_session)):
        from types import SimpleNamespace
        row = db.scalar(select(Command).where(Command.id == command_id, Command.device_id == device.id))
        if not row:
            raise HTTPException(404, "Command not found")
        payload = json.loads(row.payload)
        if row.ack:
            return {"ok": True, "duplicate": True}
        push_target_id = None
        if payload["type"] == "reduce_time":
            requested = int(payload["seconds"])
            if body is None or body.applied_seconds is None or body.applied_seconds > requested:
                raise HTTPException(422, "Cần xác nhận số giây đã giảm thực tế.")
            row.applied_seconds = body.applied_seconds
            audit(
                db, request, SimpleNamespace(id=device.id, role="device"), device.child_id, "apply_reduce_time",
                old={"requested_seconds": requested, "target": payload.get("target", "normal")},
                new={"applied_seconds": body.applied_seconds, "target": payload.get("target", "normal")},
            )
        if payload["type"] == "reduce_budget":
            transfer = db.get(Transfer, payload["transfer_id"])
            if not transfer.applied:
                recipient = db.get(Device, transfer.recipient_id)
                for current in ([device, recipient] if recipient else [device]):
                    current.previous_weekday_sec = current.weekday_sec
                    current.previous_weekend_sec = current.weekend_sec
                    current.allocation_effective_date = transfer.effective_date
                device.weekday_sec -= transfer.weekday_sec
                device.weekend_sec -= transfer.weekend_sec
                if recipient:
                    recipient.weekday_sec += transfer.weekday_sec
                    recipient.weekend_sec += transfer.weekend_sec
                transfer.applied = True
                child = db.get(Child, device.child_id)
                reserve_holidays(db, child, json.loads(child.policy))
                child.version += 1
        if payload["type"] == "delete_data":
            device.deleted_ack, device.revoked = True, True
            db.execute(delete(DeviceToken).where(DeviceToken.device_id == device.id, DeviceToken.kind == "refresh"))
            device.observed_apps = "[]"
            device.fingerprint_hash = digest(f"purged:{device.id}")
            child = db.get(Child, device.child_id)
            if not child.deleted:
                policy = json.loads(child.policy)
                local_now = datetime.now(ZoneInfo(policy["timezone"]))
                today = local_now.date().isoformat()
                tomorrow = (local_now.date() + timedelta(days=1)).isoformat()
                carryover = 0
                if body and body.usage_date == today and body.quota_used_sec is not None:
                    today_date = local_now.date()
                    is_weekend = today_date.weekday() >= 5
                    use_prev = bool(device.allocation_effective_date and today < device.allocation_effective_date)
                    wd = device.previous_weekday_sec if use_prev else device.weekday_sec
                    we = device.previous_weekend_sec if use_prev else device.weekend_sec
                    dev_base_today = we if is_weekend else wd
                    if not is_weekend and today in policy.get("holiday_dates", ()):
                        if policy["weekend_quota_sec"] < policy["weekday_quota_sec"]:
                            dev_base_today = min(wd, we)
                        else:
                            dev_base_today += db.scalar(select(HolidayCredit.seconds).where(
                                HolidayCredit.device_id == device.id, HolidayCredit.day == today)) or 0
                    dev_acked_extra = 0
                    for cmd_row in db.scalars(select(Command).where(Command.device_id == device.id, Command.ack == True)):
                        cmd_payload = json.loads(cmd_row.payload)
                        if cmd_payload.get("day") != today or cmd_payload.get("target", "normal") != "normal":
                            continue
                        if cmd_payload["type"] == "add_time":
                            dev_acked_extra += int(cmd_payload.get("seconds", 0))
                        elif cmd_payload["type"] == "reduce_time":
                            dev_acked_extra -= reduced_seconds(cmd_row, cmd_payload)
                    usage_map = json.loads(device.usage)
                    prev = usage_map.get(today, {"normal_sec": 0, "exception_sec": 0})
                    confirmed_used = max(int(prev.get("normal_sec", 0)), body.quota_used_sec)
                    usage_map[today] = {**prev, "normal_sec": confirmed_used}
                    device.usage = json.dumps(usage_map)
                    carryover = min(86400, max(0, dev_base_today + dev_acked_extra - confirmed_used))
                device.previous_weekday_sec, device.previous_weekend_sec = device.weekday_sec, device.weekend_sec
                device.weekday_sec, device.weekend_sec = 0, 0
                device.allocation_effective_date = tomorrow
                peers = db.scalars(select(Device).where(Device.child_id == child.id)).all()
                active = [d for d in peers if not d.revoked]
                if len(active) == 1 and not (active[0].weekday_sec or active[0].weekend_sec):
                    assign_returned_share(active[0], [d for d in peers if d.id != active[0].id],
                                          policy, device.allocation_effective_date)
                # After confirmed erasure the old installation cannot use future credits.
                db.execute(delete(HolidayCredit).where(HolidayCredit.device_id == device.id,
                                                        HolidayCredit.day >= device.allocation_effective_date))
                reserve_holidays(db, child, policy)
                if carryover > 0:
                    if active:
                        target = next((d for d in active if not (d.weekday_sec or d.weekend_sec)), active[0])
                        midnight = local_now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(days=1)
                        make_command(db, target, "add_time", f"carryover:{device.id}:{today}:{uid()}",
                                     seconds=carryover, day=today, carryover=True,
                                     expires_at=stamp(midnight.timestamp()))
                        push_target_id = target.id
                    elif child.carryover_day == today:
                        child.carryover_sec = min(86400, child.carryover_sec + carryover)
                    else:
                        child.carryover_day = today
                        child.carryover_sec = carryover
                child.version += 1
            # Keep hashed cleanup credentials until expiry so a lost ACK response
            # can be retried. Revoked-device auth permits heartbeat/ACK only.
        row.ack = True
        if push_target_id:
            db.commit()
            await push(push_target_id)
        return {"ok": True, "duplicate": False}

    @app.delete("/api/children/{child_id}")
    async def delete_child(child_id: str, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        child.deleted, child.name_enc, child.policy = True, crypto.encrypt("Deleted"), "{}"
        child.eye_break_enabled, child.pause_until = False, 0
        child.carryover_day, child.carryover_sec = "", 0
        db.execute(text("DELETE FROM events WHERE child_id = :id"), {"id": child.id})
        db.execute(delete(ChildTask).where(ChildTask.child_id == child.id))
        db.execute(delete(TimeDecision).where(TimeDecision.child_id == child.id))
        db.execute(delete(RequestNote).where(RequestNote.child_id == child.id))
        db.execute(delete(HolidayCredit).where(HolidayCredit.child_id == child.id))
        db.execute(delete(Audit).where(Audit.child_id == child.id))
        db.execute(delete(Enrollment).where(Enrollment.child_id == child.id))
        devices = db.scalars(select(Device).where(Device.child_id == child.id)).all()
        ids = [d.id for d in devices]
        if ids:
            db.execute(delete(Batch).where(Batch.device_id.in_(ids)))
            db.execute(delete(Command).where(Command.device_id.in_(ids)))
        db.execute(delete(Transfer).where(Transfer.child_id == child.id))
        child_accounts = db.scalars(select(Account).where(Account.child_id == child.id)).all()
        for child_account in child_accounts:
            db.execute(delete(Session).where(Session.account_id == child_account.id))
            db.delete(child_account)
        for device in devices:
            device.name_enc, device.usage, device.observed_apps = crypto.encrypt("Deleted device"), "{}", "[]"
            device.last_seen, device.reported_policy_version, device.status = 0, 0, "deleted"
            if not device.deleted_ack:
                device.revoked = True
                make_command(db, device, "delete_data", f"delete:{child.id}:{device.id}")
        db.commit()
        for device_id in ids:
            await push(device_id)
        return {"server_deleted": True, "pending_devices": [d.id for d in devices if not d.deleted_ack],
                "note": "Minimal deletion tombstones remain until device ACK; old events are rejected"}

    @app.delete("/api/children/{child_id}/devices/{device_id}")
    async def revoke_device(child_id: str, device_id: str, request: Request, actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id, True)
        device = db.scalar(select(Device).where(Device.id == device_id, Device.child_id == child_id))
        if not device:
            raise HTTPException(404, "Device not found")
        if device.revoked:
            return {"revoked": True, "reserved_budget_retained": True}
        device.revoked = True
        device.observed_apps = "[]"
        # Reserved budget remains held; a revoked offline device may still spend its signed allocation.
        db.execute(delete(Command).where(Command.device_id == device.id, Command.ack == False))
        make_command(db, device, "delete_data", f"revoke:{device.id}:{uid()}")
        audit(db, request, actor, child_id, "revoke_device",
              old={"device_id": device_id, "revoked": False}, new={"device_id": device_id, "revoked": True})
        db.commit()
        if device_id in sockets:
            await sockets[device_id].close(code=1008)
            sockets.pop(device_id, None)
        return {"revoked": True, "reserved_budget_retained": True}

    @app.delete("/api/children/{child_id}/devices/{device_id}/purge")
    async def purge_revoked_device(child_id: str, device_id: str, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        device = db.scalar(select(Device).where(Device.id == device_id, Device.child_id == child_id))
        if not device:
            raise HTTPException(404, "Device not found")
        if not device.revoked:
            raise HTTPException(409, "Hãy thu hồi thiết bị trước khi xóa khỏi danh sách.")
        if not device.deleted_ack:
            raise HTTPException(409, "Máy chưa xác nhận xóa dữ liệu. Phần giờ đã cấp vẫn được giữ.")
        policy = json.loads(child.policy)
        today = datetime.now(ZoneInfo(policy["timezone"])).date().isoformat()
        if any(reserved(device, today)):
            raise HTTPException(409, "Máy đã xác nhận xóa. Bạn có thể bỏ thiết bị khỏi danh sách từ ngày kế tiếp.")
        old = {"device_id": device.id, "weekday_sec": device.weekday_sec, "weekend_sec": device.weekend_sec}
        db.execute(delete(DeviceToken).where(DeviceToken.device_id == device.id))
        db.execute(delete(Command).where(Command.device_id == device.id))
        db.execute(delete(Batch).where(Batch.device_id == device.id))
        db.execute(delete(HolidayCredit).where(HolidayCredit.device_id == device.id))
        db.execute(delete(TimeDecision).where(TimeDecision.device_id == device.id))
        db.execute(delete(RequestNote).where(RequestNote.device_id == device.id))
        db.execute(delete(Transfer).where((Transfer.donor_id == device.id) | (Transfer.recipient_id == device.id)))
        db.execute(text("DELETE FROM events WHERE device_id = :id"), {"id": device.id})
        db.delete(device)
        if policy.get("holiday_dates"):
            reserve_holidays(db, child, policy)
        child.version += 1
        audit(db, request, actor, child_id, "purge_revoked_device", old=old, new={"purged": True})
        db.commit()
        if device_id in sockets:
            await sockets[device_id].close(code=1008)
            sockets.pop(device_id, None)
        return {"purged": True, "device_id": device_id}

    @app.get("/api/children/{child_id}/audit")
    def audits(child_id: str, offset: int = 0, limit: int = 50, actor=Depends(account), db=Depends(db_session)):
        owned(db, actor, child_id)
        if offset < 0 or not 1 <= limit <= 100:
            raise HTTPException(422, "Invalid pagination")
        return [{"id": a.id, "actor": a.actor, "ts": a.ts, "ip": crypto.decrypt(a.ip), "action": a.action,
                 "old": json.loads(crypto.decrypt(a.old)), "new": json.loads(crypto.decrypt(a.new))} for a in db.scalars(
                     select(Audit).where(Audit.child_id == child_id).order_by(Audit.ts.desc(), text("audit.rowid DESC")).offset(offset).limit(limit))]

    @app.get("/api/children/{child_id}/audit/recent")
    def recent_audits(child_id: str, actor=Depends(account), db=Depends(db_session)):
        owned(db, actor, child_id)
        # Timestamps have second precision. SQLite rowid orders writes within the same second.
        records = db.scalars(select(Audit).where(Audit.child_id == child_id)
                             .order_by(Audit.ts.desc(), text("audit.rowid DESC")).limit(10))
        result = []
        for record in records:
            icon, message = summarize_audit(record.action, json.loads(crypto.decrypt(record.old)),
                                           json.loads(crypto.decrypt(record.new)))
            result.append({"ts": record.ts, "icon": icon, "message": message})
        return result

    @app.get("/api/children/{child_id}/reports")
    def reports(child_id: str, days: int = 7, actor=Depends(account), db=Depends(db_session), history_device: str | None = None):
        child = owned(db, actor, child_id)
        if not 1 <= days <= 90:
            raise HTTPException(422, "days must be 1–90")
        policy = PolicyInput.model_validate_json(child.policy).model_dump()
        local_now = datetime.now(ZoneInfo(policy["timezone"]))
        start = local_now.replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=days - 1)
        cutoff = start.astimezone(timezone.utc).isoformat()
        from types import SimpleNamespace
        events = [SimpleNamespace(**dict(row)) for row in db.execute(text("SELECT * FROM events WHERE child_id=:child AND ts>=:cutoff"), {"child": child_id, "cutoff": cutoff}).mappings()]
        apps, domains, daily, exceptions = defaultdict(int), defaultdict(int), defaultdict(int), defaultdict(int)
        blocked_apps_map, blocked_domains_map = defaultdict(int), defaultdict(int)
        entertainment = defaultdict(int)
        group_today = defaultdict(int)
        reporting_devices, active_devices = 0, 0
        today_key = local_now.date().isoformat()
        for d in db.scalars(select(Device).where(Device.child_id == child_id)):
            device_usage = json.loads(d.usage)
            if not d.revoked:
                active_devices += 1
                reporting_devices += 'entertainment_sec' in device_usage.get(today_key, {})
            for day, usage in device_usage.items():
                if day == today_key:
                    for key, seconds in usage.get('group_sec', {}).items():
                        group_today[key] += seconds
                if day >= start.date().isoformat():
                    daily[day] += usage["normal_sec"] + usage["exception_sec"]
                    exceptions[day] += usage["exception_sec"]
                    entertainment[day] += usage.get('entertainment_sec', 0)
        for event in events:
            if event.type == "app_stop":
                apps[event.subject] += event.duration_sec
            elif event.type == "domain_query":
                domains[event.subject] += 1
            elif event.type == "blocked_app":
                blocked_apps_map[event.subject] += 1
            elif event.type == "blocked_domain":
                blocked_domains_map[event.subject] += 1
        top = lambda data: [{"subject": k, "value": v} for k, v in sorted(data.items(), key=lambda v: (-v[1], v[0]))[:10]]
        weekly_buckets = []
        end_date = local_now.date()
        cursor = start.date()
        while cursor <= end_date:
            bucket_end = min(end_date, cursor + timedelta(days=6))
            total_sec = exc_sec = ent_sec = 0
            day_cur = cursor
            while day_cur <= bucket_end:
                key_day = day_cur.isoformat()
                total_sec += daily.get(key_day, 0)
                exc_sec += exceptions.get(key_day, 0)
                ent_sec += entertainment.get(key_day, 0)
                day_cur += timedelta(days=1)
            weekly_buckets.append({
                "start": cursor.isoformat(),
                "end": bucket_end.isoformat(),
                "total_seconds": total_sec,
                "exception_seconds": exc_sec,
                "entertainment_seconds": ent_sec,
            })
            cursor = bucket_end + timedelta(days=1)
        notes = {(note.device_id, note.request_ts): crypto.decrypt(note.message_enc)
                 for note in db.scalars(select(RequestNote).where(RequestNote.child_id == child_id))}

        def request_row(ts, device_id, subject, duration_sec):
            return {"ts": ts, "device_id": device_id, "subject": subject,
                    "requested_minutes": requested_duration(duration_sec) // 60,
                    "message": notes.get((device_id, ts), "")}

        requests = [request_row(e.ts, e.device_id, e.subject, e.duration_sec)
                    for e in events if e.type == "unlock_request"]
        grants, pending_grants, pending_reduced = 0, 0, 0
        ent_grants, ent_pending_grants, ent_pending_reduced, games_pending_reduced = 0, 0, 0, 0
        responses = {}
        for row in db.scalars(select(Command).where(Command.child_id == child_id, Command.created >= now() - 90 * 86400)):
            command = json.loads(row.payload)
            # The approval button uses one stable key per device/timestamp. A
            # queued approval is already being handled, but is not an agent ACK.
            if command["type"] == "add_time" and ":request-" in row.key:
                responses[row.key.split(":request-", 1)[1]] = {
                    "status": "acknowledged" if row.ack else "sent", "command_id": row.id,
                    "granted_minutes": command["seconds"] // 60,
                    "target": command.get("target", "normal")}
            if command["type"] in ("add_time", "reduce_time") and not row.key.startswith("carryover:") and start.date().isoformat() <= command.get("day", "") <= local_now.date().isoformat():
                if command["type"] == "reduce_time" and not row.ack and command_expired(command, now()):
                    continue
                effective = reduced_seconds(row, command) if command["type"] == "reduce_time" and row.ack else command["seconds"]
                delta = effective if command["type"] == "add_time" else -effective
                if command.get("target") == "games":
                    if not row.ack and command.get("day") == today_key:
                        games_pending_reduced += effective
                elif command.get("target") == "entertainment":
                    if command.get("day") == today_key:
                        if row.ack:
                            ent_grants += delta
                        elif command["type"] == "add_time":
                            ent_pending_grants += command["seconds"]
                        else:
                            ent_pending_reduced += command["seconds"]
                elif row.ack:
                    grants += delta
                elif command["type"] == "add_time":
                    pending_grants += command["seconds"]
                else:
                    pending_reduced += command["seconds"]
        for decision in db.scalars(select(TimeDecision).where(TimeDecision.child_id == child_id)):
            key = f"{decision.device_id}-{decision.request_ts}"
            responses.setdefault(key, {"status": "sent" if decision.approved else "declined"})["reason"] = _decrypt_reason(decision.reason)
        for item in requests:
            item.update(responses.get(f"{item['device_id']}-{item['ts']}", {"status": "pending"}))
        # Outstanding requests must not disappear just because they are older
        # than the selected chart period. Retention still bounds stored events.
        outstanding = []
        history = []
        for item in db.execute(text("SELECT ts, device_id, subject, duration_sec FROM events WHERE child_id=:child AND type='unlock_request' ORDER BY ts DESC"), {"child": child_id}).mappings():
            result = responses.get(f"{item['device_id']}-{item['ts']}", {"status": "pending"})
            entry = {**request_row(**item), **result}
            if result["status"] == "pending":
                outstanding.append(entry)
            if len(history) < 100 and (history_device is None or item['device_id'] == history_device):
                history.append(entry)
        entertainment_today = entertainment.get(today_key, 0)
        ent_quota_today = max(0, policy['entertainment_quota_sec'] + ent_grants)
        return {"days": days, "through_date": today_key, "daily_seconds": dict(daily), "exception_seconds": dict(exceptions), "total_seconds": sum(daily.values()),
                "entertainment_daily_seconds": dict(entertainment), "app_group_today_seconds": dict(group_today),
                "entertainment_today": {"quota_sec": ent_quota_today, "used_sec": entertainment_today,
                                        "remaining_sec": max(0, ent_quota_today - entertainment_today),
                                        "reporting_devices": reporting_devices, "devices_count": active_devices},
                "normal_seconds": sum(daily.values()) - sum(exceptions.values()), "extra_granted_seconds": grants, "pending_extra_seconds": pending_grants, "pending_reduced_seconds": pending_reduced,
                "entertainment_extra_granted_seconds": ent_grants, "pending_entertainment_extra_seconds": ent_pending_grants, "pending_entertainment_reduced_seconds": ent_pending_reduced,
                "pending_games_reduced_seconds": games_pending_reduced,
                "top_apps": top(apps), "top_domains": top(domains),
                "blocked_apps": top(blocked_apps_map), "blocked_domains": top(blocked_domains_map),
                "blocked_app_count": sum(blocked_apps_map.values()),
                "blocked_domain_count": sum(blocked_domains_map.values()),
                "blocked_count": sum(e.type in ("blocked_app", "blocked_domain") for e in events),
                "weekly_buckets": weekly_buckets,
                "eye_break_enabled": bool(child.eye_break_enabled),
                "pause_until": child.pause_until if child.pause_until > now() else 0,
                "requests": requests[-100:], "request_count": len(requests),
                "request_history": history, "pending_request_count": len(outstanding), "pending_requests": outstanding[:100],
                "submitted_task_count": db.scalar(select(func.count()).select_from(ChildTask).where(ChildTask.child_id == child_id, ChildTask.status == "submitted")) or 0}

    def task_view(row: ChildTask):
        return {
            "id": row.id,
            "child_id": row.child_id,
            "title": crypto.decrypt(row.title_enc),
            "note": crypto.decrypt(row.note_enc) if row.note_enc else "",
            "child_note": crypto.decrypt(row.child_note_enc) if row.child_note_enc else "",
            "reward_minutes": row.reward_minutes,
            "status": row.status,
            "created_at": row.created_at,
            "submitted_at": row.submitted_at,
            "submitted_device_id": row.submitted_device_id,
            "completed_at": row.completed_at,
            "command_id": row.command_id,
        }

    def device_task_view(row: ChildTask):
        return {
            "id": row.id,
            "title": crypto.decrypt(row.title_enc),
            "note": crypto.decrypt(row.note_enc) if row.note_enc else "",
            "child_note": crypto.decrypt(row.child_note_enc) if row.child_note_enc else "",
            "reward_minutes": row.reward_minutes,
            "status": row.status,
            "created_at": row.created_at,
            "submitted_at": row.submitted_at,
            "completed_at": row.completed_at,
        }

    async def push_child_view(child_id: str, *, exclude_device_id: str | None = None, sync_policy: bool = False):
        payload = {"sync_child_view": True}
        if sync_policy:
            payload["sync_policy"] = True
        with database.session() as db:
            device_ids = [
                row.id for row in db.scalars(
                    select(Device).where(Device.child_id == child_id, Device.revoked == False)
                )
                if row.id != exclude_device_id
            ]
        for device_id in device_ids:
            await push(device_id, payload)

    @app.get("/api/children/{child_id}/tasks")
    def list_tasks(child_id: str, actor=Depends(account), db=Depends(db_session)):
        owned(db, actor, child_id)
        rows = db.scalars(select(ChildTask).where(ChildTask.child_id == child_id).order_by(ChildTask.created_at.desc(), text("child_tasks.rowid DESC"))).all()
        return [task_view(row) for row in rows]

    @app.post("/api/children/{child_id}/tasks", status_code=201)
    async def create_task(child_id: str, body: TaskCreateInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id, True)
        row = ChildTask(
            id=uid(),
            child_id=child_id,
            title_enc=crypto.encrypt(body.title),
            note_enc=crypto.encrypt(body.note) if body.note else "",
            reward_minutes=body.reward_minutes,
            status="pending",
            created_at=stamp(),
        )
        db.add(row)
        audit(db, request, actor, child_id, "create_task", new={"id": row.id, "title": body.title, "reward_minutes": body.reward_minutes})
        db.commit()
        await push_child_view(child_id)
        return task_view(row)

    @app.post("/api/children/{child_id}/tasks/{task_id}/complete")
    async def complete_task(child_id: str, task_id: str, body: TaskCompleteInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        begin_write(db)
        child = owned(db, actor, child_id, True)
        task = db.scalar(select(ChildTask).where(ChildTask.id == task_id, ChildTask.child_id == child.id))
        if not task:
            raise HTTPException(404, "Không tìm thấy nhiệm vụ.")
        if task.status == "completed":
            return {"task": task_view(task), "duplicate": True}
        if task.status not in ("pending", "submitted"):
            raise HTTPException(409, "Nhiệm vụ không còn ở trạng thái chờ hoàn thành.")
        device = None
        if body.device_id:
            device = db.scalar(select(Device).where(Device.child_id == child.id, Device.revoked == False, Device.id == body.device_id))
        elif task.submitted_device_id:
            device = db.scalar(select(Device).where(Device.child_id == child.id, Device.revoked == False, Device.id == task.submitted_device_id))
        if not device and not body.device_id:
            device = db.scalar(select(Device).where(Device.child_id == child.id, Device.revoked == False).order_by(Device.last_seen.desc(), Device.id).limit(1))
        if not device:
            raise HTTPException(409, "Cần ghép ít nhất một máy của con trước khi thưởng giờ.")
        previous_status = task.status
        title = crypto.decrypt(task.title_enc)
        issued = now()
        local = datetime.fromtimestamp(issued, ZoneInfo(json.loads(child.policy)["timezone"]))
        reason = f"Thưởng nhiệm vụ: {title}"[:200]
        cmd_row = make_command(db, device, "add_time", f"{actor.id}:task:{task.id}", issued=issued,
                               seconds=task.reward_minutes * 60, day=local.date().isoformat(), reason=reason)
        task.status = "completed"
        task.completed_at = stamp(issued)
        task.command_id = cmd_row.id
        audit(db, request, actor, child.id, "complete_task", old={"status": previous_status},
              new={"id": task.id, "title": title, "reward_minutes": task.reward_minutes, "device_id": device.id})
        db.commit()
        await push(device.id)
        await push_child_view(child.id)
        return {"task": task_view(task), "duplicate": False, "device_id": device.id}

    @app.delete("/api/children/{child_id}/tasks/{task_id}")
    async def delete_task(child_id: str, task_id: str, request: Request, actor=Depends(parent), db=Depends(db_session)):
        owned(db, actor, child_id, True)
        task = db.scalar(select(ChildTask).where(ChildTask.id == task_id, ChildTask.child_id == child_id))
        if not task:
            raise HTTPException(404, "Không tìm thấy nhiệm vụ.")
        old = {"id": task.id, "status": task.status, "reward_minutes": task.reward_minutes}
        db.delete(task)
        audit(db, request, actor, child_id, "delete_task", old=old, new={"deleted": True})
        db.commit()
        await push_child_view(child_id)
        return {"deleted": True}

    @app.post("/api/device/tasks/{task_id}/submit")
    def submit_device_task(task_id: str, body: TaskSubmitInput, request: Request, device=Depends(device_auth), db=Depends(db_session)):
        from types import SimpleNamespace
        child = db.get(Child, device.child_id)
        if not child or child.deleted:
            raise HTTPException(410, "Child data deleted")
        task = db.scalar(select(ChildTask).where(ChildTask.id == task_id, ChildTask.child_id == child.id))
        if not task:
            raise HTTPException(404, "Không tìm thấy nhiệm vụ.")
        if task.status == "completed":
            return {"task": device_task_view(task), "duplicate": True, "already_completed": True}
        if task.status == "submitted":
            return {"task": device_task_view(task), "duplicate": True, "already_completed": False}
        if task.status != "pending":
            raise HTTPException(409, "Nhiệm vụ không ở trạng thái chờ làm.")
        title = crypto.decrypt(task.title_enc)
        task.status = "submitted"
        task.submitted_at = stamp()
        task.child_note_enc = crypto.encrypt(body.note) if body.note else ""
        task.submitted_device_id = device.id
        audit(db, request, SimpleNamespace(id=f"device:{device.id}"), child.id, "submit_task",
              old={"status": "pending"},
              new={"id": task.id, "title": title, "note": body.note, "reward_minutes": task.reward_minutes, "device_id": device.id})
        db.commit()
        return {"task": device_task_view(task), "duplicate": False, "already_completed": False}

    @app.put("/api/children/{child_id}/eye-break")
    def set_eye_break(child_id: str, body: EyeBreakInput, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        old = bool(child.eye_break_enabled)
        if old != body.enabled:
            child.eye_break_enabled = body.enabled
            audit(db, request, actor, child.id, "toggle_eye_break", old={"enabled": old}, new={"enabled": body.enabled})
        return {"eye_break_enabled": bool(child.eye_break_enabled)}

    @app.post("/api/children/{child_id}/pause")
    def start_parent_pause(child_id: str, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        old_until = child.pause_until if child.pause_until > now() else 0
        until = now() + 7200
        child.pause_until = until
        audit(db, request, actor, child.id, "parent_pause_start", old={"pause_until": old_until},
              new={"pause_until": until, "duration_sec": 7200})
        return {"pause_until": until, "remaining_sec": 7200}

    @app.delete("/api/children/{child_id}/pause")
    def stop_parent_pause(child_id: str, request: Request, actor=Depends(parent), db=Depends(db_session)):
        child = owned(db, actor, child_id, True)
        old_until = child.pause_until if child.pause_until > now() else 0
        child.pause_until = 0
        if old_until:
            audit(db, request, actor, child.id, "parent_pause_end", old={"pause_until": old_until}, new={"pause_until": 0})
        return {"pause_until": 0, "remaining_sec": 0}

    @app.get('/api/device/child-view')
    def device_child_view(device=Depends(device_auth), db=Depends(db_session)):
        from types import SimpleNamespace
        child = db.get(Child, device.child_id)
        if not child or child.deleted:
            raise HTTPException(410, 'Child data deleted')
        viewer = SimpleNamespace(role='child-view', child_id=child.id)
        report = reports(child.id, 1, viewer, db, history_device=device.id)
        history = [{key: item[key] for key in ('ts', 'status', 'requested_minutes', 'reason', 'message', 'granted_minutes') if item.get(key)}
                   for item in report['request_history']]
        tasks = [device_task_view(row) for row in db.scalars(
            select(ChildTask).where(ChildTask.child_id == child.id).order_by(ChildTask.created_at.desc(), text("child_tasks.rowid DESC")).limit(50)
        )]
        return {'name': crypto.decrypt(child.name_enc), 'day': report['through_date'],
                'top_apps': report['top_apps'], 'top_domains': report['top_domains'],
                'audit': recent_audits(child.id, viewer, db), 'tasks': tasks,
                'request_history': history, 'last_request': history[0] if history else None,
                'updated_at': stamp()}

    @app.get("/api/children/{child_id}/reports.csv")
    def export_report(child_id: str, actor=Depends(parent), db=Depends(db_session)):
        report = reports(child_id, 7, actor, db)
        last_day = date.fromisoformat(report["through_date"])
        output = StringIO(newline="")
        writer = csv.writer(output)
        writer.writerow(["Loại", "Ngày", "Mục", "Tổng giây", "Giây ngoại lệ", "Giây giải trí", "Lượt truy vấn"])
        for offset in range(6, -1, -1):
            day = (last_day - timedelta(days=offset)).isoformat()
            writer.writerow(["Thời lượng", day, "", report["daily_seconds"].get(day, 0),
                             report["exception_seconds"].get(day, 0), report["entertainment_daily_seconds"].get(day, 0), ""])
        for key, label in (("top_apps", "Ứng dụng"), ("top_domains", "Tên miền")):
            for entry in report[key]:
                subject = entry["subject"]
                if subject.startswith(("\t", "\r", "\n")) or subject.lstrip().startswith(("=", "+", "-", "@")):
                    subject = "'" + subject
                value = entry["value"]
                writer.writerow([label, "", subject, value if key == "top_apps" else "", "", "",
                                 value if key == "top_domains" else ""])
        return Response(output.getvalue().encode("utf-8-sig"), media_type="text/csv",
                        headers={"Content-Disposition": f'attachment; filename="kidsafe-report-{last_day}.csv"',
                                 "Cache-Control": "no-store"})

    @app.websocket("/api/device/ws")
    async def websocket(socket: WebSocket):
        # Authorization header prevents bearer leakage through URL, proxy logs or browser history.
        raw = socket.headers.get("authorization", "")
        with database.session() as db:
            token = db.get(DeviceToken, digest(raw.removeprefix("Bearer ")))
            if not raw.startswith("Bearer ") or not token or token.kind != "access" or token.expires <= now():
                await socket.close(code=1008)
                return
            device = db.get(Device, token.device_id)
            if not device or device.revoked:
                await socket.close(code=1008)
                return
            device_id, expires = device.id, token.expires
            initial = pending(db, device)
        await socket.accept()
        old = sockets.get(device_id)
        if old:
            await old.close(code=1000)
        sockets[device_id] = socket
        await socket.send_json({"commands": initial, "server_time": stamp()})
        try:
            while now() < expires:
                try:
                    await asyncio.wait_for(socket.receive_text(), timeout=min(30, max(1, expires - now())))
                except asyncio.TimeoutError:
                    await socket.send_json({"server_time": stamp()})
            await socket.close(code=1008)
        except (WebSocketDisconnect, RuntimeError):
            pass
        finally:
            if sockets.get(device_id) is socket:
                sockets.pop(device_id, None)

    from dashboard.routes import install
    install(app, account, parent, db_session, owned)
    return app
