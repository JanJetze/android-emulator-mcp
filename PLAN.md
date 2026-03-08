# android-emulator-mcp

MCP server for managing local Android emulators (AVDs). Companion to [adb-mcp](https://github.com/JanJetze/adb-mcp) — this project handles emulator lifecycle, while adb-mcp handles device interaction.

## Scope

Manage the emulator lifecycle: create, start, stop, and list AVDs. Once an emulator is running, the user switches to adb-mcp for all device interaction (tapping, screenshots, etc.).

**In scope:** AVD management, system image management, emulator start/stop.
**Out of scope:** ADB commands, device interaction, screenshots, UI automation (all handled by adb-mcp).

## Prerequisites

The user must have the Android command-line tools installed:
```bash
brew install --cask android-commandlinetools
```

The MCP server should detect whether the required tools (`sdkmanager`, `avdmanager`, `emulator`) are available and give clear error messages if not.

## Tools

### `list_avds`
List all existing AVDs with their details (name, target API, device type, status).
- Wraps `emulator -list-avds` and `avdmanager list avd`

### `create_avd`
Create a new AVD.
- **Parameters:**
  - `name` (str, required) — AVD name
  - `api_level` (int, default: 35) — Android API level
  - `device` (str, default: "pixel_8") — device profile
  - `arch` (str, default: auto-detect arm64-v8a on Apple Silicon, x86_64 otherwise) — CPU architecture
- Installs the system image automatically if not present (`sdkmanager`)
- Wraps `avdmanager create avd`

### `delete_avd`
Delete an existing AVD.
- **Parameters:**
  - `name` (str, required)
- Wraps `avdmanager delete avd`

### `start_emulator`
Start an AVD.
- **Parameters:**
  - `name` (str, required)
  - `no_window` (bool, default: False) — run headless
  - `wipe_data` (bool, default: False) — start fresh
- Launches `emulator -avd <name>` as a background process
- Waits for boot to complete (`adb wait-for-device` + `getprop sys.boot_completed`)
- Returns the device serial (e.g., `emulator-5554`)

### `stop_emulator`
Stop a running emulator.
- **Parameters:**
  - `serial` (str, optional) — defaults to the last started emulator
- Sends `adb -s <serial> emu kill`

### `list_system_images`
List available and installed system images.
- Wraps `sdkmanager --list` filtered to system images
- Shows which are installed vs available for download

### `emulator_status`
Check which emulators are currently running.
- Wraps `adb devices` filtered to emulator serials

## Architecture

- Python package, same structure as adb-mcp
- Uses `mcp[cli]` (FastMCP)
- Locates `sdkmanager`, `avdmanager`, `emulator` via `shutil.which()` with fallback to common Homebrew paths
- Emulator processes started via `subprocess.Popen` (detached), tracked by PID for cleanup

## MCP Instructions

```
You manage Android emulators on the local machine.

## Typical workflow
1. Call `list_avds()` to see existing emulators.
2. If none exist, call `create_avd(name="test")` to create one.
3. Call `start_emulator(name="test")` to boot it.
4. Once running, switch to adb-mcp tools for device interaction.
5. When done, call `stop_emulator()` to shut it down.
```

## Implementation order

1. Project scaffolding (pyproject.toml, package structure)
2. SDK tool discovery (find sdkmanager/avdmanager/emulator binaries)
3. `list_avds` and `emulator_status` (read-only, safe to develop first)
4. `list_system_images`
5. `create_avd` and `delete_avd`
6. `start_emulator` and `stop_emulator`
7. README and MCP server instructions
