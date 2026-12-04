from fastapi.testclient import TestClient
from sqlalchemy import select

from server.models import Device
from test_backend import lab, child, enroll, auth, event


def test_paired_device_reads_only_its_child_without_web_account(lab):
    app, parent = lab
    first = child(parent)
    second = parent.post('/api/children', json={'name': 'Other child'}).json()['id']
    device, _ = enroll(parent, first)
    other, _ = enroll(parent, second)
    payload = event(device, type='app_stop', subject='notepad.exe', duration_sec=120)
    assert parent.post('/api/device/events', json={'events': [payload]}, headers={**auth(device), 'Idempotency-Key':'native-view-events'}).status_code == 200
    with TestClient(app, base_url='https://testserver') as anonymous:
        assert anonymous.get('/api/device/child-view').status_code == 401
        result = anonymous.get('/api/device/child-view?child_id='+second, headers=auth(device))
        assert result.status_code == 200
        data = result.json()
        assert data['name'] == 'An'
        assert data['top_apps'] == [{'subject':'notepad.exe','value':120}]
        assert all(set(item) == {'ts','icon','message'} for item in data['audit'])
        assert not any(key in data for key in ['password','token','child_id','device_id','policy','old','new'])
        assert anonymous.get('/api/device/child-view', headers=auth(other)).json()['top_apps'] == []
        with app.state.database.session() as db:
            db.get(Device, device['device_id']).revoked = True
        assert anonymous.get('/api/device/child-view', headers=auth(device)).status_code == 401


def test_native_requested_minutes_reach_parent_and_ack_returns_to_app(lab):
    _, parent = lab
    child_id = child(parent)
    device, _ = enroll(parent, child_id)
    requested = event(device, type='unlock_request', subject='more_time', duration_sec=23 * 60)
    headers = {**auth(device), 'Idempotency-Key':'native-more-time-batch'}
    batch = {'events':[requested], 'request_notes':{'0':'Con còn bài tập <toán>.'}}
    assert parent.post('/api/device/events', json=batch, headers=headers).status_code == 200
    assert parent.post('/api/device/events', json=batch, headers=headers).json()['duplicate']
    assert parent.post('/api/device/events', json={**batch,'request_notes':{'0':'Khác'}}, headers=headers).status_code == 409
    assert parent.get(f'/api/children/{child_id}/reports').json()['pending_requests'][0]['message'] == batch['request_notes']['0']
    view = parent.get('/api/device/child-view', headers=auth(device)).json()
    assert view['last_request']['requested_minutes'] == 23 and view['last_request']['status'] == 'pending'
    key = f"request-{device['device_id']}-{requested['ts']}"
    command = parent.post(f'/api/children/{child_id}/commands', json={'device_id':device['device_id'],'type':'add_time'}, headers={'Idempotency-Key':key})
    assert command.status_code == 201 and command.json()['payload']['seconds'] == 23 * 60
    command_id = command.json()['payload']['id']
    assert parent.post(f'/api/device/commands/{command_id}/ack',json={},headers=auth(device)).status_code == 200
    assert parent.get('/api/device/child-view',headers=auth(device)).json()['last_request']['status'] == 'acknowledged'


def test_decline_is_final_scoped_and_visible_after_reconnection(lab):
    from datetime import datetime, timedelta, timezone
    app, parent = lab
    cid = child(parent)
    device, _ = enroll(parent, cid)
    peer, _ = enroll(parent, cid)
    earlier = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    old = event(device, type='unlock_request', subject='more_time', duration_sec=600, ts=earlier)
    latest = event(device, type='unlock_request', subject='more_time', duration_sec=300)
    parent.post('/api/device/events', json={'events':[old, latest]},
                headers={**auth(device), 'Idempotency-Key':'two-native-requests'}).raise_for_status()
    route = f'/api/children/{cid}'
    body = {'device_id':device['device_id'], 'request_ts':earlier, 'reason':'Đã đến giờ nghỉ.'}
    assert parent.post(route+'/requests/decline', json={**body,'device_id':peer['device_id']}).status_code == 404
    other_child = parent.post('/api/children', json={'name':'Other'}).json()['id']
    assert parent.post(f'/api/children/{other_child}/requests/decline', json=body).status_code == 404
    for _ in range(2):
        parent.post(route+'/requests/decline', json=body).raise_for_status()
    grant = {'device_id':device['device_id'],'type':'add_time'}
    key = {'Idempotency-Key':f"request-{device['device_id']}-{earlier}"}
    assert parent.post(route+'/commands', json=grant, headers=key).status_code == 409
    report = parent.get(route+'/reports').json()
    assert report['pending_request_count'] == 1 and report['pending_extra_seconds'] == 0
    history = parent.get('/api/device/child-view',headers=auth(device)).json()['request_history']
    assert [row['status'] for row in history] == ['pending','declined']
    assert history[1]['reason'] == body['reason']
    assert not parent.get('/api/device/child-view',headers=auth(peer)).json()['request_history']
    key = {'Idempotency-Key':f"request-{device['device_id']}-{latest['ts']}"}
    approved = {**grant,'reason':'Để em hoàn thành việc đang làm.'}
    for _ in range(2):
        parent.post(route+'/commands', json=approved, headers=key).raise_for_status()
    assert parent.post(route+'/requests/decline',json={**body,'request_ts':latest['ts']}).status_code == 409
    assert parent.get(route+'/reports').json()['pending_extra_seconds'] == 300
    parent.delete(route).raise_for_status()
    from server.models import TimeDecision
    with app.state.database.session() as db:
        assert not db.scalars(select(TimeDecision)).all()


