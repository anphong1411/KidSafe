import http.client
import json
import threading
from types import SimpleNamespace

import pytest

from agent.child_window import presentation, minutes
from agent.entertainment import EntertainmentCounter
from agent.ipc import TrayIPC
from agent.runtime import Runtime
from agent.storage import QueueFull
from test_agent import store, policy, engine


def runtime(store, policy):
    result = Runtime.__new__(Runtime)
    result.network_wake = threading.Event()
    result.initial_sync = threading.Event()
    result.store, result.policy, result.guard = store, policy, threading.RLock()
    result.engine, clock = engine(store, policy)
    result.entertainment = EntertainmentCounter(store)
    result.sync = SimpleNamespace(credentials={'device_id':'d1','child_id':'c1'})
    return result, clock


def test_native_request_queues_exact_duration_and_metadata_atomically(store, policy):
    app, clock = runtime(store, policy)
    assert app.request_time(23, 'Con cần làm bài tập.') == {'queued': True, 'offline': True}
    batch = store.batch()[1]
    assert len(batch) == 1 and batch[0]['type'] == 'unlock_request' and batch[0]['duration_sec'] == 1380
    assert store.batch(include_notes=True)[1]['request_notes'] == {'0': 'Con cần làm bài tập.'}
    assert len(batch[0]) == 7 and batch[0]['child_id'] == 'c1'
    request = store.get('time_request')
    assert request['minutes'] == 23 and request['ts'] == batch[0]['ts']
    assert app.request_time(10) == {'queued': False, 'pending': True}
    assert len(store.batch()[1]) == 1
    store.put('child_view', {'day':request['day'],'last_request':{'ts':request['ts'],'status':'acknowledged'}})
    assert app.child_view()['request']['status'] == 'acknowledged'
    assert app.request_time(10)['queued']
    for invalid in [True,0,1441,'15']:
        with pytest.raises(ValueError): app.request_time(invalid)
    with pytest.raises(ValueError): app.request_time(10, 'x' * 201)


def test_native_local_quota_and_entertainment_are_real_counters(store, policy):
    app, clock = runtime(store, {**policy,'entertainment_quota_sec':100})
    day = app.engine.current_day().date().isoformat()
    with store.transaction() as db:
        db.execute('INSERT INTO usage VALUES (?,60,0)',(day,))
    store.put('entertainment_usage',{day:30})
    app.entertainment.sync_peer_usage(day,20)
    view = app.child_view()
    assert view['remaining_sec'] == 120 and view['entertainment_remaining_sec'] == 50
    assert view['offline'] is True
    store.put('child_view_synced',app.engine.trusted)
    assert app.child_view()['offline'] is False
    store.put('child_view',{'day':'2000-01-01','name':'An','top_apps':[{'subject':'old.exe','value':90}]})
    assert app.child_view()['top_apps'] == []


def test_weekday_holiday_credit_extra_time_and_warning_thresholds(store, policy):
    from test_agent import command, step
    app, clock = runtime(store, {**policy, 'weekday_quota_sec':7200, 'weekend_quota_sec':9000,
                                 'allocation':{'weekday_sec':7200, 'weekend_sec':9000},
                                 'holiday_dates':['2026-11-04'], 'holiday_credit_sec':{'2026-11-04':1800}})
    assert app.engine.budget('2026-11-05') == 7200
    assert app.engine.budget('2026-11-07') == 9000
    assert app.engine.budget() == 9000
    grant = command(app.engine, 'add_time', seconds=23 * 60)
    assert app.engine.command(grant) and not app.engine.command(grant)
    assert presentation(app.child_view())['remaining'] == 'Còn 173 / 173 phút'
    for threshold in (600, 300, 60):
        with store.transaction() as db:
            db.execute('INSERT OR REPLACE INTO usage VALUES (?,?,0)', ('2026-11-04',10380-threshold-1))
        assert step(app.engine, clock)['warnings'] == [threshold]
        assert not step(app.engine, clock)['warnings']


def test_decision_notification_is_durable_and_history_available_offline(store, policy):
    app, _ = runtime(store, policy)
    app.request_time(10)
    request = store.get('time_request')
    decision = {'ts':request['ts'], 'status':'declined','reason':'Đã đến giờ nghỉ.', 'requested_minutes':10}
    store.put('child_view', {'day':request['day'],'request_history':[decision]})
    assert app.child_view()['decision_notice'] == decision
    app.lease({'pid':1,'foreground_pid':0,'idle_seconds':0,'locked':False,'decision_notice_ack':request['ts']})
    assert app.child_view()['decision_notice'] is None
    restored, _ = runtime(store, policy)
    view = restored.child_view()
    assert view['decision_notice'] is None and view['offline']
    assert decision['reason'] in presentation(view)['history']


