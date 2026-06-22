from __future__ import annotations

import argparse
import runpy
import sys
from pathlib import Path

from .direct import add_direct_parser


def _import_cozmo():
    try:
        import cozmo
    except Exception as exc:  # pragma: no cover - intentionally user-facing
        raise SystemExit(
            "Could not import the patched Cozmo SDK. Run ./start.sh from the "
            "project folder, then try again.\n\nOriginal error: %s" % exc
        )
    return cozmo


def _wait(action, timeout: float = 15):
    return action.wait_for_completed(timeout=timeout)


def _parse_color(value: str):
    cozmo = _import_cozmo()
    colors = {
        "off": cozmo.lights.off_light,
        "red": cozmo.lights.red_light,
        "green": cozmo.lights.green_light,
        "blue": cozmo.lights.blue_light,
        "white": cozmo.lights.white_light,
    }
    if value not in colors:
        raise SystemExit("Color must be one of: %s" % ", ".join(sorted(colors)))
    return colors[value]


def command_doctor(_args):
    cozmo = _import_cozmo()
    import cozmoclad

    print("ozrvv Cozmo SDK Patch")
    print("---------------------")
    print("Python: %s" % sys.version.split()[0])
    print("cozmo: %s" % getattr(cozmo, "__version__", "unknown"))
    print("cozmoclad: %s" % getattr(cozmoclad, "__version__", "unknown"))
    print("cozmoclad build: %s" % getattr(cozmoclad, "__build_version__", "unknown"))
    print("SDK import: ok")


def command_run(args):
    script = Path(args.script).expanduser()
    if not script.exists():
        raise SystemExit("Script not found: %s" % script)

    sys.argv = [str(script), *args.script_args]
    runpy.run_path(str(script), run_name="__main__")


def command_say(args):
    cozmo = _import_cozmo()

    def run(robot):
        _wait(robot.say_text(args.text), timeout=args.timeout)

    cozmo.run_program(run)


def command_drive(args):
    cozmo = _import_cozmo()

    def run(robot):
        distance = cozmo.util.distance_mm(args.distance)
        speed = cozmo.util.speed_mmps(args.speed)
        _wait(robot.drive_straight(distance, speed), timeout=args.timeout)

    cozmo.run_program(run)


def command_turn(args):
    cozmo = _import_cozmo()

    def run(robot):
        _wait(robot.turn_in_place(cozmo.util.degrees(args.degrees)), timeout=args.timeout)

    cozmo.run_program(run)


def command_lift(args):
    cozmo = _import_cozmo()

    def run(robot):
        _wait(robot.set_lift_height(args.height), timeout=args.timeout)

    cozmo.run_program(run)


def command_head(args):
    cozmo = _import_cozmo()

    def run(robot):
        _wait(robot.set_head_angle(cozmo.util.degrees(args.degrees)), timeout=args.timeout)

    cozmo.run_program(run)


def command_lights(args):
    cozmo = _import_cozmo()

    def run(robot):
        light = _parse_color(args.color)
        robot.set_all_backpack_lights(light)

    cozmo.run_program(run)


def command_anim(args):
    cozmo = _import_cozmo()

    def run(robot):
        trigger = getattr(cozmo.anim.Triggers, args.trigger, None)
        if trigger is None:
            raise SystemExit("Unknown animation trigger: %s" % args.trigger)
        _wait(robot.play_anim_trigger(trigger), timeout=args.timeout)

    cozmo.run_program(run)


def build_parser():
    parser = argparse.ArgumentParser(
        prog="ozcozmo",
        description="Run Cozmo SDK commands through ozrvv's compatibility patch.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    doctor = subparsers.add_parser("doctor", help="Check the patched SDK install.")
    doctor.set_defaults(func=command_doctor)

    run_cmd = subparsers.add_parser("run", help="Run any Python SDK script.")
    run_cmd.add_argument("script", help="Path to a Python script.")
    run_cmd.add_argument("script_args", nargs=argparse.REMAINDER)
    run_cmd.set_defaults(func=command_run)

    say = subparsers.add_parser("say", help="Make Cozmo say text.")
    say.add_argument("text")
    say.add_argument("--timeout", type=float, default=15)
    say.set_defaults(func=command_say)

    drive = subparsers.add_parser("drive", help="Drive straight by millimeters.")
    drive.add_argument("--distance", type=float, default=100)
    drive.add_argument("--speed", type=float, default=50)
    drive.add_argument("--timeout", type=float, default=15)
    drive.set_defaults(func=command_drive)

    turn = subparsers.add_parser("turn", help="Turn in place by degrees.")
    turn.add_argument("--degrees", type=float, default=90)
    turn.add_argument("--timeout", type=float, default=15)
    turn.set_defaults(func=command_turn)

    lift = subparsers.add_parser("lift", help="Move Cozmo's lift.")
    lift.add_argument("--height", type=float, default=1.0)
    lift.add_argument("--timeout", type=float, default=15)
    lift.set_defaults(func=command_lift)

    head = subparsers.add_parser("head", help="Move Cozmo's head.")
    head.add_argument("--degrees", type=float, default=20)
    head.add_argument("--timeout", type=float, default=15)
    head.set_defaults(func=command_head)

    lights = subparsers.add_parser("lights", help="Set backpack lights.")
    lights.add_argument("color", choices=["off", "red", "green", "blue", "white"])
    lights.set_defaults(func=command_lights)

    anim = subparsers.add_parser("anim", help="Play an animation trigger.")
    anim.add_argument("trigger", help="Example: CodeLabHappy")
    anim.add_argument("--timeout", type=float, default=20)
    anim.set_defaults(func=command_anim)

    add_direct_parser(subparsers)

    return parser


def main(argv: list[str] | None = None):
    parser = build_parser()
    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