def test_custom_add_time_custom_decline_reason_and_normal_command(lab):
    _, parent = lab
    child_id = child(parent)
    first, _ = enroll(parent, child_id)
    second, _ = enroll(parent, child_id)
    route = f'/api/children/{child_id}'

    # Custom minutes + custom parent reason from quick control
    grant = parent.post(route + '/commands', json={
        'device_id': first['device_id'],
        'type': 'add_time',
        'minutes': 30,
        'reason': 'Thưởng con hoàn thành bài tập sớm',
    }, headers={'Idempotency-Key': 'custom-add-time-key'}).json()
    assert grant['payload']['seconds'] == 1800
    assert grant['payload']['reason'] == 'Thưởng con hoàn thành bài tập sớm'
    parent.post(f"/api/device/commands/{grant['payload']['id']}/ack", json={}, headers=auth(first)).raise_for_status()
    assert parent.get(route + '/reports').json()['extra_granted_seconds'] == 1800
    audits = parent.get('/api/device/child-view', headers=auth(first)).json()['audit']
    assert 'cộng thêm 30 phút' in audits[0]['message']
    assert 'Thưởng con hoàn thành bài tập sớm' in audits[0]['message']

    # Custom typed explanation on decline
    req = event(first, type='unlock_request', subject='more_time', duration_sec=600)
    parent.post('/api/device/events', json={'events': [req]}, headers={**auth(first), 'Idempotency-Key': 'custom-reason-req'}).raise_for_status()
    custom_decline = 'Hôm nay con đã dùng đủ giờ học, hãy nghỉ mắt nhé.'
    parent.post(route + '/requests/decline', json={
        'device_id': first['device_id'],
        'request_ts': req['ts'],
        'reason': custom_decline,
    }).raise_for_status()
    history = parent.get('/api/device/child-view', headers=auth(first)).json()['request_history']
    assert history[0]['status'] == 'declined' and history[0]['reason'] == custom_decline

    # Unlock -> normal cancels active unlock and updates device control_mode
    unlock = parent.post(route + '/commands', json={'device_id': first['device_id'], 'type': 'unlock'}, headers={'Idempotency-Key': 'unlock-before-normal'}).json()
    parent.post(f"/api/device/commands/{unlock['payload']['id']}/ack", json={}, headers=auth(first)).raise_for_status()
    dev = next(d for d in parent.get(route + '/devices').json() if d['id'] == first['device_id'])
    assert dev['control_mode'] == 'unlock' and dev['control_pending'] is False
    assert parent.post(route + '/commands', json={'device_id': second['device_id'], 'type': 'unlock'}, headers={'Idempotency-Key': 'blocked-second-unlock'}).status_code == 409

    normal = parent.post(route + '/commands', json={'device_id': first['device_id'], 'type': 'normal'}, headers={'Idempotency-Key': 'return-normal-key'}).json()
    dev = next(d for d in parent.get(route + '/devices').json() if d['id'] == first['device_id'])
    assert dev['control_mode'] == 'normal' and dev['control_pending'] is True
    parent.post(f"/api/device/commands/{normal['payload']['id']}/ack", json={}, headers=auth(first)).raise_for_status()
    dev = next(d for d in parent.get(route + '/devices').json() if d['id'] == first['device_id'])
    assert dev['control_mode'] == 'normal' and dev['control_pending'] is False
    second_unlock = parent.post(route + '/commands', json={'device_id': second['device_id'], 'type': 'unlock'}, headers={'Idempotency-Key': 'second-unlock-after-normal'})
    assert second_unlock.status_code == 201
    # Lock followed immediately by unlock on the same device must not 409
    lock_cmd = parent.post(route + '/commands', json={'device_id': second['device_id'], 'type': 'lock'}, headers={'Idempotency-Key': 'lock-before-reunlock'}).json()
    reunlock = parent.post(route + '/commands', json={'device_id': second['device_id'], 'type': 'unlock'}, headers={'Idempotency-Key': 'reunlock-same-device'})
    assert reunlock.status_code == 201
    parent.post(f"/api/device/commands/{lock_cmd['payload']['id']}/ack", json={}, headers=auth(second)).raise_for_status()
    parent.post(f"/api/device/commands/{reunlock.json()['payload']['id']}/ack", json={}, headers=auth(second)).raise_for_status()
    dev2 = next(d for d in parent.get(route + '/devices').json() if d['id'] == second['device_id'])
    assert dev2['control_mode'] == 'unlock' and dev2['control_pending'] is False


