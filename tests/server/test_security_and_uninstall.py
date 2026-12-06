"""Regression tests for R-F4-05 uninstall auth, F5-02/04/05/06 security fixes, and R-F4-04 audit."""
from contextlib import contextmanager
from datetime import datetime, timezone
import socket
import sys
import threading
import time
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy import select
import uvicorn

from agent.uninstall_auth import authorize_uninstall
from scripts.create_lab_tls import generate
from server.app import create_app, now, stamp
from server.config import Settings
from server.models import Account, Audit, Child, ChildTask, Device, DeviceToken, TimeDecision
from server.security import password_hash, totp_at
from test_backend import auth, child, enroll


@contextmanager
def _tls_server(app, tls_dir):
    pin = generate(tls_dir, [])
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    port = listener.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(
        app, log_level="error", access_log=False,
        ssl_keyfile=str(tls_dir / "server.key"), ssl_certfile=str(tls_dir / "server.crt"),
    ))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    try:
        deadline = time.monotonic() + 10
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.05)
        assert server.started
        yield f"https://localhost:{port}", tls_dir / "ca.crt", pin
    finally:
        server.should_exit = True
        thread.join(timeout=10)
        listener.close()


def test_login_and_totp_reject_cross_site_and_missing_browser_csrf(tmp_path):
    app = create_app(Settings(f"sqlite:///{tmp_path / 'csrf.db'}", b"a" * 32, b"b" * 32))
    with app.state.database.session() as db:
        db.add(Account(id="p1", username="parent1", password=password_hash("correct-pass1"), role="parent"))
    with TestClient(app, base_url="https://testserver") as client:
        assert client.post(
            "/api/auth/login",
            json={"username": "parent1", "password": "correct-pass1"},
            headers={"Origin": "https://evil.example"},
        ).status_code == 403
        assert client.post(
            "/api/auth/login",
            json={"username": "parent1", "password": "correct-pass1"},
            headers={"Sec-Fetch-Site": "cross-site"},
        ).status_code == 403
        page = client.get("/login")
        assert page.status_code == 200 and 'name="login-csrf"' in page.text
        token = page.text.split('name="login-csrf" content="', 1)[1].split('"', 1)[0]
        assert client.post(
            "/api/auth/login",
            json={"username": "parent1", "password": "correct-pass1"},
            headers={"Origin": "https://testserver", "Sec-Fetch-Site": "same-origin"},
        ).status_code == 403
        ok = client.post(
            "/api/auth/login",
            json={"username": "parent1", "password": "correct-pass1"},
            headers={"Origin": "https://testserver", "Sec-Fetch-Site": "same-origin", "X-CSRF-Token": token},
        )
        assert ok.status_code == 200
        assert client.post(
            "/api/auth/login/totp",
            json={"challenge": "x" * 24, "code": "123456"},
            headers={"Origin": "https://evil.example"},
        ).status_code == 403


def test_revoked_device_heartbeat_does_not_mutate_usage(tmp_path):
    app = create_app(Settings(f"sqlite:///{tmp_path / 'hb.db'}", b"a" * 32, b"b" * 32))
    with app.state.database.session() as db:
        db.add(Account(id="p1", username="parent1", password=password_hash("correct-pass1"), role="parent"))
    with TestClient(app, base_url="https://testserver") as client:
        login = client.post("/api/auth/login", json={"username": "parent1", "password": "correct-pass1"})
        client.headers["X-CSRF-Token"] = login.json()["csrf_token"]
        cid = child(client)
        device, _ = enroll(client, cid)
        today = datetime.now(timezone.utc).date().isoformat()
        client.post(
            "/api/device/heartbeat",
            json={"device_id": device["device_id"], "status": "active", "quota_used_sec": 120,
                  "policy_version": 1, "usage_date": today},
            headers=auth(device),
        ).raise_for_status()
        rev = client.delete(f"/api/children/{cid}/devices/{device['device_id']}")
        assert rev.status_code == 200
        hb = client.post(
            "/api/device/heartbeat",
            json={"device_id": device["device_id"], "status": "active", "quota_used_sec": 600,
                  "policy_version": 1, "usage_date": today},
            headers=auth(device),
        )
        assert hb.status_code == 200 and hb.json()["deletion_pending"] is True
        with app.state.database.session() as db:
            dev = db.get(Device, device["device_id"])
            assert '"normal_sec": 120' in dev.usage and '"normal_sec": 600' not in dev.usage
            rev_audit = db.scalar(select(Audit).where(Audit.child_id == cid, Audit.action == "revoke_device"))
            assert rev_audit is not None
            assert '"revoked": false' in app.state.crypto.decrypt(rev_audit.old).lower()
            assert '"revoked": true' in app.state.crypto.decrypt(rev_audit.new).lower()


