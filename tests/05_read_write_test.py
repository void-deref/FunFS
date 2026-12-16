from config import create_client
from iso7816 import *
from base_client import BaseClass
from utils import hex_pattern_generator

def create_files(client:BaseClass, number_of_files:int, file_size:str):

    client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")
    
    rdata = client.apdu_plain(CMD_GET_AVAILABLE_MEMORY(), 0x90, 0x00, "Get available memory")
    print(f"available memory: {int.from_bytes(rdata, 'big')} bytes")

    # Create MF
    client.apdu_plain(
        CMD_CREATE(desc=FileType.DF, fid="3F00",
        lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
        0x90, 0x00, "Create MF"
    )

    number_of_files += 1
    for file_id in range(1, number_of_files):
        ef_name = f"3F{file_id:02x}"

        client.apdu_plain(
            CMD_CREATE(desc=FileType.EF, fid=ef_name,
            size=file_size, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, f"Create EF 3F00/{ef_name}"
        )
    rdata = client.apdu_plain(CMD_GET_AVAILABLE_MEMORY(), 0x90, 0x00, "Get available memory")
    print(f"available memory: {int.from_bytes(rdata, 'big')}")


def write_to(client:BaseClass, fid:str, offset:int, data:str|list, chunk_size:int, sw1=0x90, sw2=0x00):
    if isinstance(data, str):
        data = hex_to_bytes(data)
    
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x90, 0x00, f"Select {fid}")

    total_length = len(data)
    for i in range(0, total_length, chunk_size):
        chunk = data[i : i + chunk_size]
        lc    = len(chunk)
        off_h = (offset >> 8) & 0x7F
        off_l = offset & 0xFF
        client.apdu_plain(CMD_WRITE(off_h, off_l, chunk), sw1, sw2, f"Write at offset {off_h:02x}{off_l:02x}")
        offset += lc


def read_from(client:BaseClass, fid:str, offset:int, length:int, chunk_size:int = 255, sw1=0x90, sw2=0x00) -> list[int]:
    if chunk_size > 255 or chunk_size <= 0:
        raise ValueError("chunk_size must be between 1 and 255")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x90, 0x00, f"Select {fid}")

    result = []
    remaining = length

    while remaining > 0:
        le = min(remaining, chunk_size)
        off_h = (offset >> 8) & 0x7F
        off_l = offset & 0xFF

        resp = client.apdu_plain(
            CMD_READ(off_h, off_l, le),
            sw1,
            sw2,
            f"Read from offset {off_h:02x}{off_l:02x}"
        )

        result.extend(resp)
        offset += len(resp)
        remaining -= le

    return result



def main():
    # payload = hex_pattern_generator(255, 0)
    with create_client() as client:
        create_files(client, number_of_files=2, file_size="00FF")
        _3f02_in = hex_pattern_generator(255, 12)
        _3f01_in = hex_pattern_generator(255, 0)
        
        # Fill in 3F02 with a random data which must stay consistent after
        # writing into 3F01
        write_to(client, fid="3F02", offset=0x0000, data=_3f02_in, chunk_size=255)
        _3f02_out = read_from(client, "3F02", offset=0x0000, length=255)
        if _3f02_in != bytes_to_hex(_3f02_out):
            raise ValueError(f"input/output mismatch. Data corurption detected")

        
        # now write into 3F01 which is located before 3F01 and in case of boundary violation
        # the values in 3F02 will be corrupted
        write_to(client, fid="3F01", offset=0x0000, data=_3f01_in, chunk_size=254)
        write_to(client, fid="3F01", offset=0x00FE, data=_3f01_in, chunk_size=254, sw1=0x65, sw2=0x82)

        _3f01_out = read_from(client, "3F01", offset=0x0000, length=255)
        if _3f01_in != bytes_to_hex(_3f01_out):
            raise ValueError(f"input/output mismatch. Data corurption detected")
        
        _3f02_out = read_from(client, "3F02", offset=0x0000, length=255)
        if _3f02_in != bytes_to_hex(_3f02_out):
            raise ValueError(f"input/output mismatch. Data corurption detected")

main()