def test_purge_revoked_device_requires_revoke_cleans_data_and_restores_share(lab, monkeypatch):
    import server.app as server_app
    from datetime import date, datetime as real_datetime, timedelta
    _, parent = lab
    child_id = child(parent)
    first, _ = enroll(parent, child_id)
    route = f'/api/children/{child_id}'

    # Cannot purge active device before revoking
    assert parent.delete(f"{route}/devices/{first['device_id']}/purge").status_code == 409
    other_child = parent.post('/api/children', json={'name': 'Other'}).json()['id']
    assert parent.delete(f"/api/children/{other_child}/devices/{first['device_id']}/purge").status_code == 404

    parent.delete(f"{route}/devices/{first['device_id']}").raise_for_status()
    # Cannot purge before delete_data ACK
    assert parent.delete(f"{route}/devices/{first['device_id']}/purge").status_code == 409

    del_cmd = next(c for c in parent.get(route + '/commands').json() if c['type'] == 'delete_data')
    parent.post(
        f"/api/device/commands/{del_cmd['id']}/ack",
        json={'usage_date': date.today().isoformat(), 'quota_used_sec': 0},
        headers=auth(first),
    ).raise_for_status()
    # Still retains same-day reserved budget until next local day
    assert parent.delete(f"{route}/devices/{first['device_id']}/purge").status_code == 409

    class NextDayDatetime(real_datetime):
        @classmethod
        def now(cls, tz=None):
            return real_datetime.now(tz) + timedelta(days=1)

    monkeypatch.setattr(server_app, 'datetime', NextDayDatetime)
    purged = parent.delete(f"{route}/devices/{first['device_id']}/purge")
    assert purged.status_code == 200 and purged.json()['purged'] is True
    assert parent.get(route + '/devices').json() == []
    assert parent.get('/api/device/child-view', headers=auth(first)).status_code == 401
    pair_again = parent.post(route + '/enroll-codes', json={'consent': True}).json()
    assert pair_again['available_share'] == {'weekday_sec': 7200, 'weekend_sec': 9000}


