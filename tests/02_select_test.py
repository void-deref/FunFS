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


def select_fs_XXL(client:BaseClass):
    """ see tests/simulator/01_create_fs.png for details of file hierarchy """
    _10_bytes  = "0020"
    _640_bytes = "0280"
    # size_256B = "0100"
    # size_127B = "007F"
    # size_32KB = "7FFF"

    # level 0
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3F00"), 0x90, 0x00, "Select MF")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3F01"), 0x90, 0x00, "Select 3F01")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3F02"), 0x90, 0x00, "Select 3F02")

    # level 1
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "1100"), 0x90, 0x00, "Select DF 1100")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "1101"), 0x90, 0x00, "Select DF 1101")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "1102"), 0x90, 0x00, "Select DF 1102")
    
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200"), 0x90, 0x00, "Select 1200")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "1201"), 0x90, 0x00, "Select 1201")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "1202"), 0x90, 0x00, "Select 1202")

    # level 2
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100"), 0x90, 0x00, "Select 2100")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "2101"), 0x90, 0x00, "Select 2101")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "2102"), 0x90, 0x00, "Select 2102")

    # level 3
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3100"), 0x90, 0x00, "Select 3100")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3101"), 0x90, 0x00, "Select 3101")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3102"), 0x90, 0x00, "Select 3102")
    
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3200"), 0x90, 0x00, "Select 3200")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3201"), 0x90, 0x00, "Select 3201")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3202"), 0x90, 0x00, "Select 3202")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3203"), 0x90, 0x00, "Select 3203")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3204"), 0x90, 0x00, "Select 3204")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300"), 0x90, 0x00, "Select 3300")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3301"), 0x90, 0x00, "Select 3301")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3302"), 0x90, 0x00, "Select 3302")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3303"), 0x90, 0x00, "Select 3303")
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3304"), 0x90, 0x00, "Select 3304")

    df_name = ""
    # levels 4 - 14
    for i in range(4, 15):
        df_name += f" {i:01x}100"
        ef_name = f"{i:01x}101"
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, f"3F00 1200 2100 3300 {df_name}"), 0x90, 0x00, f"DF 3F00 1200 2100 3300{df_name}")
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, f"{ef_name}"), 0x90, 0x00, f"Select EF {ef_name}")

    # level 15: creating 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F1** EF files
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100 9100 A100 B100 C100 D100 E100 F100"), 0x90, 0x00, "Select DF F100")
    for file_id in range(1, 21):
        ef_name = f"F1{file_id:02x}"
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, f"{ef_name}"), 0x90, 0x00, f"Select EF {ef_name}")


def main():
    client_config = {"protocol": "uart", "port": "COM3", "baudrate": 115200, "timeout":5.0}
    # client_config = {"protocol": "udp", "host": "127.0.0.1", "port": 8485}

    with create_client(**client_config) as client:
        select_fs_XXL(client)
    
main()