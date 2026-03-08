"""Locate and execute Android SDK command-line tools."""

import os
import platform
import shutil
import subprocess

# Common Homebrew paths for Android command-line tools
_HOMEBREW_SDK_PATHS = [
    os.path.expanduser("~/Library/Android/sdk"),
    "/usr/local/share/android-commandlinetools",
    "/opt/homebrew/share/android-commandlinetools",
]

_tool_cache: dict[str, str] = {}


def _find_tool(name: str) -> str | None:
    """Find an Android SDK tool binary by name."""
    if name in _tool_cache:
        return _tool_cache[name]

    # Try PATH first
    path = shutil.which(name)
    if path:
        _tool_cache[name] = path
        return path

    # Search common SDK locations
    for sdk_root in _HOMEBREW_SDK_PATHS:
        if not os.path.isdir(sdk_root):
            continue
        # Tools can be in multiple subdirectories
        candidates = [
            os.path.join(sdk_root, "cmdline-tools", "latest", "bin", name),
            os.path.join(sdk_root, "emulator", name),
            os.path.join(sdk_root, "platform-tools", name),
            os.path.join(sdk_root, "bin", name),
        ]
        for candidate in candidates:
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                _tool_cache[name] = candidate
                return candidate

    return None


def get_tool(name: str) -> str:
    """Get the path to an Android SDK tool, raising an error if not found."""
    path = _find_tool(name)
    if path is None:
        raise FileNotFoundError(
            f"'{name}' not found. Install Android command-line tools:\n"
            f"  brew install --cask android-commandlinetools\n"
            f"Then ensure the tools are on your PATH or in ~/Library/Android/sdk."
        )
    return path


def sdk_exec(tool: str, *args: str, timeout: int = 120) -> str:
    """Run an SDK tool and return its stdout."""
    cmd = [get_tool(tool), *args]
    result = subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        timeout=timeout,
    )
    if result.returncode != 0:
        error = result.stderr.strip() or result.stdout.strip()
        raise RuntimeError(f"{tool} failed: {error}")
    return result.stdout.strip()


def get_android_home() -> str:
    """Get ANDROID_HOME / ANDROID_SDK_ROOT path."""
    for env_var in ("ANDROID_HOME", "ANDROID_SDK_ROOT"):
        val = os.environ.get(env_var)
        if val and os.path.isdir(val):
            return val
    # Fallback to common locations
    for path in _HOMEBREW_SDK_PATHS:
        if os.path.isdir(path):
            return path
    raise FileNotFoundError(
        "Android SDK not found. Set ANDROID_HOME or install via:\n"
        "  brew install --cask android-commandlinetools"
    )


def detect_arch() -> str:
    """Detect the appropriate system image architecture."""
    machine = platform.machine().lower()
    if machine in ("arm64", "aarch64"):
        return "arm64-v8a"
    return "x86_64"