def test_time_decision_reason_encrypted_and_decline_ownership_query_scoped(tmp_path):
    app = create_app(Settings(f"sqlite:///{tmp_path / 'enc.db'}", b"a" * 32, b"b" * 32))
    with app.state.database.session() as db:
        db.add(Account(id="p1", username="parent1", password=password_hash("correct-pass1"), role="parent"))
    with TestClient(app, base_url="https://testserver") as client:
        login = client.post("/api/auth/login", json={"username": "parent1", "password": "correct-pass1"})
        client.headers["X-CSRF-Token"] = login.json()["csrf_token"]
        cid1 = child(client)
        cid2 = child(client)
        dev1, _ = enroll(client, cid1)
        dev2, _ = enroll(client, cid2)
        req_ts = stamp()
        client.post(
            "/api/device/events",
            json={"events": [{"ts": req_ts, "device_id": dev1["device_id"], "child_id": cid1,
                              "type": "unlock_request", "subject": "more_time", "duration_sec": 300,
                              "policy_id": dev1["policy"]["payload"]["policy_id"]}]},
            headers={**auth(dev1), "Idempotency-Key": uuid4().hex},
        ).raise_for_status()
        assert client.post(
            f"/api/children/{cid1}/requests/decline",
            json={"device_id": dev2["device_id"], "request_ts": req_ts, "reason": "cross"},
        ).status_code == 404
        res = client.post(
            f"/api/children/{cid1}/requests/decline",
            json={"device_id": dev1["device_id"], "request_ts": req_ts, "reason": "Đến giờ đi ngủ rồi"},
        )
        assert res.status_code == 200
        with app.state.database.session() as db:
            td = db.get(TimeDecision, (dev1["device_id"], req_ts))
            assert td.reason.startswith("enc:") and "ngủ" not in td.reason
        report = client.get(f"/api/children/{cid1}/reports?days=1").json()
        assert report["request_history"][0]["reason"] == "Đến giờ đi ngủ rồi"


def test_retention_purges_old_child_tasks(tmp_path):
    app = create_app(Settings(f"sqlite:///{tmp_path / 'task.db'}", b"a" * 32, b"b" * 32))
    with app.state.database.session() as db:
        db.add(Account(id="p1", username="parent1", password=password_hash("correct-pass1"), role="parent"))
        db.add(Child(id="c1", parent_id="p1", name_enc=app.state.crypto.encrypt("An"), policy="{}"))
        db.add(ChildTask(id="old-t", child_id="c1", title_enc=app.state.crypto.encrypt("Old"),
                         reward_minutes=10, status="completed", created_at=stamp(now() - 95 * 86400)))
        db.add(ChildTask(id="new-t", child_id="c1", title_enc=app.state.crypto.encrypt("New"),
                         reward_minutes=10, status="pending", created_at=stamp()))
    app.state.retention()
    with app.state.database.session() as db:
        assert db.get(ChildTask, "old-t") is None
        assert db.get(ChildTask, "new-t") is not None


