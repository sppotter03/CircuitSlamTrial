"""Mecanum-drive control for the MasterPi expansion board."""
# Potter is editing this from RPi
# In class right now, hope it goes well

class Wheel:
    """One motor-controlled wheel in the Mecanum chassis."""

    def __init__(self, bus, i2c_address, message_factory, register, direction_mul):
        self.bus = bus
        self.i2c_address = i2c_address
        self.message_factory = message_factory
        self.register = register
        self.direction_mul = direction_mul
        self.speed = 0

    def drive(self, direction):
        if direction not in (-1, 0, 1):
            raise ValueError("Wheel direction must be -1, 0, or 1")

        self.speed = 0 if direction == 0 else 100
        motor_speed = direction * self.direction_mul * self.speed
        speed_byte = motor_speed.to_bytes(1, byteorder="little", signed=True)[0]
        message = self.message_factory(self.i2c_address, [self.register, speed_byte])
        self.bus.i2c_rdwr(message)


class Drive:
    """Four-wheel Mecanum chassis controller."""

    I2C_ADDRESS = 0x7A
    BUS_NUMBER = 1

    def __init__(self, bus=None, bus_number=None, i2c_address=None, message_factory=None):
        self.bus_number = self.BUS_NUMBER if bus_number is None else bus_number
        self.i2c_address = self.I2C_ADDRESS if i2c_address is None else i2c_address
        self._owns_bus = bus is None

        if bus is None:
            try:
                from smbus2 import SMBus
            except ImportError as exc:
                raise RuntimeError("The smbus2 package is required for physical drive control") from exc
            bus = SMBus(self.bus_number)

        if message_factory is None:
            try:
                from smbus2 import i2c_msg
                message_factory = i2c_msg.write
            except ImportError as exc:
                if self._owns_bus:
                    bus.close()
                raise RuntimeError("The smbus2 package is required for physical drive control") from exc

        self.bus = bus
        self.message_factory = message_factory

        self.fl_wheel = Wheel(bus, self.i2c_address, message_factory, 0x1F, -1)
        self.fr_wheel = Wheel(bus, self.i2c_address, message_factory, 0x20, 1)
        self.bl_wheel = Wheel(bus, self.i2c_address, message_factory, 0x21, -1)
        self.br_wheel = Wheel(bus, self.i2c_address, message_factory, 0x22, 1)

    def stop(self):
        for wheel in (self.fl_wheel, self.fr_wheel, self.bl_wheel, self.br_wheel):
            wheel.drive(0)

    def drive_forward(self):
        self.fl_wheel.drive(1)
        self.fr_wheel.drive(1)
        self.bl_wheel.drive(1)
        self.br_wheel.drive(1)

    def drive_backward(self):
        self.fl_wheel.drive(-1)
        self.fr_wheel.drive(-1)
        self.bl_wheel.drive(-1)
        self.br_wheel.drive(-1)

    def drive_left(self):
        self.fl_wheel.drive(-1)
        self.fr_wheel.drive(1)
        self.bl_wheel.drive(1)
        self.br_wheel.drive(-1)

    def drive_right(self):
        self.fl_wheel.drive(1)
        self.fr_wheel.drive(-1)
        self.bl_wheel.drive(-1)
        self.br_wheel.drive(1)

    def turn_left(self):
        self.fl_wheel.drive(-1)
        self.fr_wheel.drive(1)
        self.bl_wheel.drive(-1)
        self.br_wheel.drive(1)

    def turn_right(self):
        self.fl_wheel.drive(1)
        self.fr_wheel.drive(-1)
        self.bl_wheel.drive(1)
        self.br_wheel.drive(-1)

    def close(self):
        if self._owns_bus:
            self.bus.close()
