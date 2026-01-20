import click
import logging
import sys
from modbus_finder.utils import get_serial_client, decode_registers
from modbus_finder.scanner import ModbusScanner
from modbus_finder.sniffer import ModbusSniffer

@click.group()
@click.option('--debug', is_flag=True, help='Enable debug logging')
def cli(debug):
    level = logging.DEBUG if debug else logging.INFO
    logging.basicConfig(level=level, format='%(levelname)s: %(message)s')

@cli.command()
@click.option('--port', required=True, help='Serial port (e.g. /dev/ttyUSB0 or COM1)')
@click.option('--baudrate', default=9600, help='Baud rate')
@click.option('--slave', type=int, help='Slave ID to scan registers on. If not provided, scans for slaves first.')
@click.option('--max-addr', default=100, help='Maximum address to scan')
def scan(port, baudrate, slave, max_addr):
    """Scan for Modbus devices and registers."""
    client = get_serial_client(port, baudrate)
    if not client.connect():
        click.echo(f"Could not connect to {port}")
        return

    scanner = ModbusScanner(client)

    if slave is None:
        click.echo("Scanning for active slaves...")
        slaves = scanner.scan_slaves()
        if not slaves:
            click.echo("No active slaves found.")
            client.close()
            return
        click.echo(f"Active slaves: {slaves}")
        slave = slaves[0]
        click.echo(f"Proceeding to scan registers on slave {slave}")

    results = scanner.scan_all(slave, max_addr=max_addr)
    for reg_type, addresses in results.items():
        if addresses:
            click.echo(f"{reg_type.capitalize()} addresses: {addresses}")
        else:
            click.echo(f"No {reg_type} addresses found up to {max_addr}")

    client.close()

@cli.command()
@click.option('--port', required=True, help='Serial port')
@click.option('--baudrate', default=9600, help='Baud rate')
@click.option('--timeout', type=int, help='Sniffing timeout in seconds')
def sniff(port, baudrate, timeout):
    """Sniff Modbus RTU traffic on a serial port."""
    sniffer = ModbusSniffer(port, baudrate)
    sniffer.sniff(timeout=timeout)

@cli.command()
@click.option('--port', required=True, help='Serial port')
@click.option('--baudrate', default=9600, help='Baud rate')
@click.option('--slave', required=True, type=int, help='Slave ID')
@click.option('--addr', required=True, type=int, help='Register address')
@click.option('--count', default=2, help='Number of registers to read')
@click.option('--type', 'reg_type', default='holding', type=click.Choice(['holding', 'input']), help='Register type')
def read(port, baudrate, slave, addr, count, reg_type):
    """Read and decode Modbus registers."""
    client = get_serial_client(port, baudrate)
    if not client.connect():
        click.echo(f"Could not connect to {port}")
        return

    if reg_type == 'holding':
        result = client.read_holding_registers(addr, count, slave=slave)
    else:
        result = client.read_input_registers(addr, count, slave=slave)

    if result.isError():
        click.echo(f"Error reading registers: {result}")
    else:
        registers = result.registers
        click.echo(f"Raw registers: {registers}")
        decoded = decode_registers(registers)
        click.echo("Decoded values:")
        for dtype, value in decoded.items():
            click.echo(f"  {dtype}: {value}")

    client.close()

if __name__ == '__main__':
    cli()
