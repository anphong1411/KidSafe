"""Run visibly in the child's interactive Windows session, never in Session 0."""
from __future__ import annotations

import argparse
import json
import os
import threading
import time
import sys
from pathlib import Path

# -I excludes user site/PYTHONPATH; this file must live in an admin-owned install.
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from urllib.request import Request, urlopen

from agent.browser_rules import refresh_user_policy


def _log(message):
    try:
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home() / "AppData/Local") / "KidSafe"
        base.mkdir(parents=True, exist_ok=True)
        path = base / "tray.log"
        if path.exists() and path.stat().st_size > 65536:
            path.write_text("", encoding="utf-8")
        with path.open("a", encoding="utf-8") as handle:
            handle.write(f"{time.strftime('%Y-%m-%d %H:%M:%S')} {message}\n")
    except OSError:
        pass


class LockWarning:
    """Keep leasing and checking for a newer command while the warning is visible."""
    def __init__(self, display):
        self.display = display
        self.kind = None
        self.deadline = 0
        self.visible = False

    def should_lock(self, reason, budget, locked, now):
        kind = 'unallocated' if reason == 'quota_exhausted' and budget == 0 else reason
        if kind != self.kind:
            if self.visible:
                self.display(None)
            self.kind, self.deadline, self.visible = kind, now, False
            if not locked and kind in ('parent_lock', 'unallocated'):
                self.display(kind)
                self.deadline, self.visible = now + 2, True
        if self.visible and (locked or now >= self.deadline):
            self.display(None)
            self.visible = False
        return bool(reason) and not locked and now >= self.deadline