def test_task_two_way_flow_from_parent_assign_to_child_submit_and_reward(lab):
    _, parent = lab
    first_child = child(parent)
    second_child = parent.post('/api/children', json={'name': 'Other'}).json()['id']
    first_dev, _ = enroll(parent, first_child)
    second_dev, _ = enroll(parent, first_child)
    other_dev, _ = enroll(parent, second_child)

    created = parent.post(f'/api/children/{first_child}/tasks', json={
        'title': 'Làm xong bài tập làm văn',
        'note': 'Viết đủ 2 đoạn',
        'reward_minutes': 30,
    })
    assert created.status_code == 201
    task_id = created.json()['id']

    # Device child-view receives task without leaking child_id/device_id
    view = parent.get('/api/device/child-view', headers=auth(second_dev)).json()
    assert len(view['tasks']) == 1
    assert view['tasks'][0]['id'] == task_id
    assert view['tasks'][0]['status'] == 'pending'
    assert not any(key in view['tasks'][0] for key in ('child_id', 'device_id'))

    # Cross-child device cannot submit another child's task
    assert parent.post(f'/api/device/tasks/{task_id}/submit', json={'note': 'Hack'}, headers=auth(other_dev)).status_code == 404

    # Child confirms completion from their second device
    sub = parent.post(f'/api/device/tasks/{task_id}/submit', json={'note': 'Con làm xong rồi ạ'}, headers=auth(second_dev))
    assert sub.status_code == 200 and sub.json()['duplicate'] is False
    assert sub.json()['task']['status'] == 'submitted'
    assert sub.json()['task']['child_note'] == 'Con làm xong rồi ạ'

    # Idempotent retry
    dup = parent.post(f'/api/device/tasks/{task_id}/submit', json={'note': 'Con làm xong rồi ạ'}, headers=auth(second_dev))
    assert dup.status_code == 200 and dup.json()['duplicate'] is True

    # Parent reports & tasks list reflect awaiting approval
    report = parent.get(f'/api/children/{first_child}/reports').json()
    assert report['submitted_task_count'] == 1 and report['pending_request_count'] == 0
    tasks = parent.get(f'/api/children/{first_child}/tasks').json()
    assert tasks[0]['status'] == 'submitted' and tasks[0]['submitted_device_id'] == second_dev['device_id']

    # Parent approves without explicit device_id -> targets submitted device and issues +30m reward
    completed = parent.post(f'/api/children/{first_child}/tasks/{task_id}/complete', json={})
    assert completed.status_code == 200 and completed.json()['duplicate'] is False
    assert completed.json()['device_id'] == second_dev['device_id']
    assert completed.json()['task']['status'] == 'completed'

    cmds = parent.get(f'/api/children/{first_child}/commands').json()
    assert cmds[0]['type'] == 'add_time' and cmds[0]['payload']['seconds'] == 1800
    assert 'Làm xong bài tập làm văn' in cmds[0]['payload']['reason']

    # Submitting an already completed task reports already_completed safely
    late = parent.post(f'/api/device/tasks/{task_id}/submit', json={'note': ''}, headers=auth(second_dev))
    assert late.status_code == 200 and late.json()['already_completed'] is True

    # Audit log reflects submit + complete
    audits = parent.get('/api/device/child-view', headers=auth(second_dev)).json()['audit']
    messages = ' '.join(item['message'] for item in audits)
    assert 'Con đã báo hoàn thành nhiệm vụ' in messages
    assert 'Hoàn thành nhiệm vụ' in messages


def test_heartbeat_syncs_observed_apps_to_parent_endpoint(lab):
    _, parent = lab
    first_child = child(parent)
    second_child = parent.post('/api/children', json={'name': 'Other'}).json()['id']
    device, _ = enroll(parent, first_child)
    other_dev, _ = enroll(parent, second_child)

    from datetime import date
    today_iso = date.today().isoformat()
    sha_a = 'a' * 64
    sha_b = 'b' * 64
    res = parent.post('/api/device/heartbeat', json={
        'device_id': device['device_id'],
        'policy_version': 1,
        'status': 'active',
        'quota_used_sec': 0,
        'usage_date': today_iso,
        'observed_apps': [
            {'name': 'game.exe', 'sha256': sha_a, 'last_seen': 4102444800},
            {'name': 'stale.exe', 'sha256': sha_b, 'last_seen': 1000},
        ],
    }, headers=auth(device))
    assert res.status_code == 200

    res2 = parent.post('/api/device/heartbeat', json={
        'device_id': other_dev['device_id'],
        'policy_version': 1,
        'status': 'active',
        'quota_used_sec': 0,
        'usage_date': today_iso,
        'observed_apps': [{'name': 'other.exe', 'sha256': sha_b}],
    }, headers=auth(other_dev))
    assert res2.status_code == 200

    devices = parent.get(f'/api/children/{first_child}/devices').json()
    expected_dev_name = devices[0]['name']
    observed = parent.get(f'/api/children/{first_child}/apps/observed')
    assert observed.status_code == 200
    assert observed.json() == [{'name': 'game.exe', 'sha256': sha_a, 'devices': [expected_dev_name]}]

    # Revoking device clears its observed apps
    parent.delete(f"/api/children/{first_child}/devices/{device['device_id']}").raise_for_status()
    assert parent.get(f'/api/children/{first_child}/apps/observed').json() == []


