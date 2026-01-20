import unittest
from unittest.mock import MagicMock, patch
from modbus_finder.scanner import ModbusScanner
from modbus_finder.utils import decode_registers
from pymodbus.constants import Endian

class TestModbusFinder(unittest.TestCase):
    def test_decode_registers(self):
        # 12345 in 16-bit uint is [12345]
        regs = [12345]
        decoded = decode_registers(regs)
        self.assertEqual(decoded['uint16'], 12345)
        self.assertEqual(decoded['int16'], 12345)

        # 32-bit float: 1.0 is 0x3F800000 -> [16256, 0] in BIG ENDIAN
        regs = [0x3F80, 0x0000]
        decoded = decode_registers(regs)
        self.assertAlmostEqual(decoded['float32'], 1.0)

    def test_scanner_is_slave_active(self):
        mock_client = MagicMock()
        # Mock successful response
        mock_client.read_holding_registers.return_value.isError.return_value = False

        scanner = ModbusScanner(mock_client)
        self.assertTrue(scanner.is_slave_active(1))

        # Mock error response
        mock_client.read_holding_registers.return_value.isError.return_value = True
        mock_client.read_input_registers.return_value.isError.return_value = True
        self.assertFalse(scanner.is_slave_active(1))

if __name__ == '__main__':
    unittest.main()