def run(config_path):
    from PIL import Image, ImageDraw
    import pystray
    from pystray._util import win32 as tray_win32
    from agent.windows import idle_seconds, lock_workstation, session_locked
    from agent.child_window import ChildWindow
    config = json.loads(open(config_path, encoding="utf-8-sig").read())
    if config.get("lab_enforcement") is not True:
        raise RuntimeError("This tray must only run in an explicitly configured child lab")
    if os.name != "nt":
        raise RuntimeError("Windows tray required")
    import hashlib
    import subprocess
    import win32api
    import win32event
    import win32gui
    identity = hashlib.sha256(str(Path(config_path).resolve()).casefold().encode()).hexdigest()[:16]
    singleton = win32event.CreateMutex(None, False, 'Local\\KidSafeTray-' + identity)
    if win32api.GetLastError() == 183:
        existing = win32gui.FindWindow('KidSafeChildWindow', None)
        if existing:
            win32gui.PostMessage(existing, 0x8002, 0, 0)
        return
    stop = threading.Event()
    image = Image.new("RGBA", (64, 64), "#F5EFE6")
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((12, 8, 52, 56), radius=12, fill="#46634A")
    draw.text((24, 22), "K", fill="white")
    last_service_start = 0.0
    def ensure_service_started():
        nonlocal last_service_start
        service_name = config.get("service_name")
        if not service_name:
            return
        now = time.monotonic()
        if now - last_service_start < 5:
            return
        last_service_start = now
        try:
            subprocess.run(["sc.exe", "start", str(service_name)], timeout=5,
                           creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                           capture_output=True)
        except OSError as error:
            _log(f"service start attempt failed: {error}")
    def request(path, body=None):
        data = json.dumps({"pid": os.getpid(), **(body or {})}).encode()
        req = Request(f"http://127.0.0.1:{config.get('ipc_port',17843)}" + path, data=data, headers={"Authorization": "Bearer " + config["ipc_token"], "Content-Type": "application/json"})
        with urlopen(req, timeout=2) as response:
            return json.load(response)
    child_window = ChildWindow(
        lambda minutes, message, kind='more_time': request('/request-time', {'minutes': minutes, 'message': message, 'kind': kind}),
        submit_task=lambda task_id, note='': request('/submit-task', {'task_id': task_id, 'note': note}),
    )
    def open_child(icon, item):
        try:
            child_window.show()
        except RuntimeError:
            icon.notify('Chưa mở được cửa sổ KidSafe của em. Hãy nhờ ba mẹ kiểm tra lại nhé.', 'KidSafe · Thông báo')
    def open_tasks(icon, item):
        try:
            child_window.show(tab='tasks')
        except RuntimeError:
            icon.notify('Chưa mở được cửa sổ KidSafe của em. Hãy nhờ ba mẹ kiểm tra lại nhé.', 'KidSafe · Thông báo')
    def quit_icon(icon, item):
        stop.set()
        icon.stop()
    class VisibleIcon(pystray.Icon):
        def _message(self, code, flags, **kwargs):
            # pystray's Windows adapter ignores Shell_NotifyIcon's BOOL result.
            # Require OS acknowledgment instead of trusting the visible property.
            import ctypes
            # pystray prepares the icon with NIM_MODIFY before its first NIM_ADD.
            # Windows can only update a registered icon. _show supplies the handle.
            if code == tray_win32.NIM_MODIFY and flags == tray_win32.NIF_ICON and not self.visible:
                return
            data = tray_win32.NOTIFYICONDATAW(cbSize=ctypes.sizeof(tray_win32.NOTIFYICONDATAW), hWnd=self._hwnd, uID=0, uFlags=flags, **kwargs)
            if not tray_win32.Shell_NotifyIcon(code, data):
                if flags == tray_win32.NIF_INFO:
                    return
                raise OSError('Windows could not display or update the KidSafe tray icon')
    icon = VisibleIcon("KidSafe", image, "KidSafe đang hoạt động", pystray.Menu(
        pystray.MenuItem("Hôm nay của em", open_child, default=True),
        pystray.MenuItem("Nhiệm vụ của em", open_tasks),
        pystray.MenuItem("Xin thêm giờ", open_child),
        pystray.MenuItem("Thoát (agent cũng dừng)", quit_icon),
    ))
    def setup(tray):
        warning = LockWarning(child_window.lock_warning)
        previous_reason = None
        explanation = None
        explanation_ack = None
        decision_ack = None
        task_notice_ack = None
        browser_rules_revision = None
        browser_refresh_retry = 0
        previous_notice_windows = set()
        failures = 0
        tip_failures = 0
        opened = False
        try:
            deadline = time.monotonic() + 45
            while not tray.visible:
                try:
                    tray.visible = True
                except OSError:
                    if time.monotonic() >= deadline or stop.wait(.25):
                        _log("tray icon failed to register within 45s")
                        return
            _log("tray icon visible")
            if not opened:
                open_child(tray, None)
                opened = True
            while not stop.is_set() and tray.visible:
                import ctypes
                import win32gui
                import win32process
                # Explorer/icon loss must stop leasing even if Python's flag is stale.
                try:
                    tray._message(tray_win32.NIM_MODIFY, tray_win32.NIF_TIP, szTip=tray.title)
                    tip_failures = 0
                except OSError as error:
                    tip_failures += 1
                    try:
                        tray._show()
                        tip_failures = 0
                    except OSError:
                        if tip_failures >= 2:
                            _log(f"tray icon lost: {error}")
                            raise
                        stop.wait(.5)
                        continue
                foreground_window = win32gui.GetForegroundWindow()
                foreground_pid = win32process.GetWindowThreadProcessId(foreground_window)[1] if foreground_window else 0
                locked = session_locked()
                try:
                    response = request("/lease", {"icon_visible": bool(tray.visible), "idle_seconds": idle_seconds(), "locked": locked, "foreground_pid": foreground_pid, "explanation_ack": explanation_ack, "decision_notice_ack": decision_ack, "task_notice_ack": task_notice_ack})
                    failures = 0
                except OSError as error:
                    child_window.update({})
                    failures += 1
                    if browser_rules_revision and failures in (3, 8):
                        try:
                            refresh_user_policy()
                        except OSError as policy_error:
                            _log(f"browser policy refresh deferred: {policy_error}")
                    if failures == 1 or failures % 10 == 0:
                        _log(f"lease error ({failures}): {error}")
                    ensure_service_started()
                    if failures >= 60:
                        _log("giving up after 60 lease failures")
                        break
                    stop.wait(1)
                    continue
                revision = response.get("browser_rules_revision")
                if revision and revision != browser_rules_revision and time.monotonic() >= browser_refresh_retry:
                    try:
                        refresh_user_policy()
                    except OSError as error:
                        _log(f"browser policy refresh failed: {error}")
                        browser_refresh_retry = time.monotonic() + 5
                    else:
                        browser_rules_revision = revision
                reason = response.get("reason")
                child_view = response.get('child_view', {})
                child_window.update(child_view)
                decision = child_view.get('decision_notice')
                if decision and decision['ts'] != decision_ack:
                    mins = decision.get('granted_minutes', decision['requested_minutes'])
                    is_ent = decision.get('subject') == 'entertainment_time' or decision.get('target') == 'entertainment'
                    kind_label = 'giải trí ' if is_ent else ''
                    if decision['status'] != 'declined':
                        message = f"Ba mẹ đã đồng ý cộng thêm {mins} phút {kind_label}cho em."
                    else:
                        message = f"Ba mẹ chưa đồng ý yêu cầu xin thêm {mins} phút {kind_label}của em."
                    reason_text = (decision.get('reason') or '').strip()
                    if reason_text:
                        message = f"{message}\nLời nhắn: {reason_text}"
                    tray.notify(message, 'KidSafe · Kết quả xin thêm giờ')
                    decision_ack = decision['ts']
                elif not decision:
                    decision_ack = None
                task_notice = child_view.get('task_notice')
                if task_notice and task_notice.get('id') != task_notice_ack:
                    task_title = task_notice.get('title', 'Nhiệm vụ mới')
                    reward_mins = task_notice.get('reward_minutes', 0)
                    task_note = (task_notice.get('note') or '').strip()
                    task_msg = f"{task_title} (thưởng +{reward_mins} phút)."
                    if task_note:
                        task_msg = f"{task_msg}\nGhi chú: {task_note}"
                    tray.notify(task_msg, 'KidSafe · Nhiệm vụ mới từ ba mẹ')
                    task_notice_ack = task_notice['id']
                elif not task_notice:
                    task_notice_ack = None
                if not opened:
                    open_child(tray, None)
                    opened = True
                if reason != previous_reason and reason:
                    if reason == 'parent_lock':
                        tray.notify("Cảnh báo: khóa máy khẩn cấp. Ba mẹ sắp khóa máy, em hãy lưu bài ngay nhé!", "KidSafe · Cảnh báo: khóa máy khẩn cấp")
                    elif reason == 'quota_exhausted' and child_view.get('budget_sec') == 0:
                        tray.notify("Máy này chưa được chia giờ hôm nay. Em nhờ ba mẹ kiểm tra phần giờ của máy nhé.", "KidSafe · Chưa có giờ sử dụng")
                    elif reason == 'outside_schedule':
                        tray.notify("Đã đến giờ nghỉ theo lịch. Em hãy lưu bài và nghỉ ngơi nhé.", "KidSafe · Hết giờ theo lịch")
                    else:
                        tray.notify("Em đã dùng hết thời gian trên máy này hôm nay. Hãy lưu bài hoặc xin thêm giờ nhé.", "KidSafe · Hết giờ hôm nay")
                for threshold in response.get("warnings", []):
                    mins_left = max(1, threshold // 60)
                    if mins_left <= 1:
                        tray.notify("Chỉ còn 1 phút nữa là hết giờ hôm nay. Em hãy lưu bài ngay hoặc xin thêm giờ nhé!", "KidSafe · Còn 1 phút cuối")
                    else:
                        tray.notify(f"Em còn {mins_left} phút sử dụng hôm nay. Nhớ lưu bài sớm hoặc xin thêm giờ nếu cần nhé.", f"KidSafe · Còn {mins_left} phút")
                for text in response.get("notices", []):
                    tray.notify(text, "KidSafe · Thông báo từ ba mẹ")
                notice = response.get("explanation")
                if notice:
                    title = "KidSafe · Đã chặn " + notice["subject"]
                    windows = []
                    win32gui.EnumWindows(lambda hwnd, _: windows.append(hwnd) if win32gui.IsWindowVisible(hwnd) and win32process.GetWindowThreadProcessId(hwnd)[1] == os.getpid() and win32gui.GetWindowText(hwnd) == title else None, None)
                    if explanation != notice["id"]:
                        explanation = notice["id"]
                        explanation_ack = None
                        previous_notice_windows = set(windows)
                        threading.Thread(target=lambda text=notice["text"], caption=title: ctypes.windll.user32.MessageBoxW(None, text, caption, 0x40 | 0x1000), daemon=True).start()
                    elif set(windows) - previous_notice_windows:
                        explanation_ack = explanation
                if response.get("stop"):
                    break
                if warning.should_lock(reason, child_view.get('budget_sec'), locked, time.monotonic()):
                    lock_workstation()
                previous_reason = reason
                stop.wait(1)
        except (OSError, ValueError):
            # No successful visible lease => service will shut itself down.
            pass
        finally:
            stop.set()
            child_window.close()
            tray.stop()
    icon.run(setup)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", required=True)
    try:
        run(parser.parse_args().config)
    except Exception as error:
        _log(f"tray startup failed ({type(error).__name__}): {error}")
        raise