def test_reduce_time_commands_update_normal_and_entertainment_reports_and_audit(lab):
    _, parent = lab
    child_id = child(parent)
    device, _ = enroll(parent, child_id)
    parent.put(f'/api/children/{child_id}/policy', json={
        'entertainment_quota_sec': 1800,
    }).raise_for_status()
    from datetime import date
    parent.post('/api/device/heartbeat', json={
        'device_id': device['device_id'], 'policy_version': 1, 'status': 'active',
        'quota_used_sec': 0, 'usage_date': date.today().isoformat(), 'time_reduction_supported': True,
    }, headers=auth(device)).raise_for_status()

    red_norm = parent.post(
        f'/api/children/{child_id}/commands',
        json={'device_id': device['device_id'], 'type': 'reduce_time', 'minutes': 10, 'target': 'normal', 'reason': 'Con chơi quá giờ'},
        headers={'Idempotency-Key': 'reduce-normal-01'},
    )
    assert red_norm.status_code == 201
    norm_id = red_norm.json()['payload']['id']

    # Reusing idempotency key with changed target or reason must return 409
    assert parent.post(
        f'/api/children/{child_id}/commands',
        json={'device_id': device['device_id'], 'type': 'reduce_time', 'minutes': 10, 'target': 'entertainment', 'reason': 'Con chơi quá giờ'},
        headers={'Idempotency-Key': 'reduce-normal-01'},
    ).status_code == 409

    red_ent = parent.post(
        f'/api/children/{child_id}/commands',
        json={'device_id': device['device_id'], 'type': 'reduce_time', 'minutes': 5, 'target': 'entertainment'},
        headers={'Idempotency-Key': 'reduce-ent-01'},
    )
    assert red_ent.status_code == 201
    ent_id = red_ent.json()['payload']['id']

    pending_rep = parent.get(f'/api/children/{child_id}/reports?days=1').json()
    assert pending_rep['pending_reduced_seconds'] == 600
    assert pending_rep['pending_entertainment_reduced_seconds'] == 300

    # Agent reports actual applied_seconds (e.g. clamped to 180s for normal, full 300s for entertainment)
    assert parent.post(f'/api/device/commands/{norm_id}/ack', json={'applied_seconds': 180}, headers=auth(device)).status_code == 200
    assert parent.post(f'/api/device/commands/{ent_id}/ack', json={'applied_seconds': 300}, headers=auth(device)).status_code == 200

    acked_rep = parent.get(f'/api/children/{child_id}/reports?days=1').json()
    assert acked_rep['pending_reduced_seconds'] == 0
    assert acked_rep['pending_entertainment_reduced_seconds'] == 0
    assert acked_rep['extra_granted_seconds'] == -180
    assert acked_rep['entertainment_today']['quota_sec'] == 1500
    assert acked_rep['entertainment_today']['remaining_sec'] == 1500

    audits_recent = parent.get(f'/api/children/{child_id}/audit/recent').json()
    assert any('giảm' in a['message'] for a in audits_recent)
    assert any('10 phút' in a['message'] and '3 phút' in a['message'] for a in audits_recent)
    audits_full = parent.get(f'/api/children/{child_id}/audit').json()
    assert any(a['action'] == 'command_reduce_time' for a in audits_full)
    assert any(a['action'] == 'apply_reduce_time' and a['new']['applied_seconds'] == 180 for a in audits_full)


def test_games_reduction_waits_for_compatible_agent_and_preserves_signed_request(lab):
    from datetime import date

    _, parent = lab
    child_id = child(parent)
    device, _ = enroll(parent, child_id)
    device_id = device['device_id']
    endpoint = f'/api/children/{child_id}/commands'
    request = {'device_id': device_id, 'type': 'reduce_time', 'minutes': 4, 'target': 'games'}
    headers = {'Idempotency-Key': 'game-reduction-01'}
    assert parent.post(endpoint, json=request, headers=headers).status_code == 409
    parent.post('/api/device/heartbeat', json={
        'device_id': device_id, 'policy_version': 1, 'status': 'active',
        'quota_used_sec': 0, 'usage_date': date.today().isoformat(), 'time_reduction_supported': True,
    }, headers=auth(device)).raise_for_status()
    created = parent.post(endpoint, json=request, headers=headers)
    created.raise_for_status()
    command_id = created.json()['payload']['id']
    assert parent.get(f'/api/children/{child_id}/reports?days=1').json()['pending_games_reduced_seconds'] == 240
    ack_path = f'/api/device/commands/{command_id}/ack'
    assert parent.post(ack_path, json={}, headers=auth(device)).status_code == 422
    parent.post(ack_path, json={'applied_seconds': 121}, headers=auth(device)).raise_for_status()
    assert parent.post(endpoint, json=request, headers=headers).json() == created.json()
    assert parent.get(endpoint).json()[0]['applied_seconds'] == 121
    report = parent.get(f'/api/children/{child_id}/reports?days=1').json()
    assert report['pending_games_reduced_seconds'] == 0
    assert report['extra_granted_seconds'] == report['entertainment_extra_granted_seconds'] == 0
