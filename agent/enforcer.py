"""Deterministic quota/lifecycle engine. Windows actions are injected separately.

R-F1: monotonic accounting; D017: exceptions are independent from normal usage.
An untrusted large reboot clock jump freezes the calendar until authenticated sync.
"""
from __future__ import annotations

from datetime import datetime, timezone, timedelta
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError


def timezone_for(name):
    try:
        return ZoneInfo(name)
    except ZoneInfoNotFoundError:
        if name in ("Asia/Ho_Chi_Minh", "Asia/Saigon"):
            return timezone(timedelta(hours=7))
        raise


class Enforcer:
    def __init__(self, store, policy, monotonic, wall_time):
        self.store, self.policy, self.monotonic = store, policy, monotonic
        self.previous_mono = monotonic()
        saved = store.get("trusted_time")
        if saved is None:
            # Production must seed trusted_time from pinned server before enforcement.
            raise ValueError("Authenticated server time required on first start")
        self.trusted = float(saved)
        self.clock_suspect = abs(wall_time() - self.trusted) > 300
        if not self.clock_suspect:
            self.trusted = max(self.trusted, wall_time())
        # A daily override keeps its signed deadline across reboot. Legacy
        # grants continue to end at restart, and neither can gain extra time.
        if self.store.get("override_mode") != "until_midnight":
            self.store.put("override_until", 0)
        self.wall_time = wall_time
        self.wall_offset = wall_time() - self.trusted
        if self.clock_suspect:
            self.store.clock_audit(self.trusted, wall_time())
        self.last_visible = None
        self.warnings = set()
        self.stopped = False

    def sync_time(self, timestamp):
        if timestamp < self.trusted - 300:
            raise ValueError("Server time rollback exceeds tolerance")
        self.trusted = max(self.trusted, float(timestamp))
        self.clock_suspect = False
        self.wall_offset = self.wall_time() - self.trusted
        self.store.put("trusted_time", self.trusted)

    def visible(self):
        current = self.monotonic()
        if self.last_visible is None:
            # Installation and the wait for the child's first visible tray are
            # wall-clock time, not screen time.
            self.trusted += max(0, current - self.previous_mono)
            self.previous_mono = current
        self.last_visible = current

    def current_day(self):
        return datetime.fromtimestamp(self.trusted, timezone_for(self.policy["timezone"]))

    def usage(self, day=None):
        day = day or self.current_day().date().isoformat()
        row = self.store.db.execute("SELECT normal,exception FROM usage WHERE day=?", (day,)).fetchone()
        return row if row else (0.0, 0.0)

    def budget(self, day=None):
        now = self.current_day()
        day = day or now.date().isoformat()
        allocation = self.policy["allocation"]
        key = "weekend_sec" if datetime.fromisoformat(day).weekday() >= 5 else "weekday_sec"
        effective = allocation.get("effective_date", "0001-01-01")
        limit = self.store.get("allocation_limit")
        def share(period):
            amount = allocation.get("previous_" + period, allocation[period]) if day < effective else allocation[period]
            if limit and day >= limit.get("effective_date", "0001-01-01"):
                amount = min(amount, limit[period])
            return amount
        amount = share(key)
        if key == "weekday_sec" and day in self.policy.get("holiday_dates", ()):
            if self.policy["weekend_quota_sec"] < self.policy["weekday_quota_sec"]:
                amount = min(amount, share("weekend_sec"))
            else:
                amount += self.policy.get("holiday_credit_sec", {}).get(day, 0)
        amount += self.store.get("extra:" + day, 0)
        amount -= self.store.get("reduced:" + day, 0)
        return max(0, amount)

    def reason(self):
        if self.stopped:
            return "tray_missing"
        if self.clock_suspect:
            return "clock_uncertain"
        if self.store.get("forced_lock", False):
            return "parent_lock"
        if self.store.get("override_until", 0) > self.trusted:
            return None
        now = self.current_day()
        if not self.policy["schedule"][now.weekday()][now.hour * 2 + now.minute // 30]:
            return "outside_schedule"
        if self.usage()[0] >= self.budget():
            return "quota_exhausted"
        return None

    def _time_reduction(self, target, day, seconds):
        if target == "normal":
            return "reduced:" + day, min(seconds, max(0, int(self.budget(day) - self.usage(day)[0])))

        key = ("games_reduced:" if target == "games" else "entertainment_reduced:") + day
        peer = self.store.get("entertainment_peer_usage", {})
        if peer.get("day") != day:
            peer = {}
        if target == "games":
            group = self.policy.get("app_groups", {}).get("games", {})
            mode = group.get("mode", "entertainment")
            if not group.get("enabled", True) or mode not in ("custom", "entertainment"):
                return key, 0
            if mode == "custom":
                used = self.store.get("app_group_usage", {}).get(day, {}).get("games", 0)
                used += peer.get("groups", {}).get("games", 0)
                left = group["quota_sec"] - used - self.store.get(key, 0)
                return key, min(seconds, max(0, int(left)))

        limits = [self.policy.get("entertainment_quota_sec", 0)]
        limits.extend(self.policy[name] for name in ("weekday_quota_sec", "weekend_quota_sec") if name in self.policy)
        allowance = (min(limits) + self.store.get("entertainment_extra:" + day, 0)
                     + self.store.get("entertainment_peer_delta:" + day, 0)
                     - self.store.get("entertainment_reduced:" + day, 0))
        if target == "games":
            allowance -= self.store.get(key, 0)
        used = self.store.get("entertainment_usage", {}).get(day, 0) + peer.get("seconds", 0)
        return key, min(seconds, max(0, int(allowance - used)))

    def tick(self, *, locked=False, idle_seconds=0):
        current = self.monotonic()
        elapsed = current - self.previous_mono
        if elapsed < 0:
            raise ValueError("Monotonic clock went backwards")
        self.previous_mono = current
        # A tray lease cannot keep enforcement running after a crash/logoff.
        if self.last_visible is None or current - self.last_visible > 5:
            self.stopped = True
            return {"stop": True, "reason": "tray_missing", "warnings": []}
        notices = []
        # Process boundaries in one-second slices even after suspended worker scheduling.
        remaining = elapsed
        if elapsed > 2.5 or current - self.last_visible > 2.5:
            # A suspend, lock-screen desktop freeze, or stalled worker is not active usage.
            self.trusted += elapsed
            self.store.put("trusted_time", self.trusted)
            return {"stop": False, "reason": self.reason(), "warnings": [], "remaining_sec": max(0, self.budget() - self.usage()[0]), "clock_suspect": self.clock_suspect}
        with self.store.transaction() as db:
            while remaining > 0:
                step = min(1.0, remaining)
                reason = self.reason()
                day = self.current_day().date().isoformat()
                if reason is None and not locked and idle_seconds <= 300:
                    override = self.store.get("override_until", 0) > self.trusted
                    normal, exception = self.usage(day)
                    budget = self.budget(day)
                    charge = min(step, self.store.get("override_until") - self.trusted) if override else min(step, max(0, budget - normal))
                    db.execute("INSERT INTO usage(day,normal,exception) VALUES (?,?,?) ON CONFLICT(day) DO UPDATE SET normal=normal+excluded.normal, exception=exception+excluded.exception", (day, 0 if override else charge, charge if override else 0))
                    left = budget - normal - charge
                    for threshold in (600, 300, 60):
                        identity = (day, budget, threshold)
                        if not override and 0 < left <= threshold <= budget - normal and identity not in self.warnings:
                            self.warnings.add(identity)
                            notices.append(threshold)
                self.trusted += step
                remaining -= step
            self.store.write(db, "trusted_time", self.trusted)
        if abs(self.wall_time() - self.trusted - self.wall_offset) > 300:
            if not self.clock_suspect:
                self.store.clock_audit(self.trusted, self.wall_time())
            self.clock_suspect = True
        return {"stop": False, "reason": self.reason(), "warnings": notices, "remaining_sec": max(0, self.budget() - self.usage()[0]), "clock_suspect": self.clock_suspect}

    def command(self, payload):
        """Call only after signature, device and expiration verification."""
        if payload["device_id"] != self.policy["device_id"]:
            raise ValueError("Wrong command target")
        sequence = payload["sequence"]
        with self.store.transaction() as db:
            last = self.store.get("command_sequence", 0)
            if db.execute("SELECT 1 FROM applied_commands WHERE id=?", (payload["id"],)).fetchone():
                return False
            expires = datetime.fromisoformat(payload["expires_at"].replace("Z", "+00:00")).timestamp()
            issued = datetime.fromisoformat(payload["issued_at"].replace("Z", "+00:00")).timestamp()
            if (expires <= self.trusted and payload["type"] not in ("delete_data", "reduce_budget", "reduce_time")) or issued > self.trusted + 30:
                raise ValueError("Expired or future command")
            kind = payload["type"]
            if sequence <= last and kind in ("lock", "unlock", "normal"):
                # Record/ACK a delayed state command without resurrecting its effect.
                db.execute("INSERT INTO applied_commands VALUES (?,?)", (payload["id"], sequence))
                pending = self.store.get("pending_acks", [])
                self.store.write(db, "pending_acks", pending + [payload["id"]])
                return False
            seconds = payload.get("seconds", 900)
            daily_override = kind == "unlock" and payload.get("mode") == "until_midnight"
            if daily_override and not 0 < expires - issued <= 26 * 3600:
                raise ValueError("Daily override must end within the local day")
            if not daily_override and kind == "unlock" and (type(seconds) is not int or not 0 < seconds <= 900):
                raise ValueError("Grant must be at most 15 minutes")
            if kind in ("add_time", "reduce_time") and (type(seconds) is not int or not 0 < seconds <= 86400):
                raise ValueError("Adjusted time must be between 1 second and 24 hours")
            if kind == "lock":
                self.store.write(db, "forced_lock", True)
                self.store.write(db, "override_until", 0)
                self.store.write(db, "override_mode", None)
            elif kind == "unlock":
                self.store.write(db, "forced_lock", False)
                self.store.write(db, "override_until", expires if daily_override else min(issued + seconds, expires))
                self.store.write(db, "override_mode", "until_midnight" if daily_override else None)
            elif kind == "normal":
                self.store.write(db, "forced_lock", False)
                self.store.write(db, "override_until", 0)
                self.store.write(db, "override_mode", None)
            elif kind == "add_time":
                day = payload.get("day", self.current_day().date().isoformat())
                datetime.strptime(day, "%Y-%m-%d")
                target = payload.get("target", "normal")
                if target not in ("normal", "entertainment"):
                    raise ValueError("Unknown time target")
                store_key = "entertainment_extra:" + day if target == "entertainment" else "extra:" + day
                self.store.write(db, store_key, self.store.get(store_key, 0) + seconds)
                if payload.get("request_ts"):
                    approvals = self.store.get("applied_approvals", {})
                    ts = payload["request_ts"]
                    approvals[ts] = {"ts": ts, "status": "acknowledged", "reason": payload.get("reason", ""),
                                     "requested_minutes": payload["requested_minutes"], "granted_minutes": seconds // 60,
                                     "target": target}
                    self.store.write(db, "applied_approvals", approvals)
            elif kind == "reduce_time":
                day = payload.get("day", self.current_day().date().isoformat())
                datetime.strptime(day, "%Y-%m-%d")
                target = payload.get("target", "normal")
                if target not in ("normal", "entertainment", "games"):
                    raise ValueError("Unknown time target")
                delta = 0
                if expires > self.trusted and day == self.current_day().date().isoformat():
                    key, delta = self._time_reduction(target, day, seconds)
                    if delta:
                        self.store.write(db, key, self.store.get(key, 0) + delta)
                results = dict(self.store.get("command_results") or {})
                results[payload["id"]] = {"applied_seconds": delta}
                self.store.write(db, "command_results", results)
            elif kind == "reduce_budget":
                allocation = dict(self.store.get("allocation_limit") or self.policy["allocation"])
                for key in ("weekday_sec", "weekend_sec"):
                    value = payload[key]
                    if type(value) is not int or not 0 <= value <= allocation[key]:
                        raise ValueError("Reduction cannot increase allocation")
                    allocation[key] = value
                allocation["effective_date"] = payload.get("effective_date", self.current_day().date().isoformat())
                allocation["policy_version"] = self.policy['version']
                self.store.write(db, "allocation_limit", allocation)
            elif kind == "delete_data":
                today_day = self.current_day().date().isoformat()
                used_today = int(round(self.usage(today_day)[0]))
                db.execute("DELETE FROM events")
                db.execute("DELETE FROM batches")
                db.execute("DELETE FROM usage")
                db.execute("DELETE FROM security_audit")
                db.execute("DELETE FROM state WHERE key NOT IN ('command_sequence','trusted_time','credentials_dpapi')")
                self.store.write(db, "final_usage", {"usage_date": today_day, "quota_used_sec": used_today})
                self.store.write(db, "deletion_generation", payload.get("generation", sequence))
                self.stopped = True
            else:
                raise ValueError("Unknown command")
            db.execute("INSERT INTO applied_commands VALUES (?,?)", (payload["id"], sequence))
            self.store.write(db, "command_sequence", max(last, sequence))
            pending = self.store.get("pending_acks", [])
            if payload["id"] not in pending:
                self.store.write(db, "pending_acks", pending + [payload["id"]])
        return True
