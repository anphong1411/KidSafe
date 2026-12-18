"""Create the local parent demo account idempotently without exposing its password.

With --sample-data, also add one clearly labelled sample child (device, a week of
usage, tasks, a pending time request). Nothing is measured from a real machine.
"""
from datetime import datetime, time, timedelta, timezone
from pathlib import Path
import argparse
from uuid import uuid4
from zoneinfo import ZoneInfo

from sqlalchemy import select

from scripts.run_server import load_config
from server.app import create_app
from server.models import Account
from server.security import password_hash

SAMPLE_CHILD = 'Bé An (dữ liệu mẫu)'
SAMPLE_DEVICE = 'Máy mẫu (không phải máy thật)'
# Minutes per day, oldest first: (normal, entertainment, study app, game app).
SAMPLE_WEEK = ((95, 30, 60, 25), (70, 20, 45, 20), (110, 45, 55, 40), (60, 15, 40, 15),
               (85, 25, 50, 25), (140, 60, 70, 55), (45, 10, 30, 10))


def sample_events(day, index, common):
    """Seven-field events on public, safe names only (R-F2-09, R-F3-01)."""
    _, _, study, game = SAMPLE_WEEK[index]
    start = datetime.combine(day, time(0, 5), timezone.utc)
    rows = [('app_stop', 'winword.exe', study * 60), ('app_stop', 'minecraft.exe', game * 60)]
    rows += [('domain_query', 'wikipedia.org', 0)] * (4 + index % 3)
    rows += [('domain_query', 'khanacademy.org', 0)] * (2 + index % 2)
    rows += [('blocked_domain', 'example.org', 0)] * (1 + index % 2)
    if index % 3 == 0:
        rows.append(('blocked_app', 'game-demo.exe', 0))
    return [{'ts': (start + timedelta(seconds=n)).isoformat(), 'type': kind, 'subject': subject,
             'duration_sec': seconds, **common} for n, (kind, subject, seconds) in enumerate(rows)]


def seed_sample(app, username, password):
    """Go through the real API so samples obey the same validation, crypto and audit."""
    from fastapi.testclient import TestClient

    def send(client, method, path, **kwargs):
        response = client.request(method, path, **kwargs)
        if response.status_code >= 400:
            raise SystemExit(f'Sample data failed at {path}: HTTP {response.status_code}. '
                             'If the demo password was changed on the web, sample data cannot be added.')
        return response.json()

    with TestClient(app, base_url='https://localhost') as client:
        login = send(client, 'POST', '/api/auth/login', json={'username': username, 'password': password})
        if login.get('totp_required'):
            raise SystemExit('Turn off two-step login on the demo account before adding sample data.')
        client.headers['X-CSRF-Token'] = login['csrf_token']
        if any(child['name'] == SAMPLE_CHILD for child in send(client, 'GET', '/api/children')):
            return False
        child = send(client, 'POST', '/api/children', json={'name': SAMPLE_CHILD})['id']
        route = f'/api/children/{child}'
        for title, minutes in (('Đọc sách 20 phút', 10), ('Dọn bàn học', 5)):
            send(client, 'POST', route + '/tasks', json={'title': title, 'reward_minutes': minutes})
        code = send(client, 'POST', route + '/enroll-codes', json={'consent': True})['code']
        device = send(client, 'POST', '/api/device/enroll',
                      json={'code': code, 'fingerprint': f'sample-{uuid4().hex}', 'name': SAMPLE_DEVICE})
        bearer = {'Authorization': 'Bearer ' + device['access_token']}
        policy = device['policy']['payload']
        common = {'device_id': device['device_id'], 'child_id': child, 'policy_id': policy['policy_id']}
        today = datetime.now(ZoneInfo(policy['timezone'])).date()
        for index, (normal, entertainment, _, _) in enumerate(SAMPLE_WEEK):
            # Completed days only: "today" stays empty instead of showing future usage.
            day = today - timedelta(days=len(SAMPLE_WEEK) - index)
            send(client, 'POST', '/api/device/heartbeat', headers=bearer, json={
                'device_id': device['device_id'], 'status': 'active', 'policy_version': policy['version'],
                'usage_date': day.isoformat(), 'quota_used_sec': normal * 60,
                'entertainment_used_sec': entertainment * 60})
            send(client, 'POST', '/api/device/events', headers={**bearer, 'Idempotency-Key': uuid4().hex},
                 json={'events': sample_events(day, index, common)})
        send(client, 'POST', '/api/device/events', headers={**bearer, 'Idempotency-Key': uuid4().hex}, json={
            'events': [{'ts': datetime.now(timezone.utc).isoformat(), 'type': 'unlock_request',
                        'subject': 'more_time', 'duration_sec': 600, **common}],
            'request_notes': {'0': 'Con xin thêm 10 phút để làm xong bài (mẫu)'}})
        send(client, 'POST', '/api/auth/logout')
    return True


def seed(path: Path, sample_data: bool = False):
    config = load_config(path)
    app = create_app()
    with app.state.database.session() as db:
        existing = db.scalar(select(Account).where(Account.username == config['demo_username']))
        if not existing:
            db.add(Account(id=str(uuid4()), username=config['demo_username'],
                           password=password_hash(config['demo_password']), role='parent'))
    if sample_data:
        added = seed_sample(app, config['demo_username'], config['demo_password'])
        print('Sample child added.' if added else 'Sample child already exists; nothing changed.')
    app.state.database.engine.dispose()
    print(f'Local parent demo account ready. Credentials remain in {path}.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=Path('.runtime/lab.json'))
    parser.add_argument('--sample-data', action='store_true',
                        help='also add one labelled sample child to the demo account')
    args = parser.parse_args()
    seed(args.config, args.sample_data)


if __name__ == '__main__':
    main()
