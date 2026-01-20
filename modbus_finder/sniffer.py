import serial
import time
import logging
from pymodbus.framer.rtu_framer import ModbusRtuFramer
from pymodbus.factory import ClientDecoder

class ModbusSniffer:
    def __init__(self, port, baudrate=9600, parity='N', stopbits=1, bytesize=8):
        self.port = port
        self.baudrate = baudrate
        self.parity = parity
        self.stopbits = stopbits
        self.bytesize = bytesize
        self.framer = ModbusRtuFramer(ClientDecoder())

    def sniff(self, timeout=None):
        """
        Listen to the serial port and extract Modbus RTU frames.
        """
        try:
            ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                parity=self.parity,
                stopbits=self.stopbits,
                bytesize=self.bytesize,
                timeout=0.1
            )
        except serial.SerialException as e:
            logging.error(f"Failed to open serial port: {e}")
            return

        logging.info(f"Sniffing on {self.port}...")
        start_time = time.time()

        buffer = b''
        try:
            while True:
                if timeout and (time.time() - start_time) > timeout:
                    break

                data = ser.read(1024)
                if data:
                    buffer += data
                    # Use framer to find frames in the buffer
                    # This is a bit tricky since we are just sniffing
                    # We can use the framer's processIncomingPacket if we simulate being a client/server
                    # Or we can manually look for frames.
                    # Pymodbus framer is designed to be used in a stream.

                    # A better way with pymodbus framer:
                    # The framer expects a callback or to be polled.
                    # We can try to use decode_data

                    while len(buffer) > 0:
                        # Modbus RTU frames have a minimum size (SlaveID, FC, CRC = 1+1+2 = 4)
                        # But realistically it depends on the function code.
                        # We'll let the framer handle it.

                        # Framer.addToFrame appends to internal buffer
                        self.framer.addToFrame(buffer)
                        buffer = b''

                        # checkFrame checks if there is a complete frame
                        if self.framer.checkFrame():
                            # Extract the frame
                            frame = self.framer.getFrame()
                            self.process_frame(frame)
                            self.framer.advanceFrame()
                        else:
                            # If no frame, we might need more data or the buffer is junk
                            # But if the buffer gets too long, we might need to purge.
                            break

                time.sleep(0.01)
        except KeyboardInterrupt:
            logging.info("Sniffing stopped by user.")
        finally:
            ser.close()

    def process_frame(self, frame):
        # Frame includes SlaveID, PDU, but not CRC usually in getFrame()?
        # Actually pymodbus framer behavior:
        # getFrame() returns the PDU (Function Code + Data)
        # To get Slave ID, we might need to look at what's in the framer

        # In ModbusRtuFramer, the frame being processed is in self.framer._buffer
        # The Slave ID is the first byte.

        raw_frame = self.framer.getRawFrame()
        if len(raw_frame) < 4:
            return

        slave_id = raw_frame[0]
        func_code = raw_frame[1]

        # Basic parsing of common function codes
        # 01-04: Read requests/responses
        # 05, 06, 15, 16: Write requests/responses

        info = f"Slave: {slave_id}, FC: {func_code}"

        if func_code in [1, 2, 3, 4]:
            # If it's a request, it has start address and count
            # If it's a response, it has byte count and data
            # Distinguishing request from response in sniffing is hard without context
            # But usually request is SlaveID, FC, AddrHigh, AddrLow, CountHigh, CountLow, CRCH, CRCL (8 bytes)
            if len(raw_frame) == 8:
                addr = (raw_frame[2] << 8) | raw_frame[3]
                count = (raw_frame[4] << 8) | raw_frame[5]
                info += f", ADDR: {addr}, COUNT: {count} (Request)"
            else:
                info += " (Response or other)"

        logging.info(f"Captured: {info}")
        print(f"Captured: {info}")