def test_uninstall_authorize_endpoint_lockout_totp_and_agent_helper(tmp_path):
    app = create_app(Settings(f"sqlite:///{tmp_path / 'uninstall.db'}", b"a" * 32, b"b" * 32))
    with app.state.database.session() as db:
        db.add(Account(id="p1", username="parent1", password=password_hash("correct-pass1"), role="parent"))
    with TestClient(app, base_url="https://testserver") as client:
        login = client.post("/api/auth/login", json={"username": "parent1", "password": "correct-pass1"})
        client.headers["X-CSRF-Token"] = login.json()["csrf_token"]
        cid = child(client)
        dev1, _ = enroll(client, cid)
        dev2, _ = enroll(client, cid)

        for _ in range(5):
            assert client.post("/api/device/uninstall-authorize",
                               json={"device_id": dev1["device_id"], "password": "wrong-password"}).status_code == 401
        assert client.post("/api/device/uninstall-authorize",
                           json={"device_id": dev1["device_id"], "password": "correct-pass1"}).status_code == 423
        with app.state.database.session() as db:
            db.get(Account, "p1").locked_until = 0

        setup = client.post("/api/auth/totp/setup").json()
        code_enable = totp_at(setup["secret"], now() // 30)
        client.post("/api/auth/totp/enable", json={"code": code_enable}).raise_for_status()

        need_totp = client.post("/api/device/uninstall-authorize",
                                json={"device_id": dev1["device_id"], "password": "correct-pass1"})
        assert need_totp.status_code == 200 and need_totp.json()["totp_required"] is True

        # Advance 1 step to avoid replay rejection with enable step
        totp_next = totp_at(setup["secret"], now() // 30 + 1)
        ok = client.post("/api/device/uninstall-authorize",
                         json={"device_id": dev1["device_id"], "password": "correct-pass1", "totp_code": totp_next})
        assert ok.status_code == 200 and ok.json()["authorized"] is True
        with app.state.database.session() as db:
            d1 = db.get(Device, dev1["device_id"])
            assert d1.revoked is True and d1.deleted_ack is True and d1.status == "uninstalled"
            assert not db.scalars(select(DeviceToken).where(DeviceToken.device_id == d1.id)).all()
            ev = db.scalar(select(Audit).where(Audit.child_id == cid, Audit.action == "device_uninstall"))
            assert ev is not None

        # Test agent.uninstall_auth over pinned TLS against dev2 (via interactive prompt_fn) and TOTP-free account
        with app.state.database.session() as db:
            db.add(Account(id="p2", username="parent2", password=password_hash("correct-pass2"), role="parent"))
        with TestClient(app, base_url="https://testserver") as client2:
            l2 = client2.post("/api/auth/login", json={"username": "parent2", "password": "correct-pass2"})
            client2.headers["X-CSRF-Token"] = l2.json()["csrf_token"]
            cid2 = child(client2)
            dev_tls, _ = enroll(client2, cid2)
        with _tls_server(app, tmp_path / "tls") as (base_url, ca_file, pin):
            cfg = tmp_path / "config.json"
            cfg.write_text(
                f'{{"device_id": "{dev_tls["device_id"]}", "server_url": "{base_url}", "ca_file": "{ca_file.as_posix()}", "certificate_pin": "{pin}"}}',
                encoding="utf-8",
            )
            assert not authorize_uninstall(cfg, prompt_fn=lambda **_: None)
            assert authorize_uninstall(cfg, password="correct-pass2") is True
            # Also verify TOTP interactive prompt flow on dev2
            cfg2 = tmp_path / "config2.json"
            cfg2.write_text(
                f'{{"device_id": "{dev2["device_id"]}", "server_url": "{base_url}", "ca_file": "{ca_file.as_posix()}", "certificate_pin": "{pin}"}}',
                encoding="utf-8",
            )
            assert not authorize_uninstall(cfg2, prompt_fn=lambda **_: None)
            # Re-verify wrong password followed by cancel returns False cleanly
            calls = []
            def bad_then_cancel(**kw):
                calls.append(kw)
                return ("wrong-password", "") if len(calls) == 1 else None
            assert authorize_uninstall(cfg2, prompt_fn=bad_then_cancel) is False
            assert len(calls) == 2 and calls[1]["error"]
            # Also verify --password-stdin CLI path returns EXIT_TOTP_REQUIRED (2) when TOTP is omitted
            import io
            from agent.uninstall_auth import EXIT_TOTP_REQUIRED, main as uninstall_main
            old_stdin = sys.stdin
            try:
                sys.stdin = io.StringIO('{"password":"correct-pass1"}')
                assert uninstall_main(["--config", str(cfg2), "--password-stdin"]) == EXIT_TOTP_REQUIRED
            finally:
                sys.stdin = old_stdin


def test_legacy_scrypt_password_upgrades_to_argon2id_on_login(tmp_path):
    import hashlib
    import secrets as _secrets

    salt = _secrets.token_bytes(16)
    legacy = f"scrypt$16384$8$1${salt.hex()}${hashlib.scrypt(b'legacy-pass10', salt=salt, n=16384, r=8, p=1, dklen=32).hex()}"
    app = create_app(Settings(f"sqlite:///{tmp_path / 'rehash.db'}", b"a" * 32, b"b" * 32))
    with app.state.database.session() as db:
        db.add(Account(id="p1", username="legacy1", password=legacy, role="parent"))
    with TestClient(app, base_url="https://testserver") as client:
        res = client.post("/api/auth/login", json={"username": "legacy1", "password": "legacy-pass10"})
        assert res.status_code == 200
    with app.state.database.session() as db:
        upgraded = db.get(Account, "p1").password
        assert upgraded.startswith("$argon2id$")
