from config import create_client
from iso7816 import *
from base_client import BaseClass
from utils import hex_pattern_generator

def create_files(client:BaseClass, count:int, file_size:str):
    client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")
    rdata = client.apdu_plain(CMD_GET_AVAILABLE_MEMORY(), 0x90, 0x00, "Get available memory")
    print(f"available memory: {int.from_bytes(rdata, 'big')}")

    # Create MF
    client.apdu_plain(
        CMD_CREATE(desc=FileType.DF, fid="3F00",
        lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
        0x90, 0x00, "Create MF"
    )

    count += 1
    for file_id in range(1, count):
        ef_name = f"3F{file_id:02x}"

        client.apdu_plain(
            CMD_CREATE(desc=FileType.EF, fid=ef_name,
            size=file_size, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, f"Create EF 3F00/{ef_name}"
        )
    rdata = client.apdu_plain(CMD_GET_AVAILABLE_MEMORY(), 0x90, 0x00, "Get available memory")
    print(f"available memory: {int.from_bytes(rdata, 'big')}")


def write_to(client:BaseClass, fid:str, offset:int, data:str|list):
    if isinstance(data, str):
        data = hex_to_bytes(data)
    
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x90, 0x00, f"Select {fid}")

    step = 128
    total_length = len(data)
    for i in range(0, total_length, step):
        chunk = data[i : i + step]
        lc    = len(chunk)
        off_h = (offset >> 8) & 0x7F
        off_l = offset & 0xFF
        client.apdu_plain(CMD_WRITE(off_h, off_l, chunk), 0x90, 0x00, f"Write at {off_h:02x}{off_l:02x}")
        offset += lc

def main():
    payload = hex_pattern_generator(1000, 0)
    with create_client() as client:
        create_files(client, 2, "00FF")
        write_to(client, fid="3F02", offset=0x0001, data=payload)
        write_to(client, fid="3F01", offset=0x0000, data=payload)

main()