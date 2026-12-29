"""Wi-Fi through NetworkManager's nmcli (Raspberry Pi OS Bookworm and later).

Every function blocks for a few seconds, so call them with tasks.run_async.
nmcli runs through sudo: the app runs as a service with no login session, and
NetworkManager only lets session users scan and connect without it.
"""

import shutil
import subprocess
import sys


class WifiError(Exception):
    pass


class NeedsPassword(WifiError):
    pass


def available():
    return sys.platform.startswith("linux") and shutil.which("nmcli") is not None


def _nmcli(*args, timeout=45):
    proc = subprocess.run(["sudo", "-n", "nmcli", *args], capture_output=True, text=True, timeout=timeout)
    if proc.returncode != 0:
        message = (proc.stderr or proc.stdout).strip().splitlines()
        raise WifiError(message[-1] if message else f"nmcli failed ({proc.returncode})")
    return proc.stdout


def _split(line):
    """Split one line of nmcli -t output. Colons inside a value come as '\\:'."""
    fields, current, escaped = [], "", False
    for ch in line:
        if escaped:
            current += ch
            escaped = False
        elif ch == "\\":
            escaped = True
        elif ch == ":":
            fields.append(current)
            current = ""
        else:
            current += ch
    fields.append(current)
    return fields


def scan():
    """Visible networks, connected one first, then strongest first. Each is a
    dict: ssid, signal (0-100), secure (bool), active (bool)."""
    out = _nmcli("-t", "-f", "IN-USE,SSID,SIGNAL,SECURITY", "dev", "wifi", "list", "--rescan", "yes")
    best = {}
    for line in out.splitlines():
        fields = _split(line)
        if len(fields) < 4 or not fields[1]:
            continue  # hidden networks have no name
        security = fields[3].strip()
        net = {
            "ssid": fields[1],
            "signal": int(fields[2]) if fields[2].isdigit() else 0,
            "secure": bool(security) and security != "--",
            "active": fields[0].strip() == "*",
        }
        old = best.get(net["ssid"])  # the same name can come from several access points
        if old is None or net["active"] or (not old["active"] and net["signal"] > old["signal"]):
            best[net["ssid"]] = net
    return sorted(best.values(), key=lambda n: (not n["active"], -n["signal"]))


def status():
    """(connected SSID or None, IPv4 address or None)."""
    ssid = None
    try:
        for line in _nmcli("-t", "-f", "ACTIVE,SSID", "dev", "wifi").splitlines():
            fields = _split(line)
            if fields[0] == "yes" and len(fields) > 1:
                ssid = fields[1]
    except WifiError:
        pass
    ip = None
    try:
        out = subprocess.run(["hostname", "-I"], capture_output=True, text=True, timeout=5).stdout.split()
        ip = next((a for a in out if "." in a), None)
    except (OSError, subprocess.SubprocessError):
        pass
    return ssid, ip


def connect(ssid, password=None):
    """Join a network. Without a password NetworkManager uses a saved one, if
    any; raises NeedsPassword when it has none."""
    args = ["dev", "wifi", "connect", ssid]
    if password:
        args += ["password", password]
    try:
        _nmcli(*args, timeout=60)
    except WifiError as exc:
        text = str(exc).lower()
        if password:
            # a failed attempt leaves a profile with the wrong password behind
            try:
                _nmcli("connection", "delete", "id", ssid, timeout=15)
            except WifiError:
                pass
            if "secrets" in text or "psk" in text or "password" in text:
                raise WifiError("Wrong password") from None
            raise
        if "secrets" in text or "psk" in text or "password" in text:
            raise NeedsPassword(ssid) from None
        raise
