from __future__ import annotations

import argparse
import math
import platform
import subprocess
import time


def _import_pycozmo():
    try:
        import pycozmo
    except Exception as exc:  # pragma: no cover - intentionally user-facing
        raise SystemExit(
            "Direct mode needs PyCozmo. Run:\n\n"
            "  ./start.sh --with-direct\n\n"
            "Then connect your computer to Cozmo's Wi-Fi and try again.\n\n"
            "Original error: %s" % exc
        )
    return pycozmo


def _connect():
    pycozmo = _import_pycozmo()
    cli = pycozmo.Client()
    cli.start()
    try:
        cli.connect()
        cli.wait_for_robot(timeout=10)
        return cli
    except Exception:
        cli.stop()
        raise


def _with_client(callback):
    cli = _connect()
    try:
        return callback(cli)
    finally:
        try:
            cli.disconnect()
        finally:
            cli.stop()


def _direct_light(color: str):
    pycozmo = _import_pycozmo()
    return {
        "off": pycozmo.lights.off_light,
        "red": pycozmo.lights.red_light,
        "green": pycozmo.lights.green_light,
        "blue": pycozmo.lights.blue_light,
        "white": pycozmo.lights.white_light,
    }[color]


def _wifi_device_macos() -> str | None:
    result = subprocess.run(
        ["networksetup", "-listallhardwareports"],
        check=True,
        capture_output=True,
        text=True,
    )
    current_port = None
    for line in result.stdout.splitlines():
        if line.startswith("Hardware Port:"):
            current_port = line.split(":", 1)[1].strip()
        elif current_port in {"Wi-Fi", "AirPort"} and line.startswith("Device:"):
            return line.split(":", 1)[1].strip()
    return None


def command_direct_doctor(_args):
    pycozmo = _import_pycozmo()
    print("ozrvv direct Cozmo mode")
    print("-----------------------")
    print("PyCozmo: %s" % getattr(pycozmo, "__version__", "unknown"))
    print("Backend: direct Wi-Fi")
    print("Phone app: not used")


def command_direct_wifi(args):
    if platform.system() != "Darwin":
        raise SystemExit(
            "Automatic Wi-Fi joining is currently implemented for macOS. "
            "Connect to Cozmo's Wi-Fi manually, then run a direct command."
        )

    device = args.device or _wifi_device_macos()
    if not device:
        raise SystemExit("Could not find the macOS Wi-Fi device name.")

    subprocess.run(
        ["networksetup", "-setairportnetwork", device, args.ssid, args.password],
        check=True,
    )
    print("Connected %s to %s" % (device, args.ssid))


def command_direct_drive(args):
    def run(cli):
        cli.drive_wheels(
            lwheel_speed=args.left,
            rwheel_speed=args.right,
            duration=args.duration,
        )
        if args.duration:
            time.sleep(args.duration)
            cli.stop_all_motors()

    _with_client(run)


def command_direct_forward(args):
    def run(cli):
        cli.drive_wheels(args.speed, args.speed, duration=args.duration)
        time.sleep(args.duration)
        cli.stop_all_motors()

    _with_client(run)


def command_direct_turn(args):
    def run(cli):
        direction = 1 if args.degrees >= 0 else -1
        duration = abs(args.degrees) / max(args.rate, 1.0)
        cli.drive_wheels(
            lwheel_speed=direction * args.speed,
            rwheel_speed=-direction * args.speed,
            duration=duration,
        )
        time.sleep(duration)
        cli.stop_all_motors()

    _with_client(run)


def command_direct_head(args):
    radians = math.radians(args.degrees)
    _with_client(lambda cli: cli.set_head_angle(radians))


def command_direct_lift(args):
    _with_client(lambda cli: cli.set_lift_height(args.height))


def command_direct_lights(args):
    light = _direct_light(args.color)
    _with_client(lambda cli: cli.set_all_backpack_lights(light))


def command_direct_anim(args):
    _with_client(lambda cli: cli.play_anim(args.name))


def command_direct_stop(_args):
    _with_client(lambda cli: cli.stop_all_motors())


def add_direct_parser(subparsers: argparse._SubParsersAction):
    direct = subparsers.add_parser(
        "direct",
        help="Control Cozmo directly over Wi-Fi without the phone app.",
    )
    direct_sub = direct.add_subparsers(dest="direct_command", required=True)

    doctor = direct_sub.add_parser("doctor", help="Check direct-mode dependencies.")
    doctor.set_defaults(func=command_direct_doctor)

    wifi = direct_sub.add_parser("wifi", help="Join Cozmo's Wi-Fi on macOS.")
    wifi.add_argument("--ssid", required=True, help="Cozmo Wi-Fi network name.")
    wifi.add_argument("--password", required=True, help="Cozmo Wi-Fi password.")
    wifi.add_argument("--device", help="macOS Wi-Fi device, such as en0.")
    wifi.set_defaults(func=command_direct_wifi)

    drive = direct_sub.add_parser("drive", help="Drive wheels directly.")
    drive.add_argument("--left", type=float, default=50)
    drive.add_argument("--right", type=float, default=50)
    drive.add_argument("--duration", type=float, default=1.0)
    drive.set_defaults(func=command_direct_drive)

    forward = direct_sub.add_parser("forward", help="Drive forward for a duration.")
    forward.add_argument("--speed", type=float, default=50)
    forward.add_argument("--duration", type=float, default=1.0)
    forward.set_defaults(func=command_direct_forward)

    turn = direct_sub.add_parser("turn", help="Turn by driving wheels opposite ways.")
    turn.add_argument("--degrees", type=float, default=90)
    turn.add_argument("--speed", type=float, default=35)
    turn.add_argument("--rate", type=float, default=120, help="Approximate degrees per second.")
    turn.set_defaults(func=command_direct_turn)

    head = direct_sub.add_parser("head", help="Move Cozmo's head.")
    head.add_argument("--degrees", type=float, default=20)
    head.set_defaults(func=command_direct_head)

    lift = direct_sub.add_parser("lift", help="Move Cozmo's lift.")
    lift.add_argument("--height", type=float, default=1.0)
    lift.set_defaults(func=command_direct_lift)

    lights = direct_sub.add_parser("lights", help="Set backpack lights.")
    lights.add_argument("color", choices=["off", "red", "green", "blue", "white"])
    lights.set_defaults(func=command_direct_lights)

    anim = direct_sub.add_parser("anim", help="Play an animation by name.")
    anim.add_argument("name", help="Animation name known to PyCozmo.")
    anim.set_defaults(func=command_direct_anim)

    stop = direct_sub.add_parser("stop", help="Stop all motors.")
    stop.set_defaults(func=command_direct_stop)
