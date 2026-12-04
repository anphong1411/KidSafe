"""Native-only visual smoke test using mock data and PrintWindow, never the desktop."""
import ctypes
import json
import time
from pathlib import Path
import win32gui as G
import struct
from ctypes import wintypes
from PIL import Image
from agent.child_window import ChildWindow

import argparse
parser = argparse.ArgumentParser(description='Safely check the native child UI without a service or enforcement')
parser.add_argument('--output', type=Path, default=Path('.tmp/child-ui'))
out = parser.parse_args().output
out.mkdir(parents=True, exist_ok=True)
received = []
submitted_tasks = []
window = ChildWindow(
    lambda minutes, message: received.append((minutes, message)) or {'queued': True},
    preview=True,
    submit_task=lambda task_id, note='': submitted_tasks.append((task_id, note)) or {'task': {'id': task_id, 'title': 'Làm xong 2 bài Toán', 'note': 'Kiểm tra kỹ phép tính', 'reward_minutes': 20, 'status': 'submitted', 'child_note': note}},
)
window.update({'name':'An','remaining_sec':4200,'budget_sec':7200,
               'entertainment_remaining_sec':1500,'entertainment_quota_sec':2700,
               'request_history':[{'ts':'2026-11-07T01:00:00+00:00','requested_minutes':5,
                                   'status':'declined','reason':'Đã đến giờ nghỉ.'}],
               'tasks':[{'id':'task-1','title':'Làm xong 2 bài Toán','note':'Kiểm tra kỹ phép tính','reward_minutes':20,'status':'pending','child_note':''}],
               'offline':False,'top_apps':[{'subject':'notepad.exe','value':1200}],
               'top_domains':[{'subject':'example.com','value':3}],
               'audit':[{'icon':'unlock','message':'Ba mẹ đã mở khóa máy.','ts':'2026-11-07T01:00:00+00:00'}]})
window.show()
time.sleep(.3)

def capture(name):
    rect=G.GetWindowRect(window.hwnd); width,height=rect[2]-rect[0],rect[3]-rect[1]
    dc=G.GetWindowDC(window.hwnd); target=G.CreateCompatibleDC(dc)
    bitmap=G.CreateCompatibleBitmap(dc,width,height);old=G.SelectObject(target,bitmap)
    printer=ctypes.windll.user32.PrintWindow
    printer.argtypes=[wintypes.HWND,wintypes.HDC,wintypes.UINT]
    assert printer(window.hwnd,target,2)
    G.SelectObject(target,old)
    info=ctypes.create_string_buffer(struct.pack('<IiiHHIIiiII',40,width,-height,1,32,0,width*height*4,0,0,0,0))
    pixels=ctypes.create_string_buffer(width*height*4)
    getbits=ctypes.windll.gdi32.GetDIBits
    getbits.argtypes=[wintypes.HDC,wintypes.HANDLE,wintypes.UINT,wintypes.UINT,ctypes.c_void_p,ctypes.c_void_p,wintypes.UINT]
    assert getbits(dc,int(bitmap),0,height,pixels,info,0)==height
    Image.frombuffer('RGB',(width,height),pixels.raw,'raw','BGRX',0,1).save(out/name)
    G.DeleteObject(bitmap);G.DeleteDC(target);G.ReleaseDC(window.hwnd,dc)

try:
    capture('child-native.png')
    window.lock_warning('parent_lock')
    time.sleep(.2)
    assert G.IsWindowVisible(window.warning_hwnd)
    assert 'sắp khóa máy' in G.GetWindowText(window.warning_hwnd)
    window.lock_warning(None)
    time.sleep(.2)
    assert window.warning_hwnd is None
    assert '70 / 120 phút' in G.GetWindowText(window.controls[4])
    assert 'notepad.exe' in G.GetWindowText(window.controls[201])
    window.preview = False
    G.SetWindowText(window.controls[102], '23')
    G.SetWindowText(window.controls[106], 'Nay em có lịch học ngoài giờ.')
    G.SendMessage(window.hwnd,0x111,101,0)
    time.sleep(.2)
    assert received == [(23, 'Nay em có lịch học ngoài giờ.')]
    window.preview = True
    G.SendMessage(window.hwnd,0x111,104,0);time.sleep(.2)
    assert G.IsWindowVisible(window.controls[203]) and not G.IsWindowVisible(window.controls[201])
    assert 'Ba mẹ đã mở khóa' in G.GetWindowText(window.controls[203])
    capture('child-audit.png')
    G.SendMessage(window.hwnd,0x111,105,0)
    assert 'Đã đến giờ nghỉ.' in G.GetWindowText(window.controls[203])
    capture('child-requests.png')
    G.SendMessage(window.hwnd,0x111,108,0);time.sleep(.2)
    assert G.IsWindowVisible(window.controls[204]) and G.IsWindowVisible(window.controls[207])
    assert 'Làm xong 2 bài Toán' in G.GetWindowText(window.controls[205])
    window.preview = False
    G.SendMessage(window.hwnd, 0x8001, 0, 0); time.sleep(.1)
    G.SetWindowText(window.controls[206], 'Con làm xong rồi ạ')
    G.SendMessage(window.hwnd, 0x111, 207, 0); time.sleep(.2)
    assert submitted_tasks == [('task-1', 'Con làm xong rồi ạ')]
    assert 'submitted' in str(window.data['tasks'][0]['status'])
    window.preview = True
    capture('child-tasks.png')
    G.SetWindowPos(window.hwnd,0,0,0,800,700,0x16);time.sleep(.2)
    _,_,width,height=G.GetClientRect(window.hwnd)
    for key,control in window.controls.items():
        if G.IsWindowVisible(control):
            rect=G.GetWindowRect(control)
            left,top=G.ScreenToClient(window.hwnd,(rect[0],rect[1]))
            right,bottom=G.ScreenToClient(window.hwnd,(rect[2],rect[3]))
            assert left>=0 and top>=0 and right<=width+1 and bottom<=height+1,(key,left,top,right,bottom,width,height)
    capture('child-tasks-small.png')
    G.SendMessage(window.hwnd,0x111,103,0)
    time.sleep(.2)
    for key,control in window.controls.items():
        if G.IsWindowVisible(control):
            rect=G.GetWindowRect(control)
            left,top=G.ScreenToClient(window.hwnd,(rect[0],rect[1]))
            right,bottom=G.ScreenToClient(window.hwnd,(rect[2],rect[3]))
            assert left>=0 and top>=0 and right<=width+1 and bottom<=height+1,(key,left,top,right,bottom,width,height)
    capture('child-small.png')
    window.update({});time.sleep(.2)
    assert G.GetWindowText(window.controls[4])=='Đang chờ KidSafe…'
    (out/'native.json').write_text(json.dumps({'window':True,'tabs':True,'custom_request':True,'small_window_controls_fit':True,'unknown_not_zero':True},indent=2))
    print('PASS native window, tabs, custom minutes and message, minimum size and disconnected state')
finally:
    window.close();window.thread.join(3)
