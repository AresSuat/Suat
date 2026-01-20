# Modbus Finder

An open-source tool to discover Modbus devices and addresses on serial connections (RS485, RS422, etc.).

## Features

- **Slave Discovery**: Scans a serial line for active Modbus Slave IDs.
- **Register Scanning**: Identifies valid register addresses for Coils, Discrete Inputs, Holding Registers, and Input Registers.
- **Data Sniffing**: Monitors serial traffic and extracts Modbus RTU frames to see which addresses are being accessed in real-time.
- **Data Interpretation**: Decodes register values into common data types (Int16/32/64, UInt16/32/64, Float32/64).

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Scan for devices and registers
To find all active slaves and their registers on a serial port:
```bash
python3 -m modbus_finder.main scan --port /dev/ttyUSB0 --baudrate 9600
```

### Sniff Modbus traffic
To listen to ongoing communication and see what addresses are being used:
```bash
python3 -m modbus_finder.main sniff --port /dev/ttyUSB0 --baudrate 9600
```

### Read and Decode a specific address
```bash
python3 -m modbus_finder.main read --port /dev/ttyUSB0 --slave 1 --addr 100 --count 2 --type holding
```

## Development

This project is designed to be easily extensible. Feel free to add more decoders in `utils.py` or enhance the sniffing logic in `sniffer.py`.

### Running Tests
```bash
python3 -m unittest discover tests
```

## License
Open Source (BSD-3-Clause)
