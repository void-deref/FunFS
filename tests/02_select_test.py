# import sys
# from pathlib import Path
# sys.path.append(str(Path(__file__).resolve().parents[1]))

from config import create_client
from base_client import BaseClass
from iso7816 import *

def success_select_fs_XXL(client:BaseClass):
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


def fail_select_fs_XXL(client:BaseClass):
    fid_list = [
        '3f01', '3f02',
        '1101', '1102', '1201', '1202',
        '2101', '2102',
        '3101', '3102', '3201', '3202', '3203', '3204', '3301', '3302', '3303', '3304',
        '4101', '5101', '6101', '7101', '8101', '9101', 'a101', 'b101', 'c101', 'd101', 'e101',
        'f101', 'f102', 'f103', 'f104', 'f105', 'f106', 'f107', 'f108', 'f109', 'f10a', 
        'f10b', 'f10c', 'f10d', 'f10e', 'f10f', 'f110', 'f111', 'f112', 'f113', 'f114',
    ]

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00"), 0x90, 0x00, "Select MF")
    chunk = fid_list[2:] # exclude files that reside under MF
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1100"), 0x90, 0x00, "Select 3F00/1100")
    chunk = fid_list[:2] + fid_list[4:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200"), 0x90, 0x00, "Select 3F00/1200")
    chunk = fid_list[:4] + fid_list[6:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100"), 0x90, 0x00, "Select 3F00/1200/2100")
    chunk = fid_list[:6] + fid_list[8:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3100"), 0x90, 0x00, "Select 3F00/1200/2100/3100")
    chunk = fid_list[:8] + fid_list[10:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3200"), 0x90, 0x00, "Select 3F00/1200/2100/3200")
    chunk = fid_list[:10] + fid_list[14:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300"), 0x90, 0x00, "Select 3F00/1200/2100/3300")
    chunk = fid_list[:14] + fid_list[18:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100")
    chunk = fid_list[:18] + fid_list[19:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100")
    chunk = fid_list[:19] + fid_list[20:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100")
    chunk = fid_list[:20] + fid_list[21:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100")
    chunk = fid_list[:21] + fid_list[22:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100/8100")
    chunk = fid_list[:22] + fid_list[23:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100 9100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100/8100/9100")
    chunk = fid_list[:23] + fid_list[24:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100 9100 A100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100/8100/9100/A100")
    chunk = fid_list[:24] + fid_list[25:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100 9100 A100 B100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100/8100/9100/A100/B100")
    chunk = fid_list[:25] + fid_list[26:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100 9100 A100 B100 C100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100/8100/9100/A100/B100/C100")
    chunk = fid_list[:26] + fid_list[27:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100 9100 A100 B100 C100 D100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100")
    chunk = fid_list[:27] + fid_list[28:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100 9100 A100 B100 C100 D100 E100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100")
    chunk = fid_list[:28] + fid_list[29:] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100 3300 4100 5100 6100 7100 8100 9100 A100 B100 C100 D100 E100 F100"), 0x90, 0x00, "Select 3F00/1200/2100/3300/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100")
    chunk = fid_list[:29] # exclude files that reside under selected folder
    for fid in chunk:
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x6a, 0x82, f"Select {fid}")


def main():
    with create_client() as client:
        # success_select_fs_XXL(client)
        fail_select_fs_XXL(client)


main()