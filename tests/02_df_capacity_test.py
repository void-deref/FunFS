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


def fs_flat_at_MF_level(client_config, files_max:int):
    """
    To pass thorugh this unit test the simulator must be compiled with the following settings:
    PAGE_SIZE            = 32
    PAGES_TOTAL          = 64
    DF_CHILDREN_LIST_LEN = 10
    """
    _10_bytes  = "0004"

    with create_client(**client_config) as client:
        # Create MF
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )
        sw1 = 0x90
        sw2 = 0x00
        for file_id in range(1, files_max):
            ef_name = f"3F{file_id:02x}"

            if ef_name == "3F09":
                sw1 = 0x65
                sw2 = 0x82

            client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid=ef_name,
                size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
                sw1, sw2, f"Create EF {ef_name}"
            )

def main():
    # client_config = {"protocol": "uart", "port": "COM3", "baudrate": 115200}
    client_config = {"protocol": "udp", "host": "127.0.0.1", "port": 8485}

    fs_flat_at_MF_level(client_config, 10)
    
main()