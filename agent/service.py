"""Windows service entry point; installing is an explicit child-lab operation."""
from pathlib import Path
import os
import threading
import sys

# SCM may import by absolute file path; never depend on SYSTEM's current dir.
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import win32service
import win32serviceutil


class KidSafeService(win32serviceutil.ServiceFramework):
    _svc_name_ = 'KidSafe'
    _svc_display_name_ = 'KidSafe visible child lab agent'
    _svc_description_ = 'Stops enforcement when the visible child tray disappears.'

    def __init__(self, args):
        super().__init__(args)
        self.stop_event = threading.Event()
        self.runtime = None

    def GetAcceptedControls(self):
        return (
            win32service.SERVICE_ACCEPT_STOP
            | win32service.SERVICE_ACCEPT_SHUTDOWN
            | win32service.SERVICE_ACCEPT_SESSIONCHANGE
            | win32service.SERVICE_ACCEPT_POWEREVENT
        )

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        if self.runtime is not None:
            self.runtime.pause_for_shutdown()
        self.stop_event.set()

    def SvcShutdown(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        if self.runtime is not None:
            self.runtime.pause_for_shutdown()
        self.stop_event.set()

    def SvcOtherEx(self, control, event_type, data):
        runtime = self.runtime
        if runtime is None:
            return
        if control == win32service.SERVICE_CONTROL_SESSIONCHANGE:
            # WTS_CONSOLE_CONNECT=1, WTS_CONSOLE_DISCONNECT=2, WTS_REMOTE_CONNECT=3,
            # WTS_REMOTE_DISCONNECT=4, WTS_SESSION_LOGON=5, WTS_SESSION_LOGOFF=6,
            # WTS_SESSION_LOCK=7, WTS_SESSION_UNLOCK=8
            if event_type in (2, 4, 6, 7):
                runtime.set_session_locked(True)
            elif event_type in (1, 3, 5, 8):
                runtime.set_session_locked(False)
        elif control == win32service.SERVICE_CONTROL_POWEREVENT:
            # PBT_APMSUSPEND=4, PBT_APMRESUMECRITICAL=6, PBT_APMRESUMESUSPEND=7, PBT_APMRESUMEAUTOMATIC=18
            if event_type == 4:
                runtime.set_power_suspended(True)
            elif event_type in (6, 7, 18):
                runtime.set_power_suspended(False)

    def SvcDoRun(self):
        from agent.runtime import Runtime
        config = Path(os.environ.get('ProgramData', r'C:\ProgramData')) / 'KidSafe/service/config.json'
        runtime = Runtime(config, self.stop_event)
        self.runtime = runtime
        if runtime.config.get('setup_pending'):
            runtime.store.close()
            config.with_name('setup-ready').touch()
            return
        try:
            runtime.run()
        finally:
            self.runtime = None


if __name__ == '__main__':
    if sys.argv[1:] == ['--run-service']:
        import servicemanager
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(KidSafeService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(KidSafeService)
