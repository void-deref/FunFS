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
        
        # level 4
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="4100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="4101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/4101"
        )
        
        # level 5
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="5100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="5101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/5101"
        )
        
        # level 6
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="6100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="6101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/6101"
        )
        
        # level 7
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="7100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="7101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/7101"
        )

        # level 8
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="8100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="8101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/8101"
        )

        # level 9
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="9100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/6100/7100/8100/9100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="9101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/9101"
        )

        # level A
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="A100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="A101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/A101"
        )

        # level B
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="B100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="B101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/B101"
        )

        # level C
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="C100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="C101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/C101"
        )
        
        # level D
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="D100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="D101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/D101"
        )

        # level E
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="E100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="E101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/E101"
        )

        # level F: creating 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F1** EF files
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="F100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F101",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F101"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F102",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F102"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F103",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F103"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F104",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F104"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F105",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F105"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F106",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F106"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F107",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F107"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F108",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F108"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F109",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F109"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10A",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F10A"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10B",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F10B"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10C",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F10C"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10D",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F10D"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10E",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F10E"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10F",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F10F"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F110",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F110"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F111",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F111"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F112",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F112"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F113",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F113"
        )
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F114",
            size=_10_bytes,lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF ./F114"
        )


def fs_flat_one_level_depth(client_config, folder_max:int, files_max:int):
    """
    one level nesting
    """
    _10_bytes  = "0004"

    with create_client(**client_config) as client:
        # Create MF
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )

        # iterably create a flat hierarchy
        for folder_id in range(1, folder_max):
            df_name = f"{folder_id:04x}"

            # create a folder
            client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid=df_name,
                lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
                0x90, 0x00, f"Create DF {df_name}"
            )

            for file_id in range(1, files_max):
                ef_name = f"{file_id:04x}"
                client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid=ef_name,
                    size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
                    0x90, 0x00, f"Create EF {ef_name}"
                )

            # return to MF
            client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3F00"), 0x90, 0x00, "Select MF")


def fs_flat_at_MF_level(client_config, files_max:int):
    """
    one level nesting
    """
    _10_bytes  = "0004"

    with create_client(**client_config) as client:
        # Create MF
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )

        for file_id in range(1, files_max):
            ef_name = f"{file_id:04x}"
            client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid=ef_name,
                size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
                0x90, 0x00, f"Create EF {ef_name}"
            )

def main():
    # client_config = {"protocol": "uart", "port": "/dev/ttyUSB0", "baudrate": 9600}
    client_config = {"protocol": "udp", "host": "127.0.0.1", "port": 8485}

    # fs_XXL(client_config)
    # fs_flat_at_MF_level(client_config, 74)
    fs_flat_one_level_depth(client_config, 54, 20)
    
main()