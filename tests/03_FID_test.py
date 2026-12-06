# import sys
# from pathlib import Path
# sys.path.append(str(Path(__file__).resolve().parents[1]))

from base_client import BaseClass
from udp_client import UDPClient
from uart_client import UARTClient
from iso7816 import *

def create_client(protocol: str, **kwargs) -> BaseClass:
    clients = {
        "uart": UARTClient,
        "udp": UDPClient,
    }
    client_cls = clients.get(protocol.lower())
    if not client_cls:
        raise ValueError(f"Неизвестный протокол: {protocol}")
    return client_cls(**kwargs)



def main():
    files_max = 22
    # client_config = {"protocol": "uart", "port": "COM3", "baudrate": 115200}
    client_config = {"protocol": "udp", "host": "127.0.0.1", "port": 8485}

    with create_client(**client_config) as client:
        # Create MF
        client.apdu_plain(
            CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )

        client.apdu_plain(
            CMD_CREATE(desc=FileType.EF, fid="3F01",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F01"
        )

        client.apdu_plain(
            CMD_CREATE(desc=FileType.EF, fid="3F01",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x6A, 0x80, "Create EF 3F01"
        )

        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")
    
main()