import logging
from pymodbus.client import ModbusSerialClient
from pymodbus.payload import BinaryPayloadDecoder
from pymodbus.constants import Endian

def get_serial_client(port, baudrate=9600, parity='N', stopbits=1, bytesize=8, timeout=1):
    return ModbusSerialClient(
        port=port,
        baudrate=baudrate,
        parity=parity,
        stopbits=stopbits,
        bytesize=bytesize,
        timeout=timeout
    )

def decode_registers(registers, byteorder=Endian.Big, wordorder=Endian.Big):
    if not registers:
        return {}

    results = {}
    try:
        # We try to decode into common types
        # Note: These consume the registers from the decoder.

        decoder = BinaryPayloadDecoder.fromRegisters(registers, byteorder=byteorder, wordorder=wordorder)
        results['uint16'] = decoder.decode_16bit_uint()

        decoder = BinaryPayloadDecoder.fromRegisters(registers, byteorder=byteorder, wordorder=wordorder)
        results['int16'] = decoder.decode_16bit_int()

        if len(registers) >= 2:
            decoder = BinaryPayloadDecoder.fromRegisters(registers, byteorder=byteorder, wordorder=wordorder)
            results['uint32'] = decoder.decode_32bit_uint()
            decoder = BinaryPayloadDecoder.fromRegisters(registers, byteorder=byteorder, wordorder=wordorder)
            results['int32'] = decoder.decode_32bit_int()
            decoder = BinaryPayloadDecoder.fromRegisters(registers, byteorder=byteorder, wordorder=wordorder)
            results['float32'] = decoder.decode_32bit_float()

        if len(registers) >= 4:
            decoder = BinaryPayloadDecoder.fromRegisters(registers, byteorder=byteorder, wordorder=wordorder)
            results['uint64'] = decoder.decode_64bit_uint()
            decoder = BinaryPayloadDecoder.fromRegisters(registers, byteorder=byteorder, wordorder=wordorder)
            results['int64'] = decoder.decode_64bit_int()
            decoder = BinaryPayloadDecoder.fromRegisters(registers, byteorder=byteorder, wordorder=wordorder)
            results['float64'] = decoder.decode_64bit_float()

    except Exception as e:
        logging.debug(f"Decoding error: {e}")

    return results
