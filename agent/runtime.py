"""Service coordinator. Only an explicitly configured child lab may enforce policy."""
from __future__ import annotations

import base64
from datetime import datetime, timezone
import json
import math
from pathlib import Path
import queue
import re
import threading
import time
import uuid
import subprocess

from agent.dns_proxy import DNSProxy, Resolver
from agent.enforcer import Enforcer
from agent.ipc import TrayIPC
from agent.policy import verify_envelope
from agent.storage import Store
from agent.sync import DeviceSync
from agent.transport import PinnedHTTPS, HTTPFailure
from agent.browser_rules import apply_browser_rules, browser_domains, web_policy_notice
from agent.windows import flush_dns_cache, protect_secret, session_locked_for_pid, unprotect_secret, verify_tray_peer
from agent.apps import AppMonitor, AppRules
from agent.app_groups import AppGroups
from agent.entertainment import EntertainmentCounter


class Runtime:
    def __init__(self, config_path, stop=None):
        self.config_path = Path(config_path).resolve()
        self.config = json.loads(self.config_path.read_text(encoding='utf-8-sig'))
        if self.config.get('lab_enforcement') is not True:
            raise ValueError('Child lab configuration required')
        self.stop = stop or threading.Event()
        self.network_wake = threading.Event()
        self.policy_wake = threading.Event()
        self.initial_sync = threading.Event()
        self.store = Store(self.config['database'])
        encrypted = self.store.get('credentials_dpapi')
        self.cleanup_complete = self.store.get('deletion_generation') is not None and not encrypted
        if self.cleanup_complete:
            self.cleanup_pending = True
            return
        credentials = json.loads(unprotect_secret(base64.b64decode(encrypted))) if encrypted else {}
        self.transport = PinnedHTTPS(self.config['server_url'], self.config['ca_file'], self.config['certificate_pin'])
        self.sync = DeviceSync(self.store, self.transport, credentials, self.config['signing_public_key'])
        self.sync.policy_wake = self.policy_wake
        self.sync.network_wake = self.network_wake
        if not encrypted:
            response = self.sync.enroll(self.config['enrollment_code'], self.config['fingerprint'], self.config['device_name'])
            self.sync.persist_credentials()  # Current service identity DPAPI, never child-readable.
            snapshot = {'device_id': credentials['device_id'], 'status': 'tray_unavailable',
                        'quota_used_sec': 0, 'exception_used_sec': 0,
                        'policy_version': response['policy']['payload']['version'],
                        'usage_date': datetime.now(timezone.utc).date().isoformat()}
            trusted = self.sync.heartbeat(snapshot)['server_time']
            self.store.put('trusted_time', datetime.fromisoformat(trusted).timestamp())
        if self.store.get('trusted_time') is None:
            # Recover a crash after enrollment persisted credentials but before time sync.
            envelope = self.store.get('policy_envelope')
            response = self.sync.heartbeat({
                'device_id': credentials['device_id'], 'status': 'tray_unavailable',
                'quota_used_sec': 0, 'policy_version': envelope['payload']['version'],
                'usage_date': datetime.now(timezone.utc).date().isoformat()})
            self.store.put('trusted_time', datetime.fromisoformat(response['server_time']).timestamp())
        if self.config.pop('enrollment_code', None) or (credentials.get('device_id') and self.config.get('device_id') != credentials.get('device_id')):
            if credentials.get('device_id'):
                self.config['device_id'] = credentials['device_id']
            pending_config = self.config_path.with_suffix('.new')
            pending_config.write_text(json.dumps(self.config, indent=2), encoding='utf-8')
            pending_config.replace(self.config_path)
        self.cleanup_pending = self.store.get('deletion_generation') is not None
        if self.cleanup_pending:
            return
        envelope = self.store.get('policy_envelope')
        self.policy = verify_envelope(envelope, self.config['signing_public_key'], credentials['device_id'])
        self.engine = Enforcer(self.store, self.policy, time.monotonic, time.time)
        self.guard = threading.RLock()
        self.monitor_guard = threading.Lock()
        self.snapshot = {'stop': False, 'reason': None, 'warnings': []}
        self.command_notices = []
        self.observation = {'locked': True, 'idle_seconds': 301}
        self._session_locked = False
        self._power_suspended = False
        self._shutting_down = False
        self.ipc = None
        self.dns = None
        self.dns_v6 = None
        self.resolver = None
        self.explanation = None
        self.explanation_ack = None
        self.tray_pid = None
        self.entertainment = EntertainmentCounter(self.store)
        self.app_groups = AppGroups(self.policy)
        self.monitor = AppMonitor(
            self.config['child_username'], AppRules(self.policy['app_mode'], self.policy['apps']),
            self.event, self.explain, on_usage=self.record_group_usage,
            group_block=self.group_block, explain_group=self.explain_group,
            on_observed=self.record_observed_app,
        )
        with self.guard:
            self.apply_incoming()

    def _entertainment_quota_today(self, day):
        app_groups = getattr(self, 'app_groups', None)
        base = app_groups.quota if app_groups is not None else self.policy.get('entertainment_quota_sec', 0)
        extra = int(self.store.get('entertainment_extra:' + day, 0))
        peer_delta = int(self.store.get('entertainment_peer_delta:' + day, 0))
        reduced = int(self.store.get('entertainment_reduced:' + day, 0))
        return max(0, int(base) + extra + peer_delta - reduced)

    def _entertainment_device_cap_today(self, day):
        alloc = self.policy.get('allocation', {})
        if 'entertainment_sec' not in alloc:
            return None
        extra = int(self.store.get('entertainment_extra:' + day, 0))
        reduced = int(self.store.get('entertainment_reduced:' + day, 0))
        return max(0, int(alloc['entertainment_sec']) + extra - reduced)

    def record_group_usage(self, name, digest, elapsed):
        if digest is None:
            return
        with self.guard:
            groups = self.app_groups.matches(name, digest)
            if groups:
                group = groups[0]
                self.entertainment.record_interval(
                    elapsed, self.engine.trusted, self.policy['timezone'], group=group,
                    entertainment=self.app_groups.mode(group) == 'entertainment',
                )

    def record_observed_app(self, name, digest):
        if not name or not digest or len(digest) != 64:
            return
        if not re.fullmatch(r'[\w. ()\[\]-]+\.[eE][xX][eE]', name) or len(name) > 100:
            return
        digest = digest.lower()
        if any(c not in '0123456789abcdef' for c in digest):
            return
        with self.guard:
            if self.store.get('deletion_generation') is not None:
                return
            observed = dict(self.store.get('observed_apps') or {})
            key = f'{name.casefold()}:{digest}'
            observed[key] = {'name': name, 'sha256': digest, 'last_seen': int(self.engine.trusted)}
            if len(observed) > 200:
                ordered = sorted(observed.items(), key=lambda item: item[1].get('last_seen', 0), reverse=True)[:200]
                observed = dict(ordered)
            self.store.put('observed_apps', observed)

    def group_block(self, name, digest):
        with self.guard:
            day = self.engine.current_day().date().isoformat()
            group_caps = self.policy.get('allocation', {}).get('group_sec')
            return self.app_groups.block_notice(name, digest, self.engine.current_day(), self.entertainment,
                                                entertainment_quota=self._entertainment_quota_today(day),
                                                entertainment_device_cap=self._entertainment_device_cap_today(day),
                                                group_device_caps=group_caps,
                                                games_reduction=self.store.get('games_reduced:' + day, 0))

    def event(self, kind, subject='', duration=0):
        # Windows filenames can contain URL punctuation; retain a safe app label,
        # never let an executable filename poison the strict event queue schema.
        subject = ''.join('_' if char in '/\\?#:@' or ord(char) < 32 else char for char in str(subject))[:253]
        self.store.queue({'ts': datetime.fromtimestamp(self.engine.trusted, timezone.utc).isoformat(),
                          'device_id': self.sync.credentials['device_id'],
                          'child_id': self.sync.credentials['child_id'], 'type': kind,
                          'subject': subject, 'duration_sec': int(duration),
                          'policy_id': str(self.policy.get('policy_id', self.policy['version']))})

    def lease(self, payload):
        idle = payload.get('idle_seconds')
        if type(payload.get('locked')) is not bool or type(idle) not in (int, float) or not 0 <= idle <= 2**32:
            raise ValueError('Invalid session observation')
        with self.guard:
            self.observation = {'locked': payload['locked'], 'idle_seconds': idle}
            foreground = payload.get('foreground_pid')
            if type(foreground) is not int or foreground < 0:
                raise ValueError('Invalid foreground process')
            self.foreground_pid = foreground
            self.tray_pid = payload['pid']
            self.explanation_ack = payload.get('explanation_ack')
            shown = payload.get('decision_notice_ack')
            if isinstance(shown, str):
                history = self.store.get('child_view', {}).get('request_history', [])
                if shown in self.store.get('applied_approvals', {}) or any(item['ts'] == shown and item['status'] != 'pending' for item in history):
                    seen = self.store.get('shown_decisions', [])
                    if shown not in seen:
                        self.store.put('shown_decisions', [*seen, shown])
            shown_task = payload.get('task_notice_ack')
            if isinstance(shown_task, str) and shown_task:
                tasks = self.store.get('child_view', {}).get('tasks', [])
                if any(item.get('id') == shown_task for item in tasks):
                    seen_tasks = self.store.get('shown_task_notices', [])
                    if shown_task not in seen_tasks:
                        self.store.put('shown_task_notices', [*seen_tasks[-199:], shown_task])
            self.engine.visible()
            if getattr(self, 'resolver', None) and getattr(self, 'browser_rule_domains', None) is None:
                self.sync_browser_rules(self.resolver.blocked)

    def status(self, *, consume=False):
        with self.guard:
            result = dict(self.snapshot)
            result['child_view'] = self.child_view()
            if getattr(self, 'browser_rules_revision', None):
                result['browser_rules_revision'] = self.browser_rules_revision
            if self.explanation:
                result['explanation'] = {key: self.explanation[key] for key in ('id', 'subject', 'text')}
            if self.command_notices:
                result['notices'] = list(self.command_notices)
                if consume:
                    self.command_notices.clear()
            if consume:
                self.snapshot['warnings'] = []
            return result

    def child_view(self):
        day = self.engine.current_day().date().isoformat()
        normal, _ = self.engine.usage()
        cached = self.store.get('child_view', {})
        history = cached.get('request_history', [])
        approvals = self.store.get('applied_approvals', {})
        if approvals:
            rows = {item['ts']: item for item in history}
            for ts, approval in approvals.items():
                rows[ts] = {**rows.get(ts, {}), **approval}
            history = sorted(rows.values(), key=lambda item: item['ts'], reverse=True)
        seen = set(self.store.get('shown_decisions', []))
        notice = next((item for item in reversed(history)
                       if item['status'] in ('acknowledged', 'declined') and item['ts'] not in seen), None)
        if cached.get('day') != day:
            next_cached = {'name': cached.get('name', ''), 'top_apps': [], 'top_domains': [], 'audit': cached.get('audit', [])}
            if 'tasks' in cached:
                next_cached['tasks'] = cached['tasks']
            cached = next_cached
        tasks = cached.get('tasks', [])
        seen_tasks = set(self.store.get('shown_task_notices', []))
        task_notice = next((item for item in reversed(tasks)
                            if item.get('status') == 'pending' and item.get('id') not in seen_tasks), None)
        peer = self.store.get('entertainment_peer_usage', {})
        entertainment_used = self.entertainment.used(day) + (peer.get('seconds', 0) if peer.get('day') == day else 0)
        requested = self.store.get('time_request')
        if requested and requested.get('day') != day:
            requested = None
        server_request = next((item for item in history if requested and item['ts'] == requested['ts']),
                              cached.get('last_request'))
        if requested and server_request and server_request.get('ts') == requested['ts']:
            requested = {**requested, 'status': server_request['status'], 'reason': server_request.get('reason', '')}
        budget = self.engine.budget(day)
        ent_quota = self._entertainment_quota_today(day)
        ent_remaining = max(0, int(ent_quota - entertainment_used))
        ent_cap = self._entertainment_device_cap_today(day)
        if ent_cap is not None:
            ent_remaining = min(ent_remaining, max(0, int(ent_cap - self.entertainment.used(day))))
        return {**cached, 'day': day, 'timezone': self.policy['timezone'], 'remaining_sec': max(0, math.ceil(budget - normal)),
                'budget_sec': int(budget), 'entertainment_quota_sec': ent_quota,
                'entertainment_remaining_sec': ent_remaining,
                'reason': self.engine.reason(), 'request': requested, 'request_history': history, 'decision_notice': notice,
                'tasks': tasks, 'task_notice': task_notice,
                'override_active': self.store.get('override_until', 0) > self.engine.trusted and self.engine.reason() is None,
                'offline': self.engine.trusted - self.store.get('child_view_synced', 0) > 75}

    def submit_task(self, task_id, note=''):
        if not isinstance(task_id, str) or not 1 <= len(task_id) <= 128 or any(ch in task_id for ch in '/\\?# \t\r\n'):
            raise ValueError('Invalid task identifier')
        if not isinstance(note, str) or len(note) > 200 or any(ord(ch) < 32 for ch in note):
            raise ValueError('Invalid task note')
        clean_note = ' '.join(note.split())
        response = self.sync.call('POST', f'/api/device/tasks/{task_id}/submit', {'note': clean_note})
        updated = response.get('task') if isinstance(response, dict) else None
        with self.guard:
            cached = dict(self.store.get('child_view') or {})
            tasks = list(cached.get('tasks') or [])
            if updated:
                tasks = [updated if item.get('id') == task_id else item for item in tasks]
            else:
                tasks = [{**item, 'status': 'submitted', 'child_note': clean_note} if item.get('id') == task_id else item for item in tasks]
            cached['tasks'] = tasks
            self.store.put('child_view', cached)
            seen_tasks = self.store.get('shown_task_notices', [])
            if task_id not in seen_tasks:
                self.store.put('shown_task_notices', [*seen_tasks[-199:], task_id])
            self.network_wake.set()
        return response

    def request_time(self, minutes, message='', kind='more_time'):
        if type(minutes) is not int or not 1 <= minutes <= 1440:
            raise ValueError('Choose between 1 and 1440 minutes')
        if kind not in ('more_time', 'entertainment_time'):
            raise ValueError('Invalid request type')
        if not isinstance(message, str) or len(message) > 200 or any(ord(ch) < 32 for ch in message):
            raise ValueError('Invalid request message')
        with self.guard:
            day = self.engine.current_day().date().isoformat()
            cached = self.store.get('child_view', {})
            history = cached.get('request_history', [])
            last_req = cached.get('last_request')
            saved_map = dict(self.store.get('time_requests') or {})
            current = saved_map.get(kind)
            if current is None and (legacy := self.store.get('time_request')) and legacy.get('kind', 'more_time') == kind:
                current = legacy
            if current and current.get('day') == day:
                matched = next((item for item in history if item['ts'] == current['ts']),
                               last_req if last_req and last_req.get('ts') == current['ts'] else None)
                status = matched['status'] if matched else current['status']
                if status not in ('acknowledged', 'declined') and self.engine.trusted - current['created'] < 600:
                    return {'queued': False, 'pending': True}
            ts = datetime.fromtimestamp(self.engine.trusted, timezone.utc).isoformat()
            metadata = {'ts': ts, 'day': day, 'kind': kind,
                        'created': self.engine.trusted, 'minutes': minutes, 'status': 'queued'}
            event = {'ts': ts, 'device_id': self.sync.credentials['device_id'],
                     'child_id': self.sync.credentials['child_id'], 'type': 'unlock_request',
                     'subject': kind, 'duration_sec': minutes * 60,
                     'policy_id': str(self.policy.get('policy_id', self.policy['version']))}
            saved_map[kind] = metadata
            queued = self.store.queue(event, state_updates={'time_request': metadata, 'time_requests': saved_map}, request_note=message.strip())
            if queued:
                self.network_wake.set()
            return {'queued': bool(queued), 'offline': self.child_view()['offline']}

    def explain(self, subject):
        with self.guard:
            return self._explain(subject)

    def explain_group(self, subject, message):
        with self.guard:
            return self._explain(subject, message)

    def _explain(self, subject, message=None):
        text = message or f'Ứng dụng "{subject}" đang bị chặn theo quy định của gia đình.\n\nNếu cần dùng cho việc học, em hãy nhờ ba mẹ cho phép trong KidSafe nhé.'
        same_notice = self.explanation and self.explanation['subject'] == subject and self.explanation['text'] == text
        if self.explanation and not same_notice and time.monotonic() > self.explanation['deadline']:
            # The previous process may have closed or become allowed before ACK.
            self.explanation = self.explanation_ack = None
        if self.explanation:
            if not same_notice:
                return None
            if self.explanation_ack == self.explanation['id']:
                self.explanation = None
                self.explanation_ack = None
                return True
            if time.monotonic() > self.explanation['deadline']:
                return False
            return None
        self.explanation = {'id': str(uuid.uuid4()), 'subject': subject, 'text': text,
                            'deadline': time.monotonic() + 4}
        return None

    def _log(self, message):
        config_path = getattr(self, 'config_path', None)
        if not config_path:
            return
        try:
            path = config_path.with_name('service.log')
            if path.exists() and path.stat().st_size > 65536:
                path.write_text('', encoding='utf-8')
            with path.open('a', encoding='utf-8') as handle:
                handle.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {message}\n")
        except OSError:
            pass

    def dns_start(self):
        upstream = ('1.1.1.3', 53) if 'age_inappropriate' in self.policy.get('blocked_categories', []) else tuple(self.config['upstream'])
        resolver = Resolver(self.policy['blocked_domains'], upstream,
                            safesearch=self.policy['safesearch'],
                            block_doh=self.config.get('block_doh', False),
                            on_query=lambda queried_domain, blocked: self.event('blocked_domain' if blocked else 'domain_query', queried_domain))
        self.resolver = resolver
        self.dns = DNSProxy(resolver).start()
        try:
            self.dns_v6 = DNSProxy(resolver, host='::1').start()
        except OSError as error:
            self._log(f'IPv6 DNS loopback unavailable ({error}); continuing with IPv4')
            self.dns_v6 = None
        flush_dns_cache()

    def dns_configuration(self, action):
        if not self.config.get('manage_dns', False):
            return
        script = Path(__file__).resolve().parent / 'scripts' / 'Manage-LabDns.ps1'
        args = ['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', str(script), '-Action', action,
                '-Snapshot', self.config['dns_snapshot'], '-InterfaceIndices', ','.join(map(str, self.config['dns_interfaces']))]
        if action == 'Apply' and getattr(self, 'dns_v6', None) is None:
            args.append('-SkipIPv6')
        subprocess.run(args, check=True, timeout=30, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), capture_output=True)

    def _is_locked_now(self):
        return (
            self.observation['locked']
            or getattr(self, '_session_locked', False)
            or getattr(self, '_power_suspended', False)
            or getattr(self, '_shutting_down', False)
            or session_locked_for_pid(getattr(self, 'tray_pid', None))
        )

    def set_session_locked(self, locked: bool):
        guard = getattr(self, 'guard', None)
        if guard is None:
            return
        with guard:
            self._session_locked = bool(locked)
            if locked:
                self.observation = {**self.observation, 'locked': True}
            elif getattr(self, 'engine', None) is not None:
                now_mono = self.engine.monotonic()
                delta = max(0.0, now_mono - self.engine.previous_mono)
                if delta > 0:
                    self.engine.trusted += delta
                    self.engine.previous_mono = now_mono
                    self.engine.store.put('trusted_time', self.engine.trusted)

    def set_power_suspended(self, suspended: bool):
        guard = getattr(self, 'guard', None)
        if guard is None:
            return
        with guard:
            self._power_suspended = bool(suspended)
            if suspended:
                self.observation = {**self.observation, 'locked': True}
            elif getattr(self, 'engine', None) is not None:
                now_mono = self.engine.monotonic()
                delta = max(0.0, now_mono - self.engine.previous_mono)
                self.engine.trusted += delta
                self.engine.previous_mono = now_mono
                if self.engine.last_visible is not None:
                    self.engine.last_visible = now_mono
                self.engine.store.put('trusted_time', self.engine.trusted)

    def pause_for_shutdown(self):
        guard = getattr(self, 'guard', None)
        if guard is None:
            return
        with guard:
            self._shutting_down = True
            self.observation = {**self.observation, 'locked': True}

    def heartbeat(self):
        with self.guard:
            normal, exception = self.engine.usage()
            day = self.engine.current_day().date().isoformat()
            cutoff = int(self.engine.trusted) - 30 * 86400
            observed = [item for item in (self.store.get('observed_apps') or {}).values() if int(item.get('last_seen', 0)) >= cutoff]
            observed.sort(key=lambda item: item.get('last_seen', 0), reverse=True)
            return {'device_id': self.sync.credentials['device_id'],
                    'status': 'locked' if self._is_locked_now() or self.engine.reason() else ('idle' if self.observation['idle_seconds'] > 300 else 'active'),
                    'quota_used_sec': int(normal), 'exception_used_sec': int(exception),
                    'entertainment_used_sec': int(self.entertainment.used(day)),
                    'group_used_sec': {key: int(seconds) for key, seconds in self.entertainment.group_used(day).items()},
                    'time_reduction_supported': True,
                    'observed_apps': [{'name': item['name'], 'sha256': item['sha256'], 'last_seen': int(item.get('last_seen', int(self.engine.trusted)))} for item in observed[:200]],
                    'policy_version': self.policy['version'],
                    'usage_date': day}

    def browser_configuration(self, action):
        if not self.config.get('manage_browser_doh', False):
            return
        script = Path(__file__).resolve().parent / 'scripts' / 'Manage-LabBrowserPolicy.ps1'
        subprocess.run(['powershell.exe', '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', str(script), '-Action', action,
                        '-Snapshot', self.config['browser_policy_snapshot'], '-ChildLab'], check=True, timeout=30,
                       creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), capture_output=True)

    def restore_network_configuration(self):
        self.sync_browser_rules(())
        errors = []
        for operation in (self.dns_configuration, self.browser_configuration):
            try:
                operation('Restore')
            except Exception as error:
                errors.append(error)
        if errors:
            raise RuntimeError('Could not restore all child-lab network settings; snapshots retained') from errors[0]

    def sync_browser_rules(self, domains):
        if not self.config.get('manage_browser_doh', False):
            return
        rules = browser_domains(domains)
        if rules == getattr(self, 'browser_rule_domains', None):
            return
        applied = apply_browser_rules(self.config['child_username'], rules, self._log)
        if applied is None:
            return
        if applied:
            self.browser_rules_revision = str(uuid.uuid4())
        self.browser_rule_domains = rules

    def network(self):
        # Alternate heartbeat and policy checks on fixed monotonic deadlines.
        start = time.monotonic()
        slot = 0
        policy_wake = getattr(self, 'policy_wake', None)
        while not self.stop.is_set():
            urgent = self.network_wake.is_set()
            if urgent:
                self.network_wake.clear()
            policy_urgent = bool(policy_wake and policy_wake.is_set())
            if policy_urgent:
                policy_wake.clear()
            scheduled = time.monotonic() >= start + slot * 30
            try:
                refreshed = False
                if scheduled:
                    if slot % 2 == 0:
                        self.sync.heartbeat(self.heartbeat())
                        if getattr(self, 'initial_sync', None):
                            self.initial_sync.set()
                    else:
                        self.sync.refresh_policy(self.policy['version'])
                        refreshed = True
                if policy_urgent and not refreshed:
                    self.sync.refresh_policy(self.policy['version'])
                if urgent and self.store.get('deletion_generation') is None:
                    self.sync.flush_pending(requests_only=True)
                view = self.sync.call('GET', '/api/device/child-view')
                with self.guard:
                    if self.store.get('deletion_generation') is None:
                        with self.store.transaction() as db:
                            self.store.write(db, 'child_view', view)
                            self.store.write(db, 'child_view_synced', self.engine.trusted)
                            approvals = self.store.get('applied_approvals', {})
                            if approvals:
                                confirmed = {row['ts'] for row in view.get('request_history', []) if row['status'] == 'acknowledged'}
                                self.store.write(db, 'applied_approvals', {ts: row for ts, row in approvals.items() if ts not in confirmed})
            except Exception as error:
                # Offline keeps signed policy/allocations. No secrets in logs.
                if getattr(self, 'initial_sync', None):
                    self.initial_sync.set()
                self._log(f'network sync deferred ({type(error).__name__}): {error}')
            try:
                # Retention also runs offline; transparency snapshots must not
                # keep old activity indefinitely while the server is unreachable.
                if scheduled:
                    self.store.prune(now=self.engine.trusted)
            except Exception:
                pass
            elapsed = time.monotonic() - start
            if scheduled:
                slot = max(slot + 1, int(elapsed // 30) + 1)
            self.network_wake.wait(max(0, slot * 30 - elapsed))

    def apps_worker(self):
        try:
            while not self.stop.wait(.5):
                with self.guard:
                    foreground_pid = getattr(self, 'foreground_pid', 0)
                    locked = self._is_locked_now()
                    active = not locked and self.observation['idle_seconds'] <= 300 and not self.engine.reason()
                    tray_pid = self.tray_pid
                # First-time hashes can be expensive; never stall tray leases or
                # the monotonic quota loop while reading executable files.
                with self.monitor_guard:
                    self.monitor.tick(foreground_pid, active=active, tray_pid=tray_pid, enforce=not locked)
        except Exception as error:
            self._log(f'apps_worker failed ({type(error).__name__}): {error}')
            with self.guard:
                self.snapshot = {'stop': True, 'reason': 'app_monitor_unavailable', 'warnings': []}
            self.stop.set()

    def apply_incoming(self):
        while True:
            try:
                kind, payload = self.sync.incoming.get_nowait()
            except queue.Empty:
                return
            if kind == 'time':
                self.engine.sync_time(payload)
            elif kind == 'entertainment_usage':
                usage_day, peer_seconds, groups = payload[:3]
                self.entertainment.sync_peer_usage(usage_day, peer_seconds, groups)
                if len(payload) > 3:
                    self.store.put('entertainment_peer_delta:' + usage_day, int(payload[3]))
            elif kind == 'sync_policy':
                if getattr(self.sync, 'policy_wake', None) is None:
                    wake = getattr(self, 'policy_wake', None)
                    if wake is not None:
                        wake.set()
                    self.network_wake.set()
            elif kind == 'sync_child_view':
                if getattr(self.sync, 'network_wake', None) is None:
                    self.network_wake.set()
            elif kind == 'policy':
                previous_policy = self.policy
                limit = self.store.get('allocation_limit')
                if limit and payload['version'] > limit.get('policy_version', 0) and all(payload['allocation'][key] == limit[key] for key in ('weekday_sec', 'weekend_sec')):
                    self.store.put('allocation_limit', None)
                self.policy = self.engine.policy = payload
                self.monitor.rules = AppRules(self.policy['app_mode'], self.policy['apps'])
                self.app_groups = AppGroups(payload)
                if getattr(self, 'resolver', None):
                    upstream = ('1.1.1.3', 53) if 'age_inappropriate' in self.policy.get('blocked_categories', []) else tuple(self.config['upstream'])
                    self.resolver.update(
                        blocked_domains=self.policy['blocked_domains'],
                        upstream=upstream,
                        safesearch=self.policy['safesearch'],
                        block_doh=self.config.get('block_doh', False),
                    )
                    flush_dns_cache()
                    self.sync_browser_rules(self.resolver.blocked)
                    notice = web_policy_notice(previous_policy, payload)
                    if notice:
                        self.command_notices.append(notice)
                    self._log(f"Policy v{payload['version']} applied to DNS resolver ({len(self.policy.get('blocked_domains', []))} blocked domains, block_doh={self.config.get('block_doh', False)})")
                elif self.dns:
                    self.dns.stop()
                    if self.dns_v6:
                        self.dns_v6.stop()
                    self.dns_start()
            elif kind == 'command':
                applied = self.engine.command(payload)
                if applied and payload['type'] != 'delete_data':
                    self.network_wake.set()
                if applied and payload['type'] == 'unlock':
                    self.event('override_granted', 'parent_override')
                    self.command_notices.append('Ba mẹ đã mở khóa tạm thời máy cho em đến hết hôm nay. Em có thể đăng nhập lại vào Windows.')
                elif applied and payload['type'] == 'normal':
                    self.command_notices.append('Ba mẹ đã đưa máy về chế độ bình thường theo lịch và hạn mức hôm nay.')
                elif applied and payload['type'] == 'add_time' and not payload.get('request_ts') and not payload.get('carryover'):
                    mins = max(1, int(round(payload.get('seconds', 900) / 60)))
                    reason = str(payload.get('reason') or '').strip()
                    label = 'giải trí ' if payload.get('target') == 'entertainment' else 'sử dụng '
                    self.command_notices.append(f'Ba mẹ đã cộng thêm {mins} phút {label}cho em.' + (f' Lý do: {reason}' if reason else ''))
                elif applied and payload['type'] == 'reduce_time':
                    applied_sec = (self.store.get('command_results') or {}).get(payload['id'], {}).get('applied_seconds', payload.get('seconds', 0))
                    reason = str(payload.get('reason') or '').strip()
                    label = {'entertainment': 'giải trí', 'games': 'chơi trò chơi'}.get(payload.get('target'), 'sử dụng')
                    if applied_sec <= 0:
                        self.command_notices.append(f'Máy chưa trừ giờ {label} theo yêu cầu của ba mẹ.' + (f' Lý do: {reason}' if reason else ''))
                    else:
                        mins, seconds = divmod(applied_sec, 60)
                        duration = ' '.join(part for part in (f'{mins} phút' if mins else '', f'{seconds} giây' if seconds else '') if part)
                        cap_note = ' (chạm mức còn lại hôm nay)' if applied_sec < payload.get('seconds', applied_sec) else ''
                        self.command_notices.append(f'Ba mẹ đã giảm {duration} {label} hôm nay{cap_note}.' + (f' Lý do: {reason}' if reason else ''))
                if payload['type'] == 'delete_data':
                    # Preserve only cleanup credentials until the server confirms ACK.
                    self.stop.set()
                    self.acknowledge_deletion(payload['id'])

    def acknowledge_deletion(self, command_id):
        final_usage = self.store.get('final_usage') or {}
        payload = {}
        if final_usage.get('usage_date') and type(final_usage.get('quota_used_sec')) is int:
            payload = {'usage_date': final_usage['usage_date'], 'quota_used_sec': final_usage['quota_used_sec']}
        try:
            self.sync.call('POST', '/api/device/commands/' + command_id + '/ack', payload)
        except HTTPFailure as error:
            # A committed deletion ACK revokes tokens. If its response was lost,
            # that permanent revocation is safe evidence to finish local cleanup.
            if error.status not in (401, 403, 404, 410):
                raise
        with self.store.transaction() as db:
            self.store.write(db, 'pending_acks', [])
            self.store.write(db, 'final_usage', None)
            self.store.write(db, 'credentials_dpapi', None)

    def run(self):
        if self.cleanup_pending:
            try:
                if not self.cleanup_complete:
                    row = self.store.db.execute('SELECT id FROM applied_commands ORDER BY sequence DESC LIMIT 1').fetchone()
                    if row:
                        self.acknowledge_deletion(row[0])
            finally:
                self.store.close()
            return
        config = self.config
        self.ipc = TrayIPC(config['ipc_token'], self.status, self.lease,
                           self.request_time, submit_task=self.submit_task, port=config.get('ipc_port', 17843), lease_status=lambda: self.status(consume=True),
                           verify_peer=lambda payload, address: verify_tray_peer(payload, address,
                               port=config.get('ipc_port', 17843), python_exe=config['tray_python'],
                               tray_script=config['tray_script'], tray_config=config['tray_config'],
                               username=config['child_username'], base_python=config.get('tray_base_python')))
        workers = []
        try:
            self.ipc.start()
            # Recover prior settings if a previous service process was killed.
            self.restore_network_configuration()
            # No DNS or enforcement until authenticated visible tray has checked in.
            deadline = time.monotonic() + 45
            while self.engine.last_visible is None and time.monotonic() < deadline and not self.stop.wait(.1):
                pass
            if self.engine.last_visible is None:
                self._log('No verified visible tray lease received within 45s; stopping service')
                return
            # Start fetching current rights as soon as the tray is visible,
            # including commands queued while the child was signed out.
            for target in (self.network, self.sync.websocket):
                thread = threading.Thread(target=target, daemon=True)
                thread.start()
                workers.append(thread)
            self.dns_start()
            self.dns_configuration('Apply')
            self.browser_configuration('Apply')
            self.sync_browser_rules(self.resolver.blocked)
            monitor = threading.Thread(target=self.apps_worker, daemon=True)
            monitor.start()
            workers.append(monitor)
            if self.engine.reason():
                # Give the first online policy/time/command response a short
                # opportunity to replace stale denial, then enforce the cache.
                self.initial_sync.wait(1)
            previous_reason = None
            while not self.stop.wait(.5):
                with self.guard:
                    self.apply_incoming()
                    if self.stop.is_set():
                        break
                    pending_warnings = self.snapshot['warnings']
                    obs = {'locked': self._is_locked_now(), 'idle_seconds': self.observation['idle_seconds']}
                    self.snapshot = self.engine.tick(**obs)
                    if self.snapshot['stop']:
                        break
                    for warning in self.snapshot['warnings']:
                        self.event('quota_warning', str(warning))
                    self.snapshot['warnings'] = pending_warnings + self.snapshot['warnings']
                    if self.snapshot['reason'] and self.snapshot['reason'] != previous_reason:
                        self.event('locked', self.snapshot['reason'])
                    previous_reason = self.snapshot['reason']
        except Exception as error:
            self._log(f'Runtime error ({type(error).__name__}): {error}')
            raise
        finally:
            self.stop.set()
            self.network_wake.set()
            self.sync.stop_event.set()
            try:
                # Flush foreground accounting only after the worker has stopped.
                if self.monitor_guard.acquire(timeout=12):
                    try:
                        if self.store.get('deletion_generation') is None:
                            self.monitor.close()
                    finally:
                        self.monitor_guard.release()
            finally:
                try:
                    self.restore_network_configuration()
                finally:
                    if self.dns:
                        self.dns.stop()
                    if self.dns_v6:
                        self.dns_v6.stop()
                    if self.ipc:
                        self.ipc.stop()
                    for worker in workers:
                        worker.join(12)
                    if all(not worker.is_alive() for worker in workers):
                        self.store.close()
