"""Mirror signed domain rules in the child account's Chromium navigation policies."""
from __future__ import annotations

from agent.dns_proxy import normalize_domain


BROWSER_POLICY_PATHS = (
    r"Software\Policies\Microsoft\Edge",
    r"Software\Policies\Google\Chrome",
    r"Software\Policies\BraveSoftware\Brave",
    r"Software\Policies\CocCoc\Browser",
)
BROWSER_RULE_LIMIT = 1000
_OWNER_NAME = "KidSafeOwner"
_OWNER_VALUE = "KidSafe.Windows"


def web_policy_notice(previous, current):
    """Describe a change in the applied filter without exposing browsing data."""
    old_categories = set(previous.get("blocked_categories", ()))
    new_categories = set(current.get("blocked_categories", ()))
    old_domains = set(previous.get("blocked_domains", ()))
    new_domains = set(current.get("blocked_domains", ()))
    changes = []
    if old_categories != new_categories:
        if old_categories < new_categories:
            changes.append("bật chặn thêm nhóm website")
        elif new_categories < old_categories:
            changes.append("tắt chặn một số nhóm website")
        else:
            changes.append("đổi các nhóm website bị chặn")
    elif old_domains != new_domains:
        if old_domains < new_domains:
            changes.append("thêm tên miền vào danh sách chặn")
        elif new_domains < old_domains:
            changes.append("gỡ tên miền khỏi danh sách chặn")
        else:
            changes.append("cập nhật danh sách tên miền bị chặn")
    if previous.get("safesearch", True) != current.get("safesearch", True):
        changes.append("bật tìm kiếm an toàn" if current.get("safesearch", True) else "tắt tìm kiếm an toàn")
    return f"Ba mẹ vừa {' và '.join(changes)}. Máy này đã nhận quy tắc mới." if changes else None


def browser_domains(domains):
    """Only emit DNS names, never browser policy wildcards or URL patterns."""
    clean = set()
    for domain in domains:
        try:
            name = normalize_domain(domain)
        except ValueError:
            continue
        if "." in name:
            clean.add(name)
    result = []
    for name in sorted(clean, key=lambda item: (item.count("."), item)):
        labels = name.split(".")
        if not any(".".join(labels[index:]) in clean for index in range(1, len(labels) - 1)):
            result.append(name)
    return tuple(result[:BROWSER_RULE_LIMIT])


def _volatile_list(parent, registry):
    # Volatile keys disappear when Windows unloads the child's profile.
    import ctypes
    from ctypes import wintypes

    create = ctypes.WinDLL("Advapi32").RegCreateKeyExW
    create.argtypes = [
        wintypes.HKEY, wintypes.LPCWSTR, wintypes.DWORD, wintypes.LPWSTR,
        wintypes.DWORD, wintypes.DWORD, wintypes.LPVOID,
        ctypes.POINTER(wintypes.HKEY), ctypes.POINTER(wintypes.DWORD),
    ]
    create.restype = wintypes.LONG
    handle, disposition = wintypes.HKEY(), wintypes.DWORD()
    status = create(int(parent), "URLBlocklist", 0, None, 1, registry.KEY_READ | registry.KEY_WRITE,
                    None, ctypes.byref(handle), ctypes.byref(disposition))
    if status:
        raise ctypes.WinError(status)
    try:
        if disposition.value == 1:  # REG_CREATED_NEW_KEY
            registry.SetValueEx(handle.value, _OWNER_NAME, 0, registry.REG_SZ, _OWNER_VALUE)
    finally:
        registry.CloseKey(handle.value)
    return registry.OpenKey(parent, "URLBlocklist", 0, registry.KEY_READ | registry.KEY_WRITE)


def apply_browser_rules(username, domains, log):
    """Change only lists created by KidSafe, without touching machine policy."""
    import winreg
    import pywintypes
    import win32security

    try:
        sid, _, _ = win32security.LookupAccountName(None, username)
    except pywintypes.error as error:
        log(f"Could not resolve child account for browser rules: {error}")
        return None
    sid_string = win32security.ConvertSidToStringSid(sid)
    desired = {str(index): domain for index, domain in enumerate(domains, 1)}
    changed = False
    succeeded = 0
    try:
        hive = winreg.OpenKey(winreg.HKEY_USERS, sid_string, 0, winreg.KEY_READ | winreg.KEY_WRITE)
    except FileNotFoundError:
        return None
    except OSError as error:
        log(f"Could not open child profile for browser rules: {error}")
        return None
    with hive:
        for path in BROWSER_POLICY_PATHS:
            try:
                path_changed = _sync_browser_list(winreg, hive, path, desired)
                if path_changed is not None:
                    succeeded += 1
                    changed = changed or path_changed
            except OSError as error:
                log(f"Browser URLBlocklist update failed for {path}: {error}")
    return changed if succeeded else None


def _sync_browser_list(registry, hive, path, desired):
    try:
        parent = registry.OpenKey(hive, path, 0, registry.KEY_READ | registry.KEY_WRITE)
    except FileNotFoundError:
        if not desired:
            return False
        parent = registry.CreateKeyEx(hive, path, 0, registry.KEY_READ | registry.KEY_WRITE)
    with parent:
        try:
            key = registry.OpenKey(parent, "URLBlocklist", 0, registry.KEY_READ | registry.KEY_WRITE)
        except FileNotFoundError:
            if not desired:
                return False
            key = _volatile_list(parent, registry)
        with key:
            try:
                owner, _ = registry.QueryValueEx(key, _OWNER_NAME)
            except FileNotFoundError:
                return None
            if owner != _OWNER_VALUE:
                return None
            current = {}
            for index in range(registry.QueryInfoKey(key)[1]):
                name, value, kind = registry.EnumValue(key, index)
                if name.isascii() and name.isdecimal():
                    current[name] = (value, kind)
            wanted = {name: (value, registry.REG_SZ) for name, value in desired.items()}
            for name, (value, kind) in wanted.items():
                if current.get(name) != (value, kind):
                    registry.SetValueEx(key, name, 0, kind, value)
            for name in current.keys() - wanted.keys():
                registry.DeleteValue(key, name)
            subkeys, values, _ = registry.QueryInfoKey(key)
        if not desired and subkeys == 0 and values == 1:
            registry.DeleteKey(parent, "URLBlocklist")
        return current != wanted


def refresh_user_policy():
    """Ask Windows in the interactive child session to refresh user policy."""
    import ctypes
    from ctypes import wintypes

    refresh = ctypes.WinDLL("userenv", use_last_error=True).RefreshPolicyEx
    refresh.argtypes = [wintypes.BOOL, wintypes.DWORD]
    refresh.restype = wintypes.BOOL
    if not refresh(False, 1):  # RP_FORCE, for the current user only.
        raise ctypes.WinError(ctypes.get_last_error())
