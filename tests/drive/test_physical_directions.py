"""Simple physical test of all drive directions."""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from subsystems.drive.drive_control import Drive


DURATION = 2


drive = Drive()

try:
    print("Moving forward")
    drive.drive_forward()
    time.sleep(DURATION)

    print("Stopping")
    drive.stop()

    print("Moving backward")
    drive.drive_backward()
    time.sleep(DURATION)

    print("Stopping")
    drive.stop()

    print("Moving left")
    drive.drive_left()
    time.sleep(DURATION)

    print("Stopping")
    drive.stop()

    print("Moving right")
    drive.drive_right()
    time.sleep(DURATION)

    print("Stopping")
    drive.stop()

    print("Turning left")
    drive.turn_left()
    time.sleep(DURATION)

    print("Stopping")
    drive.stop()

    print("Turning right")
    drive.turn_right()
    time.sleep(DURATION)

    print("Stopping")
    drive.stop()
finally:
    drive.stop()
    drive.close()
