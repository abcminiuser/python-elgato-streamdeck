#         Python Stream Deck Library
#      Released under the MIT license
#
#   dean [at] fourwalledcubicle [dot] com
#         www.fourwalledcubicle.com
#

import struct

from ..Transport.Transport import TransportError
from .StreamDeck import ControlType, StreamDeck


class StreamDeckPedal(StreamDeck):
    """
    Represents a physically attached StreamDeck Pedal device.
    """

    KEY_COUNT = 3
    KEY_COLS = 3
    KEY_ROWS = 1

    DECK_TYPE = "Stream Deck Pedal"
    DECK_VISUAL = False

    _OUTPUT_REPORT_LENGTH = 1024
    _CMD_SET_SENSITIVITY = 0x0A
    _CMD_SET_LED_COLOR = 0x0B
    # Sensitivity command pedal index: the firmware counts right-to-left, and
    # uses 0x03 for "all pedals".
    _SENSITIVITY_ALL_PEDALS = 0x03

    def _read_control_states(self):
        states = self.device.read(4 + self.KEY_COUNT)
        if states is None:
            return None

        states = states[4:]
        return {ControlType.KEY: [bool(s) for s in states]}

    def _reset_key_stream(self):
        pass

    def _write_command(self, payload: list[int]) -> None:
        report = bytes([0x02, *payload])
        self.device.write(report + bytes(self._OUTPUT_REPORT_LENGTH - len(report)))

    def reset(self):
        pass

    def set_brightness(self, percent):
        pass

    def get_serial_number(self):
        serial = self.device.read_feature(0x06, 32)
        return self._extract_string(serial[2:])

    def get_firmware_version(self):
        version = self.device.read_feature(0x05, 32)
        return self._extract_string(version[6:])

    def set_key_image(self, key, image):
        pass

    def set_touchscreen_image(self, image, x_pos=0, y_pos=0, width=0, height=0):
        pass

    def set_key_color(self, key, r, g, b):
        pass

    def set_screen_image(self, image):
        pass

    def set_led_color(self, r: int, g: int, b: int) -> None:
        """
        Sets the color of the pedal's LED. Setting the color to black (0, 0, 0)
        turns the LED off.

        :param int r: Red value (0-255)
        :param int g: Green value (0-255)
        :param int b: Blue value (0-255)
        """
        r, g, b = (min(max(c, 0), 255) for c in (r, g, b))
        self._write_command([self._CMD_SET_LED_COLOR, r, g, b])

    def set_sensitivity(self, sensitivity: int, pedal: int | None = None) -> None:
        """
        Sets the actuation point of one pedal, or of all pedals.

        .. note:: The first press of the left pedal after power-up resets its
                  actuation point to a default, so set it again after that.

        :param int sensitivity: Actuation point from 0 (most sensitive: a light
                                touch triggers the pedal) to 100 (the pedal
                                must be pressed all the way down).
        :param int pedal: Index of the pedal (0 = left, 1 = middle, 2 = right,
                          the same as the key indexes), or `None` to set all
                          pedals.
        """
        sensitivity = min(max(sensitivity, 0), 100)

        if pedal is None:
            index = self._SENSITIVITY_ALL_PEDALS
        else:
            if min(max(pedal, 0), self.KEY_COUNT - 1) != pedal:
                raise IndexError(f"Invalid pedal index {pedal}.")

            index = self.KEY_COUNT - 1 - pedal

        self._write_command([self._CMD_SET_SENSITIVITY, index, sensitivity])

    def get_sensitivity(self) -> list[int]:
        """
        Retrieves the current actuation point of each pedal.

        :rtype: list(int)
        :return: Actuation point (0-100) of each pedal, in key index order
                 (left, middle, right).
        """
        report = self.device.read_feature(0x08, 32)
        if len(report) < 22 or report[0] != 0x08:
            raise TransportError(f"Unexpected sensitivity report: {report.hex(' ')}")

        # The report holds 16-bit little-endian press thresholds for four
        # sensors, starting at byte 6: right, middle (two sensors), left. Each
        # step of sensitivity is 12 units.
        right_raw, middle_raw, _, left_raw = struct.unpack_from("<4H", report, 6)

        # Byte 5 becomes set on the left pedal's first press after power-up.
        # From then on, the left pedal's threshold is stored inverted.
        if report[5]:
            left = (1550 - left_raw) / 12
        else:
            left = (left_raw - 2750) / 12

        middle = (middle_raw - 2750) / 12
        right = (right_raw - 2750) / 12

        return [round(left), round(middle), round(right)]