def test_native_ipc_minutes_stay_behind_peer_authentication():
    received=[]
    ipc=TrayIPC('x'*40,lambda:{},lambda value:None,lambda m, note:received.append((m, note)) or {'queued':True},port=0,verify_peer=lambda payload,address:payload.get('pid')==123)
    ipc.start()
    try:
        for payload,status in [({'pid':999,'minutes':5},403),({'pid':123,'minutes':True},400),({'pid':123,'minutes':1441},400),({'pid':123,'minutes':23,'message':'Bài tập'},200)]:
            connection=http.client.HTTPConnection('127.0.0.1',ipc.server.server_address[1],timeout=3)
            connection.request('POST','/request-time',json.dumps(payload),{'Authorization':'Bearer '+'x'*40})
            response=connection.getresponse();response.read();assert response.status==status;connection.close()
        assert received==[(23,'Bài tập')]
    finally: ipc.stop()


def test_parent_lock_notice_can_be_cancelled_and_does_not_repeat_after_sign_in():
    from agent.tray import LockWarning
    displayed = []
    warning = LockWarning(displayed.append)
    assert not warning.should_lock('parent_lock', 7200, False, 0)
    assert not warning.should_lock(None, 7200, False, 1)
    assert displayed == ['parent_lock', None]
    assert not warning.should_lock('parent_lock', 7200, False, 2)
    assert warning.should_lock('parent_lock', 7200, False, 4)
    assert not warning.should_lock('parent_lock', 7200, True, 5)
    assert warning.should_lock('parent_lock', 7200, False, 6)
    assert displayed == ['parent_lock', None, 'parent_lock', None]
    assert warning.should_lock('outside_schedule', 7200, False, 7)


def test_child_window_friendly_view_model_and_no_false_zero():
    assert presentation({})['remaining'] == 'Đang chờ KidSafe…'
    assert minutes(1)==1 and minutes(0)==0
    assert presentation({'remaining_sec':7199,'budget_sec':7200})['remaining'] == 'Còn 119 phút 59 giây / 120 phút'
    view=presentation({'remaining_sec':61,'entertainment_remaining_sec':120,'name':'An',
                       'audit':[{'icon':'unlock','message':'Ba mẹ đã mở khóa máy.','ts':'2026-11-07T01:00:00+00:00'}]})
    assert view['remaining']=='Còn 2 phút' and '🔓' in view['audit'] and '08:00 07/11' in view['audit']


def test_native_request_does_not_mark_pending_when_queue_is_full(store, policy):
    app, _ = runtime(store, policy)
    store.max_events = 0
    with pytest.raises(QueueFull): app.request_time(5)
    assert store.get('time_request') is None


def test_native_cached_transparency_obeys_retention(store, policy):
    app, _ = runtime(store, policy)
    store.put('child_view', {'name':'An','day':'2000-01-01','top_apps':[{'subject':'old.exe','value':30}],
                             'audit':[{'ts':'2000-01-01T00:00:00+00:00','message':'Old'}]})
    store.prune(now=app.engine.trusted)
    view = store.get('child_view')
    assert view == {'name':'An','audit':[]}


def test_native_cache_retention_runs_when_server_is_offline(store, policy):
    app, _ = runtime(store, policy)
    store.put('child_view', {'name':'An','day':'2000-01-01','top_apps':[{'subject':'old.exe','value':30}], 'audit':[]})
    class OneLoop(threading.Event):
        def wait(self, timeout=None):
            self.set()
            return True
    app.stop = OneLoop()
    app.network_wake = app.stop
    app.heartbeat = lambda: {}
    def offline(_): raise OSError('offline')
    app.sync.heartbeat = offline
    app.network()
    assert store.get('child_view') == {'name':'An','audit':[]}


