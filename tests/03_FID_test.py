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


def test_create_EFs(client:BaseClass, files_max:int, sw1:int, sw2:int):
    """
    Create 20 EFs under MF
    """
    for file_id in range(1, files_max):
        ef_name = f"3F{file_id:02x}"

        client.apdu_plain(
            CMD_CREATE(desc=FileType.EF, fid=ef_name,
            size="0004", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            sw1, sw2, f"Create EF {ef_name}"
        )


def main():
    client_config = {"protocol": "uart", "port": "COM3", "baudrate": 115200, "timeout":5.0}
    # client_config = {"protocol": "udp", "host": "127.0.0.1", "port": 8485}

    with create_client(**client_config) as client:

        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")
        
        # Create MF
        client.apdu_plain(
            CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )
        test_create_EFs(client, 20, 0x90, 0x00)
        test_create_EFs(client, 20, 0x6A, 0x8A)

main()