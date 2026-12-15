from base_client import BaseClass
from udp_client import UDPClient
from uart_client import UARTClient

TEST_UART = False
if TEST_UART:
    client_config = {"port": "COM3", "baudrate": 115200, "timeout": 40.0}
else: # UDP
    client_config = {"host": "127.0.0.1", "port": 8485, "timeout": 180.0}

def create_client() -> BaseClass:
    client_cls = UARTClient if TEST_UART else UDPClient
    return client_cls(**client_config)