"""AVD management tools: list, create, delete."""

from android_emulator_mcp.sdk import sdk_exec, detect_arch


def list_avds() -> str:
    """List all existing AVDs with their details."""
    try:
        output = sdk_exec("avdmanager", "list", "avd")
    except RuntimeError:
        output = ""

    if not output or "Name:" not in output:
        return "No AVDs found. Use create_avd() to create one."
    return output


def create_avd(
    name: str,
    api_level: int = 35,
    device: str = "pixel_8",
    arch: str | None = None,
) -> str:
    """Create a new AVD, installing the system image if needed."""
    if arch is None:
        arch = detect_arch()

    package = f"system-images;android-{api_level};google_apis;{arch}"

    # Install system image if not present
    try:
        sdk_exec(
            "sdkmanager", "--install", package,
            timeout=600,
        )
    except RuntimeError as e:
        if "already installed" not in str(e).lower():
            raise

    # Accept licenses non-interactively
    sdk_exec("avdmanager", "create", "avd",
             "--name", name,
             "--package", package,
             "--device", device,
             "--force",
             timeout=60)

    return f"AVD '{name}' created (API {api_level}, {device}, {arch})."


def delete_avd(name: str) -> str:
    """Delete an existing AVD."""
    sdk_exec("avdmanager", "delete", "avd", "--name", name)
    return f"AVD '{name}' deleted."
