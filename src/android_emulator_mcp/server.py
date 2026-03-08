"""MCP server for managing local Android emulators."""

from mcp.server.fastmcp import FastMCP

from android_emulator_mcp.tools import avd, emulator, images, sensors

mcp = FastMCP(
    "android-emulator",
    instructions="""You manage Android emulators on the local machine.

## Typical workflow
1. Call `list_avds()` to see existing emulators.
2. If none exist, call `create_avd(name="test")` to create one.
3. Call `start_emulator(name="test")` to boot it.
4. Once running, switch to adb-mcp tools for device interaction.
5. When done, call `stop_emulator()` to shut it down.

## Sensor simulation
Use `sensor_status()`, `sensor_get()`, and `sensor_set()` to simulate sensor data on a running emulator.
For example, `sensor_set(sensor="acceleration", x=0, y=9.77, z=0)` simulates holding the phone upright.
""",
)


@mcp.tool()
def list_avds() -> str:
    """List all existing AVDs with their details (name, target API, device type, status)."""
    return avd.list_avds()


@mcp.tool()
def create_avd(
    name: str,
    api_level: int = 35,
    device: str = "pixel_8",
    arch: str | None = None,
) -> str:
    """Create a new AVD. Installs the system image automatically if not present.

    Args:
        name: AVD name
        api_level: Android API level (default: 35)
        device: Device profile (default: pixel_8)
        arch: CPU architecture (default: auto-detect, arm64-v8a on Apple Silicon)
    """
    return avd.create_avd(name, api_level, device, arch)


@mcp.tool()
def delete_avd(name: str) -> str:
    """Delete an existing AVD.

    Args:
        name: Name of the AVD to delete
    """
    return avd.delete_avd(name)


@mcp.tool()
def start_emulator(
    name: str,
    no_window: bool = False,
    wipe_data: bool = False,
) -> str:
    """Start an AVD and wait for it to boot. Returns the device serial.

    Args:
        name: Name of the AVD to start
        no_window: Run headless without a window
        wipe_data: Wipe user data and start fresh
    """
    return emulator.start_emulator(name, no_window, wipe_data)


@mcp.tool()
def stop_emulator(serial: str | None = None) -> str:
    """Stop a running emulator.

    Args:
        serial: Emulator serial (e.g. emulator-5554). Defaults to the last started emulator.
    """
    return emulator.stop_emulator(serial)


@mcp.tool()
def emulator_status() -> str:
    """Check which emulators are currently running."""
    return emulator.emulator_status()


@mcp.tool()
def list_system_images() -> str:
    """List available and installed system images."""
    return images.list_system_images()


@mcp.tool()
def sensor_status(serial: str | None = None) -> str:
    """List all available sensors and their status on a running emulator.

    Args:
        serial: Emulator serial (e.g. emulator-5554). Defaults to the last started emulator.
    """
    serial = serial or emulator._last_serial
    if not serial:
        return "No serial specified and no previously started emulator tracked."
    return sensors.sensor_status(serial)


@mcp.tool()
def sensor_get(sensor: str, serial: str | None = None) -> str:
    """Get current values for a sensor on a running emulator.

    Args:
        sensor: Sensor name (e.g. acceleration, gyroscope, magnetic-field, orientation,
                temperature, proximity, light, pressure, humidity)
        serial: Emulator serial (e.g. emulator-5554). Defaults to the last started emulator.
    """
    serial = serial or emulator._last_serial
    if not serial:
        return "No serial specified and no previously started emulator tracked."
    return sensors.sensor_get(serial, sensor)


@mcp.tool()
def sensor_set(
    sensor: str,
    x: float,
    y: float = 0.0,
    z: float = 0.0,
    serial: str | None = None,
) -> str:
    """Set sensor values on a running emulator.

    Common sensors and typical values:
        acceleration    - x, y, z in m/s² (default: 0, 9.77, 0 for upright)
        gyroscope       - x, y, z in rad/s
        magnetic-field  - x, y, z in microtesla
        orientation     - azimuth, pitch, roll in degrees
        temperature     - x = degrees Celsius (y, z ignored)
        proximity       - x = distance in cm (y, z ignored)
        light           - x = lux (y, z ignored)
        pressure        - x = hPa (y, z ignored)
        humidity        - x = percent (y, z ignored)

    Args:
        sensor: Sensor name
        x: First value (or the only value for scalar sensors)
        y: Second value (default: 0.0)
        z: Third value (default: 0.0)
        serial: Emulator serial (e.g. emulator-5554). Defaults to the last started emulator.
    """
    serial = serial or emulator._last_serial
    if not serial:
        return "No serial specified and no previously started emulator tracked."
    return sensors.sensor_set(serial, sensor, x, y, z)


def main():
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()
