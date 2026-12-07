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


def fs_XXL(client_config):
    """ see tests/simulator/01_create_fs.png for details of file hierarchy """
    _10_bytes  = "0020"
    _640_bytes = "0280"
    # size_256B = "0100"
    # size_127B = "007F"
    # size_32KB = "7FFF"

    with create_client(**client_config) as client:

        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")
        
        # level 0
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3F01",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F01"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3F02",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF",),
            0x90, 0x00, "Create EF 3F02"
        )

        # level 1
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="1100",
            lcs=LCS.INITIALIZED,sec_attr="6FFFFFFFFFFFFF",sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1100" # level 1, folder ID 1
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1101",
            size=_10_bytes, lcs=LCS.INITIALIZED,sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1100/1101"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1102",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1100/1102"
        )
        
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3F00"), 0x90, 0x00, "Select MF")
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="1200",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200" # level 1, folder ID 2
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1201",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/1201"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1202",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/1202"
        )

        # level 2
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="2100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="2101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/2101"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="2102",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/2102"
        )

        # level 3
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/3101"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3102",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/3102"
        )
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100"), 0x90, 0x00, "Select 3F00/1200/2100")
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3200",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3200"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3201",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3200/3201"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3202",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3200/3202"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3203",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3200/3203"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3204",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3200/3204"
        )
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100"), 0x90, 0x00, "Select 3F00/1200/2100")
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3300",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3300"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3301",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3300/3301"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3302",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3300/3302"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3303",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3300/3303"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3304",
            size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3300/3304"
        )

        for i in range(4, 15):
            df_name = f"{i:01x}100"
            ef_name = f"{i:01x}101"
            
            client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid=df_name,
                lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
                0x90, 0x00, f"Create DF ./{df_name}"
            )
            client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid=ef_name,
                size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
                0x90, 0x00, f"Create EF ./{ef_name}"
            )

        # level F: creating 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F1** EF files
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="F100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100"
        )

        for file_id in range(1, 21):
            ef_name = f"F1{file_id:02x}"

            client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid=ef_name,
                size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
                0x90, 0x00, f"Create EF ./{ef_name}"
            )


def main():
    # client_config = {"protocol": "uart", "port": "/dev/ttyUSB0", "baudrate": 9600}
    client_config = {"protocol": "udp", "host": "127.0.0.1", "port": 8485}

    fs_XXL(client_config)
    
main()