def test_heartbeat_cadence_excludes_network_work(store, policy, monkeypatch):
    app, _ = runtime(store, policy)
    elapsed = 0
    beats, checks = [], []

    class StopAfterThreeBeats(threading.Event):
        def wait(self, timeout):
            nonlocal elapsed
            elapsed += timeout
            if len(beats) == 3:
                self.set()

    def send(snapshot):
        nonlocal elapsed
        beats.append(elapsed)
        elapsed += 4

    monkeypatch.setattr('agent.runtime.time.monotonic', lambda: elapsed)
    app.stop = StopAfterThreeBeats()
    app.network_wake = app.stop
    app.heartbeat = lambda: {}
    app.sync.heartbeat = send
    app.sync.refresh_policy = lambda version: checks.append(elapsed)
    app.sync.call = lambda *args: {}
    app.network()
    assert beats == [0, 60, 120]
    assert checks == [30, 90]


def test_task_notice_is_durable_and_submit_updates_local_view(store, policy):
    app, _ = runtime(store, policy)
    day = app.engine.current_day().date().isoformat()
    task = {'id': 'task-1', 'title': 'Đọc sách 20 phút', 'note': 'Trang 10-15', 'reward_minutes': 15, 'status': 'pending', 'child_note': ''}
    store.put('child_view', {'day': day, 'tasks': [task]})
    view = app.child_view()
    assert view['task_notice']['id'] == 'task-1'
    assert presentation(view)['pending_task_count'] == 1
    assert 'Đọc sách 20 phút' in presentation(view)['tasks']

    app.lease({'pid': 1, 'foreground_pid': 0, 'idle_seconds': 0, 'locked': False, 'task_notice_ack': 'task-1'})
    assert app.child_view()['task_notice'] is None

    restored, _ = runtime(store, policy)
    assert restored.child_view()['task_notice'] is None

    calls = []
    def fake_call(method, path, body=None, headers=None):
        calls.append((method, path, body))
        return {'task': {**task, 'status': 'submitted', 'child_note': body['note']}, 'duplicate': False, 'already_completed': False}
    restored.sync = SimpleNamespace(credentials={'device_id': 'd1', 'child_id': 'c1'}, call=fake_call)
    res = restored.submit_task('task-1', 'Con đọc xong rồi')
    assert res['task']['status'] == 'submitted'
    assert calls == [('POST', '/api/device/tasks/task-1/submit', {'note': 'Con đọc xong rồi'})]
    assert restored.network_wake.is_set()
    updated_view = restored.child_view()
    assert updated_view['tasks'][0]['status'] == 'submitted'
    assert presentation(updated_view)['submitted_task_count'] == 1


def test_native_ipc_submit_task_requires_peer_auth():
    submitted = []
    ipc = TrayIPC(
        'x' * 40, lambda: {}, lambda value: None, lambda m, note: {},
        port=0, verify_peer=lambda payload, address: payload.get('pid') == 123,
        submit_task=lambda task_id, note: submitted.append((task_id, note)) or {'task': {'id': task_id, 'status': 'submitted'}},
    )
    ipc.start()
    try:
        for payload, status in [
            ({'pid': 999, 'task_id': 't1'}, 403),
            ({'pid': 123, 'task_id': '../bad'}, 400),
            ({'pid': 123, 'task_id': ''}, 400),
            ({'pid': 123, 'task_id': 't1', 'note': 'Xong rồi'}, 200),
        ]:
            conn = http.client.HTTPConnection('127.0.0.1', ipc.server.server_address[1], timeout=3)
            conn.request('POST', '/submit-task', json.dumps(payload), {'Authorization': 'Bearer ' + 'x' * 40})
            resp = conn.getresponse()
            resp.read()
            assert resp.status == status
            conn.close()
        assert submitted == [('t1', 'Xong rồi')]
    finally:
        ipc.stop()


def test_tray_menu_callbacks_accept_two_args_for_pystray():
    import ast
    from pathlib import Path
    import pystray
    from PIL import Image

    def two_arg_cb(icon, item):
        pass

    menu = pystray.Menu(
        pystray.MenuItem('Hôm nay của em', two_arg_cb, default=True),
        pystray.MenuItem('Nhiệm vụ của em', two_arg_cb),
        pystray.MenuItem('Xin thêm giờ', two_arg_cb),
        pystray.MenuItem('Thoát', two_arg_cb),
    )
    assert len(menu.items) == 4

    tree = ast.parse(Path('agent/tray.py').read_text(encoding='utf-8'))
    funcs = {node.name: len(node.args.args) for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)}
    for name in ('open_child', 'open_tasks', 'quit_icon'):
        assert funcs[name] == 2
