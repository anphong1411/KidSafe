"""Child-facing native Windows window; no browser or account credentials.

Only the tray passes sanitized IPC snapshots here. This module never leases the
service, reads its credentials, changes DNS, or performs enforcement.
"""
from __future__ import annotations

import threading
import time
from datetime import datetime


REASONS = {'outside_schedule': 'Bây giờ là giờ nghỉ. Em có thể xin thêm giờ nhé.',
           'quota_exhausted': 'Em đã dùng hết thời gian trên máy này hôm nay.',
           'parent_lock': 'Ba mẹ vừa cho máy nghỉ.',
           'clock_uncertain': 'KidSafe đang chờ kết nối để kiểm tra lại giờ.'}


def minutes(seconds):
    return max(0, int(max(0, seconds) + 59) // 60)


def presentation(data):
    """Pure view model, shared by native rendering and safe unit tests."""
    from agent.enforcer import timezone_for
    zone = timezone_for(data.get('timezone', 'Asia/Ho_Chi_Minh'))
    request = data.get('request') or {}
    statuses = {'queued': 'Lời xin thêm giờ đã lưu. Đang chờ gửi tới ba mẹ.',
                'pending': 'Đã gửi yêu cầu. Em chờ ba mẹ trả lời nhé.',
                'declined': 'Lần này ba mẹ chưa đồng ý cho thêm giờ.',
                'sent': 'Ba mẹ đã đồng ý. Máy đang nhận thêm thời gian.',
                'acknowledged': 'Em đã nhận được thời gian ba mẹ cho thêm!'}
    def rows(key, unit):
        return '\r\n\r\n'.join(f"{item['subject']}  ·  {unit(item['value'])}" for item in data.get(key, [])[:10])
    icons = {'lock': '🔒', 'unlock': '🔓', 'clock': '🕒', 'settings': '⚙'}
    def audit_line(item):
        try:
            at = datetime.fromisoformat(item['ts']).astimezone(zone).strftime('%H:%M %d/%m')
        except (KeyError, ValueError):
            at = ''
        return f"{icons.get(item.get('icon'), '🕒')} {item['message']}" + (f'\r\n     {at}' if at else '')
    history = []
    for entry in data.get('request_history', []):
        at = datetime.fromisoformat(entry['ts']).astimezone(zone).strftime('%H:%M %d/%m')
        detail = statuses.get(entry['status'], '') + ' ' + entry.get('reason', '')
        kind_label = 'giờ giải trí' if entry.get('subject') == 'entertainment_time' else 'giờ dùng máy'
        message = f"\r\nEm nhắn: {entry['message']}" if entry.get('message') else ''
        history.append(f"{at} · Xin {entry['requested_minutes']} phút ({kind_label}){message}\r\n{detail.strip()}")
    audit = '\r\n\r\n'.join(audit_line(item) for item in data.get('audit', [])[:10])
    remaining = 'Đang chờ KidSafe…'
    connection = REASONS.get(data.get('reason'), 'Đang chờ kết nối với ba mẹ.' if data.get('offline', True) else 'Chúc em một ngày vui vẻ!')
    if 'remaining_sec' in data:
        left = minutes(data['remaining_sec'])
        remaining = f'Còn {left} phút'
        if 'budget_sec' in data:
            whole, seconds = divmod(max(0, int(data['remaining_sec'])), 60)
            balance = f'{whole} phút {seconds} giây' if seconds else str(whole)
            remaining = f"Còn {balance} / {minutes(data['budget_sec'])} phút"
        if not data.get('reason') and 0 < left <= 10:
            connection = 'Sắp hết giờ dùng máy. Em nhớ lưu bài nhé!'
    if data.get('budget_sec') == 0:
        connection = 'Máy này chưa có phút nào cho hôm nay. Ba mẹ có thể chia giờ hoặc cộng thêm cho em.'
    if data.get('override_active'):
        connection = 'Ba mẹ đang mở máy cho em đến hết hôm nay.'
    entertainment = ''
    if 'entertainment_quota_sec' in data:
        ent_rem = max(0, int(data['entertainment_remaining_sec']))
        ent_whole, ent_sec = divmod(ent_rem, 60)
        ent_left = f'{ent_whole} phút {ent_sec} giây' if ent_sec and ent_whole < 10 else f'{minutes(ent_rem)} phút'
        entertainment = (f"Thời gian giải trí (trong giờ dùng máy): Còn {ent_left} / "
                         f"{minutes(data['entertainment_quota_sec'])} phút")
    return {'title': 'KidSafe · Hôm nay của ' + (data.get('name') or 'em'),
            'remaining': remaining, 'entertainment': entertainment, 'connection': connection,
            'request': (statuses.get(request.get('status'), 'Nếu cần dùng thêm máy, em hãy gửi lời xin tới ba mẹ nhé.')
                        + (' Ba mẹ nhắn: ' + request['reason'] if request.get('reason') else '')),
            'apps': rows('top_apps', lambda value: f'{minutes(value)} phút') or 'Chưa có ứng dụng nào được ghi nhận hôm nay. 🐾',
            'domains': rows('top_domains', lambda value: f'{value} lượt') or 'Các trang em đã dùng sẽ hiện ở đây. 🌱',
            'history': '\r\n\r\n'.join(history) or 'Em chưa có lời xin nào.',
            'audit': audit or 'Chưa có thay đổi mới từ ba mẹ. 🌿'}


class ChildWindow:
    def __init__(self, request_time, *, preview=False):
        self.request_time = request_time
        self.preview = preview
        self.data = {}
        self.lock = threading.Lock()
        self.ready = threading.Event()
        self.hwnd = None
        self.warning_hwnd = None
        self.thread = None
        self.activity = True
        self.history_tab = False
        self.sending = False

    def update(self, data):
        with self.lock:
            self.data = dict(data)
        if self.hwnd:
            import win32gui
            win32gui.PostMessage(self.hwnd, 0x8001, 0, 0)

    def show(self):
        if self.thread is None:
            self.thread = threading.Thread(target=self._run, daemon=True)
            self.thread.start()
        if self.ready.wait(3) and self.hwnd:
            import win32gui
            win32gui.PostMessage(self.hwnd, 0x8002, 0, 0)
        elif self.ready.is_set():
            raise RuntimeError('Could not create the KidSafe child window')

    def close(self):
        if self.hwnd:
            import win32gui
            win32gui.PostMessage(self.hwnd, 0x8003, 0, 0)

    def lock_warning(self, kind):
        if self.hwnd:
            self.G.PostMessage(self.hwnd, 0x8005, {'parent_lock': 1, 'unallocated': 2}.get(kind, 0), 0)

    def _run(self):
        import ctypes
        import win32api
        import win32con as C
        import win32gui as G
        from PIL import Image, ImageDraw, ImageWin

        self.G, self.C = G, C
        self.controls, self.backgrounds = {}, {}
        self.fonts = []
        for size, weight in ((18, 400), (30, 700), (34, 700), (18, 600)):
            font = G.LOGFONT()
            font.lfFaceName, font.lfHeight, font.lfWeight = 'Segoe UI', -size, weight
            self.fonts.append(G.CreateFontIndirect(font))
        colors = {'page': (244, 248, 246), 'card': (226, 241, 232), 'white': (255, 255, 255), 'warn_head': (36, 107, 89)}
        brushes = {key: G.CreateSolidBrush(win32api.RGB(*value)) for key, value in colors.items()}
        self.brushes, self.colors = brushes, colors
        instance = win32api.GetModuleHandle(None)
        cls = G.WNDCLASS()
        cls.hInstance, cls.lpszClassName = instance, 'KidSafeChildPreview' if self.preview else 'KidSafeChildWindow'
        cls.lpfnWndProc = self._message
        cls.hCursor = G.LoadCursor(0, C.IDC_ARROW)
        G.RegisterClass(cls)
        warn_cls = G.WNDCLASS()
        warn_cls.hInstance, warn_cls.lpszClassName = instance, 'KidSafeWarningPreview' if self.preview else 'KidSafeWarning'
        warn_cls.lpfnWndProc = self._warning_message
        warn_cls.hbrBackground = brushes['white']
        try:
            G.RegisterClass(warn_cls)
        except Exception:
            pass
        self._warn_class = warn_cls.lpszClassName
        self._warn_children = {}
        work = win32api.GetMonitorInfo(win32api.MonitorFromPoint((0, 0)))['Work']
        width, height = min(940, work[2] - work[0] - 32), min(840, work[3] - work[1] - 32)
        try:
            self.hwnd = G.CreateWindowEx(0, cls.lpszClassName, 'KidSafe · Xem trước' if self.preview else 'KidSafe · Hôm nay của em',
                                         C.WS_OVERLAPPEDWINDOW | C.WS_CLIPCHILDREN, work[0] + 16, work[1] + 16, width, height, 0, 0, instance, None)
            def control(key, kind, text='', style=0, font=0, background='page'):
                if kind == 'STATIC': style |= C.SS_NOPREFIX | (C.SS_CENTER if key in (1, 2) else 0) | (C.SS_ENDELLIPSIS if key == 1 else 0)
                handle = G.CreateWindowEx(0, kind, text, C.WS_CHILD | C.WS_VISIBLE | style, 0, 0, 10, 10, self.hwnd, key, instance, None)
                G.SendMessage(handle, C.WM_SETFONT, self.fonts[font], True)
                self.controls[key], self.backgrounds[handle] = handle, background
            for key in (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11):
                control(key, 'STATIC', font=1 if key == 1 else 2 if key == 4 else 3 if key in (3, 8, 9) else 0,
                        background='card' if key in (3, 4, 5) else 'white' if key in (8, 9) else 'page')
            control(107, 'COMBOBOX', style=C.CBS_DROPDOWNLIST | C.WS_TABSTOP | C.WS_VSCROLL, background='white')
            G.SendMessage(self.controls[107], C.CB_ADDSTRING, 0, 'Giờ dùng máy')
            G.SendMessage(self.controls[107], C.CB_ADDSTRING, 0, 'Giờ chơi giải trí')
            G.SendMessage(self.controls[107], C.CB_SETCURSEL, 0, 0)
            control(101, 'BUTTON', '✋ Xin thêm giờ', C.WS_TABSTOP, 3)
            control(102, 'EDIT', '10', C.ES_NUMBER | C.WS_BORDER | C.WS_TABSTOP)
            G.SendMessage(self.controls[102], C.EM_SETLIMITTEXT, 4, 0)
            control(106, 'EDIT', style=C.ES_AUTOHSCROLL | C.WS_BORDER | C.WS_TABSTOP)
            G.SendMessage(self.controls[106], C.EM_SETLIMITTEXT, 200, 0)
            tab_style = C.WS_TABSTOP | C.BS_RADIOBUTTON | C.BS_PUSHLIKE
            control(103, 'BUTTON', 'Hoạt động hôm nay', tab_style)
            control(104, 'BUTTON', 'Thay đổi từ ba mẹ', tab_style)
            control(105, 'BUTTON', 'Lịch sử xin giờ', tab_style)
            for key in (201, 202, 203):
                control(key, 'EDIT', style=C.ES_MULTILINE | C.ES_READONLY | C.ES_AUTOVSCROLL | C.WS_VSCROLL | C.WS_TABSTOP, background='white')
            self._layout()
            self._refresh()
            self.ready.set()
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            user32.GetMessageW.argtypes = [ctypes.POINTER(wintypes.MSG), wintypes.HWND, wintypes.UINT, wintypes.UINT]
            user32.IsDialogMessageW.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.MSG)]
            user32.TranslateMessage.argtypes = [ctypes.POINTER(wintypes.MSG)]
            user32.DispatchMessageW.argtypes = [ctypes.POINTER(wintypes.MSG)]
            user32.DispatchMessageW.restype = ctypes.c_ssize_t
            message = wintypes.MSG()
            while user32.GetMessageW(ctypes.byref(message), None, 0, 0) > 0:
                if message.message == C.WM_KEYDOWN and message.wParam == C.VK_ESCAPE:
                    G.PostMessage(self.hwnd, C.WM_CLOSE, 0, 0)
                elif not user32.IsDialogMessageW(self.hwnd, ctypes.byref(message)):
                    user32.TranslateMessage(ctypes.byref(message))
                    user32.DispatchMessageW(ctypes.byref(message))
        finally:
            self.ready.set()
            self.hwnd = None
            for brush in brushes.values(): G.DeleteObject(brush)
            for font in self.fonts: G.DeleteObject(font)

    def _layout(self):
        G, C = self.G, self.C
        _, _, w, h = G.GetClientRect(self.hwnd)
        move = lambda key, x, y, width, height: G.MoveWindow(self.controls[key], x, y, max(1, width), max(1, height), True)
        for key, y, height in ((1, 12, 44), (2, 61, 40), (6, 377, 34)):
            move(key, 24, y, w - 48, height)
        move(3, 44, 114, w - 160, 24)
        move(4, 44, 140, w - 160, 44)
        move(5, 44, 212, w - 160, 28)
        move(11, 24, 300, 174, 26)
        move(107, 24, 330, 174, 140)
        move(7, 210, 300, 82, 26)
        move(102, 210, 330, 82, 32)
        move(10, 304, 300, w - 518, 26)
        move(106, 304, 330, w - 518, 32)
        move(101, w - 202, 325, 178, 42)
        tab_width = (w - 72) // 3
        for index, key in enumerate((103, 104, 105)):
            move(key, 24 + index * (tab_width + 12), 419, tab_width, 38)
        column = (w - 96) // 2
        move(8, 40, 485, column, 28)
        move(9, 56 + column, 485, column, 28)
        move(201, 40, 522, column, h - 558)
        move(202, 56 + column, 522, column, h - 558)
        move(203, 40, 522, w - 80, h - 558)
        self._tabs()

    def _tabs(self):
        G, C = self.G, self.C
        for key in (9, 201, 202): G.ShowWindow(self.controls[key], C.SW_SHOW if self.activity else C.SW_HIDE)
        G.ShowWindow(self.controls[203], C.SW_HIDE if self.activity else C.SW_SHOW)
        G.SetWindowText(self.controls[8], 'Ứng dụng · Thời gian dùng' if self.activity else ('Lịch sử xin thêm giờ' if self.history_tab else 'Những thay đổi liên quan đến em'))
        for key, active in ((103, self.activity), (104, not self.activity and not self.history_tab), (105, self.history_tab)):
            G.SendMessage(self.controls[key], C.BM_SETCHECK, int(active), 0)
        G.InvalidateRect(self.hwnd, None, False)

    def _refresh(self):
        if not self.controls: return
        with self.lock: data = dict(self.data)
        view = presentation(data)
        values = {1: view['title'], 2: view['connection'], 3: 'Thời gian trên máy này hôm nay', 4: view['remaining'], 5: view['entertainment'],
                  6: getattr(self, 'input_error', '') or view['request'], 7: 'Số phút', 10: 'Lời nhắn cho ba mẹ (tùy chọn)', 11: 'Loại giờ xin',
                  9: 'Trang web · Số lượt truy vấn', 201: view['apps'], 202: view['domains'], 203: view['history'] if self.history_tab else view['audit']}
        for key, value in values.items():
            if self.G.GetWindowText(self.controls[key]) != value: self.G.SetWindowText(self.controls[key], value)
        self.G.EnableWindow(self.controls[101], not self.sending and not self.preview)
        self.G.InvalidateRect(self.hwnd, None, False)

    def _send(self):
        if self.sending or self.preview: return
        minutes_text = self.G.GetWindowText(self.controls[102]).strip()
        if not minutes_text.isdecimal() or not 1 <= int(minutes_text) <= 1440:
            self.input_error = 'Em nhập số phút từ 1 đến 1440 nhé.'
            self._refresh()
            self.G.SetFocus(self.controls[102])
            return
        minutes_requested = int(minutes_text)
        message = self.G.GetWindowText(self.controls[106]).strip()
        kind = 'entertainment_time' if self.G.SendMessage(self.controls[107], self.C.CB_GETCURSEL, 0, 0) == 1 else 'more_time'
        self.input_error = ''
        self.sending = True
        self._refresh()
        def work():
            try:
                import inspect
                if len(inspect.signature(self.request_time).parameters) >= 3:
                    result = self.request_time(minutes_requested, message, kind)
                else:
                    result = self.request_time(minutes_requested, message)
                text = 'KidSafe đã lưu lời xin và sẽ gửi ngay khi có kết nối.' if result.get('queued') else 'Em đã gửi lời xin trước đó. Hãy đợi ba mẹ trả lời nhé.'
            except (OSError, ValueError):
                text = 'Chưa gửi được lời xin. Em thử lại sau một lát nhé.'
            self.sending = False
            with self.lock: self.message = text
            if self.hwnd: self.G.PostMessage(self.hwnd, 0x8004, 0, 0)
        threading.Thread(target=work, daemon=True).start()

    def _message(self, hwnd, message, wparam, lparam):
        G, C = self.G, self.C
        if message == C.WM_CLOSE:
            if self.preview: G.DestroyWindow(hwnd)
            else: G.ShowWindow(hwnd, C.SW_HIDE)
            return 0
        if message == C.WM_DESTROY:
            if self.warning_hwnd:
                G.DestroyWindow(self.warning_hwnd)
                self.warning_hwnd = None
            G.PostQuitMessage(0)
            return 0
        if message == C.WM_GETMINMAXINFO:
            import ctypes
            from ctypes import wintypes
            points = ctypes.cast(lparam, ctypes.POINTER(wintypes.POINT * 5)).contents
            points[3].x, points[3].y = 740, 700
            return 0
        if message == C.WM_SIZE and self.controls:
            if wparam != C.SIZE_MINIMIZED and 203 in self.controls: self._layout()
            return 0
        if message == C.WM_COMMAND:
            key = wparam & 0xffff
            if key == 101: self._send()
            elif key == 102 and wparam >> 16 == C.EN_CHANGE:
                self.input_error = ''
            elif key in (103, 104, 105):
                self.activity = key == 103
                self.history_tab = key == 105
                self._tabs()
                self._refresh()
            return 0
        if message == 0x8001: self._refresh(); return 0
        if message == 0x8002:
            G.ShowWindow(hwnd, C.SW_SHOWNORMAL)
            G.ShowWindow(hwnd, C.SW_RESTORE)
            try: G.SetForegroundWindow(hwnd)
            except Exception: pass
            return 0
        if message == 0x8003: G.DestroyWindow(hwnd); return 0
        if message == 0x8005:
            if self.warning_hwnd:
                G.DestroyWindow(self.warning_hwnd)
                self.warning_hwnd = None
                self._warn_children.clear()
            if wparam:
                import win32api
                try:
                    cursor = win32api.GetCursorPos()
                except Exception:
                    cursor = (0, 0)
                area = win32api.GetMonitorInfo(win32api.MonitorFromPoint(cursor))['Work']
                width, height = min(580, max(360, area[2] - area[0] - 32)), 208
                caption = 'KidSafe · Cảnh báo: khóa máy khẩn cấp (sắp khóa máy)' if wparam == 1 else 'KidSafe · Chưa có giờ sử dụng'
                header_text = '   KidSafe · Thông báo khóa máy khẩn cấp' if wparam == 1 else '   KidSafe · Chưa có giờ sử dụng'
                alert_text = 'Cảnh báo: khóa máy khẩn cấp' if wparam == 1 else ''
                body = (
                    'Ba mẹ vừa gửi lệnh khóa máy.\r\nEm hãy lưu bài đang làm ngay nhé — máy sẽ khóa sau giây lát.'
                    if wparam == 1
                    else 'Máy này chưa được chia giờ sử dụng hôm nay.\r\nEm hãy nhờ ba mẹ cấp giờ trong bảng điều khiển KidSafe nhé.'
                )
                self.warning_hwnd = G.CreateWindowEx(
                    C.WS_EX_TOPMOST | C.WS_EX_TOOLWINDOW | C.WS_EX_NOACTIVATE,
                    self._warn_class, caption, C.WS_POPUP | C.WS_BORDER,
                    (area[0] + area[2] - width) // 2, (area[1] + area[3] - height) // 2, width, height,
                    0, 0, win32api.GetModuleHandle(None), None,
                )
                header = G.CreateWindowEx(
                    0, 'STATIC', header_text, C.WS_CHILD | C.WS_VISIBLE | C.SS_CENTERIMAGE,
                    0, 0, width - 2, 44, self.warning_hwnd, 0, win32api.GetModuleHandle(None), None,
                )
                G.SendMessage(header, C.WM_SETFONT, self.fonts[3], True)
                self._warn_children[header] = 'warn_head'
                if alert_text:
                    alert = G.CreateWindowEx(
                        0, 'STATIC', alert_text, C.WS_CHILD | C.WS_VISIBLE | C.SS_CENTER,
                        20, 56, width - 42, 30, self.warning_hwnd, 0, win32api.GetModuleHandle(None), None,
                    )
                    G.SendMessage(alert, C.WM_SETFONT, self.fonts[3], True)
                    self._warn_children[alert] = 'warn_red'
                    body_top = 92
                else:
                    body_top = 62
                label = G.CreateWindowEx(
                    0, 'STATIC', body, C.WS_CHILD | C.WS_VISIBLE | C.SS_CENTER,
                    20, body_top, width - 42, height - body_top - 14, self.warning_hwnd, 0, win32api.GetModuleHandle(None), None,
                )
                G.SendMessage(label, C.WM_SETFONT, self.fonts[0], True)
                self._warn_children[label] = 'white'
                G.ShowWindow(self.warning_hwnd, C.SW_SHOWNOACTIVATE)
                G.UpdateWindow(self.warning_hwnd)
            return 0
        if message == 0x8004:
            G.SetWindowText(self.controls[6], self.message)
            G.EnableWindow(self.controls[101], True)
            return 0
        if message in (C.WM_CTLCOLORSTATIC, C.WM_CTLCOLOREDIT):
            import win32api
            background = self.backgrounds.get(lparam, 'page')
            G.SetBkColor(wparam, win32api.RGB(*self.colors[background]))
            if lparam == self.controls.get(1):
                G.SetTextColor(wparam, win32api.RGB(36, 107, 89))
            else:
                G.SetTextColor(wparam, win32api.RGB(35, 65, 49))
            return self.brushes[background]
        if message == C.WM_ERASEBKGND: return 1
        if message == C.WM_PAINT:
            from PIL import Image, ImageDraw, ImageWin
            dc, paint = G.BeginPaint(hwnd)
            try:
                _, _, w, h = G.GetClientRect(hwnd)
                image = Image.new('RGB', (max(1,w), max(1,h)), self.colors['page'])
                draw = ImageDraw.Draw(image)
                if w < 200 or h < 535: return 0
                draw.rounded_rectangle((24, 104, w - 24, 280), 20, fill=self.colors['card'])
                with self.lock: data = dict(self.data)
                if 'budget_sec' in data:
                    draw.rounded_rectangle((44, 190, w - 140, 200), 5, fill='#C9DBD0')
                    fraction = min(1, max(0, data['remaining_sec'] / max(1, data['budget_sec'])))
                    if fraction: draw.rounded_rectangle((44, 190, 44 + (w - 184) * fraction, 200), 5, fill='#4F9973')
                if 'entertainment_quota_sec' in data:
                    draw.rounded_rectangle((44, 246, w - 140, 256), 5, fill='#DED4EE')
                    ent_quota = data['entertainment_quota_sec']
                    ent_fraction = min(1, max(0, data.get('entertainment_remaining_sec', 0) / ent_quota)) if ent_quota > 0 else 0
                    if ent_fraction: draw.rounded_rectangle((44, 246, 44 + (w - 184) * ent_fraction, 256), 5, fill='#8B63C9')
                draw.ellipse((w-112,138,w-48,202),fill='#F2D393')
                draw.ellipse((w-95,158,w-90,164),fill='#46634A');draw.ellipse((w-71,158,w-66,164),fill='#46634A')
                draw.arc((w-94,161,w-66,186),0,180,fill='#46634A',width=3)
                draw.rounded_rectangle((24,471,w-24,h-20),14,fill='white')
                ImageWin.Dib(image).draw(dc,(0,0,w,h))
            finally: G.EndPaint(hwnd,paint)
            return 0
        return G.DefWindowProc(hwnd,message,wparam,lparam)

    def _warning_message(self, hwnd, message, wparam, lparam):
        G, C = self.G, self.C
        if message == C.WM_CTLCOLORSTATIC:
            import win32api
            kind = self._warn_children.get(lparam, 'white')
            bg = 'warn_head' if kind == 'warn_head' else 'white'
            G.SetBkColor(wparam, win32api.RGB(*self.colors[bg]))
            if kind == 'warn_head':
                G.SetTextColor(wparam, win32api.RGB(255, 255, 255))
            elif kind == 'warn_red':
                G.SetTextColor(wparam, win32api.RGB(190, 32, 32))
            else:
                G.SetTextColor(wparam, win32api.RGB(31, 27, 22))
            return self.brushes[bg]
        return G.DefWindowProc(hwnd, message, wparam, lparam)


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--preview', action='store_true', required=True)
    parser.parse_args()
    window = ChildWindow(lambda minutes, message: {}, preview=True)
    window.update({'name': 'An', 'remaining_sec': 4200, 'budget_sec': 7200,
                   'entertainment_remaining_sec': 1500, 'entertainment_quota_sec': 2700,
                   'offline': False, 'top_apps': [{'subject':'notepad.exe','value':1200}],
                   'top_domains':[{'subject':'example.com','value':3}],
                   'audit':[{'icon':'clock','message':'Ba mẹ đã cập nhật lịch sử dụng của em.'}]})
    window.show()
    if window.thread: window.thread.join()
