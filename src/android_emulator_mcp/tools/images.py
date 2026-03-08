"""System image management tools."""

from android_emulator_mcp.sdk import sdk_exec


def list_system_images() -> str:
    """List available and installed system images."""
    output = sdk_exec("sdkmanager", "--list", timeout=60)

    lines = output.splitlines()
    installed = []
    available = []
    section = None

    for line in lines:
        lower = line.strip().lower()
        if "installed packages:" in lower:
            section = "installed"
            continue
        elif "available packages:" in lower:
            section = "available"
            continue
        elif "available updates:" in lower:
            section = None
            continue

        stripped = line.strip()
        if not stripped or stripped.startswith("---") or stripped.startswith("Path"):
            continue

        if "system-images;" in stripped:
            # Extract the package path (first column)
            parts = stripped.split("|")
            package = parts[0].strip()
            if section == "installed":
                installed.append(package)
            elif section == "available":
                available.append(package)

    result = ""
    if installed:
        result += "Installed system images:\n"
        for img in sorted(installed):
            result += f"  - {img}\n"
    else:
        result += "No system images installed.\n"

    if available:
        result += "\nAvailable for download:\n"
        for img in sorted(available):
            result += f"  - {img}\n"

    return result.strip() or "No system images found."
