import logging
from pymodbus.exceptions import ModbusException

class ModbusScanner:
    def __init__(self, client):
        self.client = client

    def scan_slaves(self, start_id=1, end_id=247):
        active_slaves = []
        for slave_id in range(start_id, end_id + 1):
            if self.is_slave_active(slave_id):
                active_slaves.append(slave_id)
                logging.info(f"Found active slave: {slave_id}")
        return active_slaves

    def is_slave_active(self, slave_id):
        try:
            # Try reading holding register 0
            result = self.client.read_holding_registers(address=0, count=1, slave=slave_id)
            if not result.isError():
                return True
            # Also try reading input register 0 if holding fails
            result = self.client.read_input_registers(address=0, count=1, slave=slave_id)
            if not result.isError():
                return True
        except ModbusException:
            pass
        return False

    def scan_registers(self, slave_id, reg_type, start_addr=0, end_addr=1000, step=1):
        """
        Scan a range of registers of a specific type.
        reg_type: 'holding', 'input', 'coil', 'discrete'
        """
        valid_addresses = []

        # Mapping type to pymodbus method
        methods = {
            'holding': self.client.read_holding_registers,
            'input': self.client.read_input_registers,
            'coil': self.client.read_coils,
            'discrete': self.client.read_discrete_inputs
        }

        read_method = methods.get(reg_type)
        if not read_method:
            raise ValueError(f"Unknown register type: {reg_type}")

        for addr in range(start_addr, end_addr + 1, step):
            try:
                result = read_method(address=addr, count=1, slave=slave_id)
                if not result.isError():
                    valid_addresses.append(addr)
                    logging.info(f"Found active {reg_type} address: {addr} on slave {slave_id}")
            except ModbusException:
                pass
        return valid_addresses

    def scan_all(self, slave_id, max_addr=1000):
        results = {}
        for reg_type in ['holding', 'input', 'coil', 'discrete']:
            logging.info(f"Scanning {reg_type} registers for slave {slave_id}...")
            results[reg_type] = self.scan_registers(slave_id, reg_type, end_addr=max_addr)
        return results
