"""Sensor simulation via the emulator telnet console."""

import os
import telnetlib
import time


def _get_console_port(serial: str) -> int:
    """Extract the console port from an emulator serial like 'emulator-5554'."""
    if not serial.startswith("emulator-"):
        raise ValueError(f"Invalid emulator serial: {serial}")
    return int(serial.split("-")[1])


def _get_auth_token() -> str | None:
    """Read the emulator console auth token."""
    token_path = os.path.expanduser("~/.emulator_console_auth_token")
    if os.path.isfile(token_path):
        with open(token_path) as f:
            return f.read().strip()
    return None


def _console_command(serial: str, command: str, timeout: int = 5) -> str:
    """Send a command to the emulator telnet console and return the response."""
    port = _get_console_port(serial)
    tn = telnetlib.Telnet("localhost", port, timeout=timeout)
    try:
        # Wait for initial prompt
        tn.read_until(b"OK", timeout=timeout)

        # Authenticate if needed
        token = _get_auth_token()
        if token:
            tn.write(f"auth {token}\n".encode())
            tn.read_until(b"OK", timeout=timeout)

        # Send the command
        tn.write(f"{command}\n".encode())
        time.sleep(0.3)

        # Read response until OK or error
        response = tn.read_very_eager().decode(errors="replace")

        tn.write(b"quit\n")
        return response.strip()
    finally:
        tn.close()


def _clean_response(raw: str) -> str:
    """Strip OK markers and blank lines from a console response."""
    return "\n".join(
        line.strip() for line in raw.splitlines()
        if line.strip() and line.strip() != "OK"
    )


def sensor_status(serial: str) -> str:
    """List all available sensors and their status."""
    try:
        raw = _console_command(serial, "sensor status")
    except Exception as e:
        return f"Failed to query sensors on {serial}: {e}"
    return _clean_response(raw) or "No sensor information returned."


def sensor_get(serial: str, sensor: str) -> str:
    """Get current values for a sensor."""
    try:
        raw = _console_command(serial, f"sensor get {sensor}")
    except Exception as e:
        return f"Failed to get sensor '{sensor}' on {serial}: {e}"
    return _clean_response(raw) or f"No data returned for sensor '{sensor}'."


def sensor_set(serial: str, sensor: str, x: float, y: float = 0.0, z: float = 0.0) -> str:
    """Set sensor values."""
    value = f"{x}:{y}:{z}"
    try:
        raw = _console_command(serial, f"sensor set {sensor} {value}")
    except Exception as e:
        return f"Failed to set sensor '{sensor}' on {serial}: {e}"

    if "OK" in raw or not raw:
        return f"Sensor '{sensor}' set to {value} on {serial}."
    return raw
