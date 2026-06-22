import argparse

import cozmo


def main(robot: cozmo.robot.Robot, text: str):
    print('Saying "%s"' % text)
    robot.say_text(text).wait_for_completed(timeout=10)
    print("Speech action completed")


parser = argparse.ArgumentParser(
    description="Simple ozrvv Cozmo SDK speech example.")
parser.add_argument(
    "--text",
    default="ozrvv Cozmo SDK is ready.",
    help="Text for Cozmo to say.")
args = parser.parse_args()


cozmo.run_program(lambda robot: main(robot, args.text))
