"""Parent-password verification for legitimate uninstall on the child machine (R-F4-05)."""
from __future__ import annotations

import argparse
import getpass
import json
from pathlib import Path
import sys

from agent.transport import HTTPFailure, PinnedHTTPS


EXIT_OK = 0
EXIT_DENIED = 1
EXIT_TOTP_REQUIRED = 2
EXIT_LOCKED = 3


def _console_prompt(*, totp_required: bool = False, error: str = "") -> tuple[str, str] | None:
    if error:
        print(error, file=sys.stderr)
    try:
        pw = getpass.getpass("Mat khau phu huynh KidSafe: ")
        if not pw:
            return None
        code = input("Ma xac thuc 2 buoc (6 chu so): ").strip() if totp_required else ""
        return pw, code
    except (EOFError, KeyboardInterrupt):
        return None


def authorize_uninstall_status(
    config_path: str | Path,
    *,
    password: str,
    username: str | None = None,
    totp_code: str | None = None,
    transport_cls=PinnedHTTPS,
) -> int:
    """Verify parent password against the server and return an explicit status code."""
    cfg = json.loads(Path(config_path).read_text(encoding="utf-8-sig"))
    device_id = str(cfg.get("device_id") or "").strip()
    server_url = str(cfg.get("server_url") or "").strip()
    ca_file = str(cfg.get("ca_file") or "").strip()
    pin = str(cfg.get("certificate_pin") or "").strip()
    if not (device_id and server_url and ca_file and pin and password):
        return EXIT_DENIED

    transport = transport_cls(server_url, ca_file, pin)
    payload = {"device_id": device_id, "password": password}
    if username:
        payload["username"] = username
    if totp_code:
        payload["totp_code"] = totp_code
    try:
        response = transport.request("POST", "/api/device/uninstall-authorize", body=payload)
    except HTTPFailure as exc:
        if exc.status == 423:
            return EXIT_LOCKED
        return EXIT_DENIED
    if isinstance(response, dict) and response.get("authorized") is True:
        return EXIT_OK
    if isinstance(response, dict) and response.get("totp_required"):
        return EXIT_TOTP_REQUIRED
    return EXIT_DENIED


def authorize_uninstall(
    config_path: str | Path,
    *,
    password: str | None = None,
    username: str | None = None,
    totp_code: str | None = None,
    prompt_fn=None,
    transport_cls=PinnedHTTPS,
) -> bool:
    """Verify parent password against the server and record an uninstall audit event."""
    if password is not None:
        return (
            authorize_uninstall_status(
                config_path,
                password=password,
                username=username,
                totp_code=totp_code,
                transport_cls=transport_cls,
            )
            == EXIT_OK
        )

    ask = prompt_fn or _console_prompt
    need_totp = False
    last_error = ""
    for _ in range(5):
        entered = ask(totp_required=need_totp, error=last_error)
        if entered is None:
            return False
        pw, code = entered
        status = authorize_uninstall_status(
            config_path,
            password=pw,
            username=username,
            totp_code=code or None,
            transport_cls=transport_cls,
        )
        if status == EXIT_OK:
            return True
        if status == EXIT_TOTP_REQUIRED:
            need_totp = True
            last_error = "Tài khoản có bật 2FA. Vui lòng nhập thêm mã 6 chữ số."
            continue
        if status == EXIT_LOCKED:
            last_error = "Tài khoản phụ huynh đang tạm khóa 15 phút do nhập sai nhiều lần."
            continue
        last_error = "Mật khẩu hoặc mã xác thực chưa đúng."
    return False


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify KidSafe parent password before uninstall")
    parser.add_argument("--config", required=True, help="Path to service config.json")
    parser.add_argument("--password", default=None, help="Parent password")
    parser.add_argument("--password-stdin", action="store_true", help="Read JSON {password, totp_code} from stdin")
    parser.add_argument("--username", default=None, help="Optional parent username")
    parser.add_argument("--totp-code", default=None, help="Optional 6-digit TOTP code")
    args = parser.parse_args(argv)
    try:
        if args.password_stdin:
            raw = sys.stdin.read().strip()
            data = json.loads(raw) if raw else {}
            pw = str(data.get("password") or "")
            code = str(data.get("totp_code") or "") or None
            return authorize_uninstall_status(args.config, password=pw, username=args.username, totp_code=code)
        ok = authorize_uninstall(
            args.config,
            password=args.password,
            username=args.username,
            totp_code=args.totp_code,
        )
    except Exception as exc:
        print(f"KidSafe uninstall authorization error: {exc}", file=sys.stderr)
        return EXIT_DENIED
    return EXIT_OK if ok else EXIT_DENIED


if __name__ == "__main__":
    raise SystemExit(main())
