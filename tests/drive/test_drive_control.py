import unittest

from subsystems.drive.drive_control import Drive, Wheel


class FakeBus:
    def __init__(self):
        self.messages = []

    def i2c_rdwr(self, message):
        self.messages.append(message)

    def close(self):
        pass


class FakeMessage:
    def __init__(self):
        self.calls = []

    def write(self, address, payload):
        self.calls.append((address, payload))
        return tuple(self.calls[-1])


class WheelTests(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus()
        self.message = FakeMessage()

    def test_wheel_applies_direction_multiplier(self):
        wheel = Wheel(self.bus, 0x7A, self.message.write, 0x1F, -1)
        wheel.drive(1)
        self.assertEqual(100, wheel.speed)
        self.assertEqual((0x7A, [0x1F, 156]), self.message.calls[0])

    def test_wheel_rejects_invalid_direction(self):
        wheel = Wheel(self.bus, 0x7A, self.message.write, 0x20, 1)
        with self.assertRaises(ValueError):
            wheel.drive(50)


class DriveTests(unittest.TestCase):
    def setUp(self):
        self.bus = FakeBus()
        self.message = FakeMessage()
        self.drive = Drive(
            bus=self.bus,
            i2c_address=0x7A,
            message_factory=self.message.write,
        )

    def assert_motor_speeds(self, expected):
        actual = {payload[0]: payload[1] for _, payload in self.message.calls}
        decoded = {
            register: (byte - 256 if byte >= 128 else byte)
            for register, byte in actual.items()
        }
        self.assertEqual(expected, decoded)

    def test_wheel_registers(self):
        self.assertEqual(0x1F, self.drive.fl_wheel.register)
        self.assertEqual(0x20, self.drive.fr_wheel.register)
        self.assertEqual(0x21, self.drive.bl_wheel.register)
        self.assertEqual(0x22, self.drive.br_wheel.register)

    def test_drive_forward(self):
        self.drive.drive_forward()
        self.assert_motor_speeds({0x1F: -100, 0x20: 100, 0x21: -100, 0x22: 100})

    def test_drive_backward(self):
        self.drive.drive_backward()
        self.assert_motor_speeds({0x1F: 100, 0x20: -100, 0x21: 100, 0x22: -100})

    def test_drive_left(self):
        self.drive.drive_left()
        self.assert_motor_speeds({0x1F: 100, 0x20: 100, 0x21: -100, 0x22: -100})

    def test_drive_right(self):
        self.drive.drive_right()
        self.assert_motor_speeds({0x1F: -100, 0x20: -100, 0x21: 100, 0x22: 100})

    def test_turn_left(self):
        self.drive.turn_left()
        self.assert_motor_speeds({0x1F: 100, 0x20: 100, 0x21: 100, 0x22: 100})

    def test_turn_right(self):
        self.drive.turn_right()
        self.assert_motor_speeds({0x1F: -100, 0x20: -100, 0x21: -100, 0x22: -100})

    def test_stop_sends_zero_to_all_wheels(self):
        self.drive.stop()
        self.assert_motor_speeds({0x1F: 0, 0x20: 0, 0x21: 0, 0x22: 0})

    def test_each_command_uses_two_byte_payload(self):
        self.drive.drive_forward()
        for address, payload in self.message.calls:
            self.assertEqual(0x7A, address)
            self.assertEqual(2, len(payload))


if __name__ == "__main__":
    unittest.main()
