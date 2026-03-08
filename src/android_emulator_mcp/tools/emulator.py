"""Emulator lifecycle tools: start, stop, status."""

import subprocess
import time

from android_emulator_mcp.sdk import get_tool, sdk_exec

# Track the last started emulator serial
_last_serial: str | None = None


def _adb_exec(*args: str, timeout: int = 30) -> str:
    """Run an adb command and return stdout."""
    adb = get_tool("adb")
    result = subprocess.run(
        [adb, *args],
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if result.returncode != 0:
        error = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"adb failed: {error}")
    return result.stdout.strip()


def emulator_status() -> str:
    """Check which emulators are currently running."""
    try:
        output = _adb_exec("devices")
    except (RuntimeError, FileNotFoundError):
        return "No running emulators found (adb not available)."

    lines = output.strip().splitlines()
    emulators = [
        line for line in lines[1:]
        if line.strip() and line.strip().startswith("emulator-")
    ]

    if not emulators:
        return "No running emulators."

    result = "Running emulators:\n"
    for line in emulators:
        parts = line.split("\t")
        serial = parts[0].strip()
        state = parts[1].strip() if len(parts) > 1 else "unknown"
        result += f"  - {serial} ({state})\n"
    return result.strip()


def start_emulator(
    name: str,
    no_window: bool = False,
    wipe_data: bool = False,
) -> str:
    """Start an AVD and wait for it to boot."""
    global _last_serial

    emulator_bin = get_tool("emulator")

    cmd = [emulator_bin, "-avd", name]
    if no_window:
        cmd.append("-no-window")
    if wipe_data:
        cmd.append("-wipe-data")

    # Launch emulator as a detached background process
    process = subprocess.Popen(
        cmd,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        start_new_session=True,
    )

    # Wait for the emulator to appear in adb devices
    serial = _wait_for_emulator_serial(timeout=60)
    if serial is None:
        return (
            f"Emulator process started (PID {process.pid}) but no emulator "
            f"serial detected within 60 seconds. Check 'emulator_status()'."
        )

    _last_serial = serial

    # Wait for boot to complete
    _wait_for_boot(serial, timeout=120)

    return f"Emulator '{name}' is running on {serial}."


def _wait_for_emulator_serial(timeout: int = 60) -> str | None:
    """Wait for a new emulator serial to appear in adb devices."""
    # Get currently running emulators
    try:
        before = _get_emulator_serials()
    except Exception:
        before = set()

    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            current = _get_emulator_serials()
            new = current - before
            if new:
                return sorted(new)[0]
        except Exception:
            pass
        time.sleep(2)
    return None


def _get_emulator_serials() -> set[str]:
    """Get the set of currently connected emulator serials."""
    output = _adb_exec("devices")
    serials = set()
    for line in output.strip().splitlines()[1:]:
        if line.strip().startswith("emulator-"):
            serial = line.split("\t")[0].strip()
            serials.add(serial)
    return serials


def _wait_for_boot(serial: str, timeout: int = 120) -> None:
    """Wait for the emulator to finish booting."""
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            result = _adb_exec("-s", serial, "shell", "getprop", "sys.boot_completed")
            if result.strip() == "1":
                return
        except Exception:
            pass
        time.sleep(3)


def stop_emulator(serial: str | None = None) -> str:
    """Stop a running emulator."""
    if serial is None:
        serial = _last_serial
    if serial is None:
        return (
            "No serial specified and no previously started emulator tracked. "
            "Use emulator_status() to find running emulators, then pass the serial."
        )

    try:
        _adb_exec("-s", serial, "emu", "kill")
    except RuntimeError as e:
        return f"Failed to stop {serial}: {e}"

    return f"Emulator {serial} stopped."
