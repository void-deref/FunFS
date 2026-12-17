from config import create_client
from iso7816 import *
from base_client import BaseClass
from utils import hex_pattern_generator


def write_to(client:BaseClass, fid:str, offset:int, data:str|list, chunk_size:int, sw1:int=0x90, sw2:int=0x00, msg:str=""):
    if isinstance(data, str):
        data = hex_to_bytes(data)
    
    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x90, 0x00, f"Select {fid}")

    total_length = len(data)
    for i in range(0, total_length, chunk_size):
        chunk = data[i : i + chunk_size]
        lc    = len(chunk)
        off_h = (offset >> 8) & 0x7F
        off_l = offset & 0xFF
        client.apdu_plain(CMD_WRITE(off_h, off_l, chunk), sw1, sw2, msg)
        offset += lc


def read_from(client:BaseClass, fid:str, offset:int, length:int, chunk_size:int = 255, sw1:int=0x90, sw2:int=0x00, msg:str="") -> list[int]:
    if chunk_size > 255 or chunk_size <= 0:
        raise ValueError("chunk_size must be between 1 and 255")

    client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, fid), 0x90, 0x00, f"Select {fid}")

    result = []
    remaining = length

    while remaining > 0:
        le = min(remaining, chunk_size)
        off_h = (offset >> 8) & 0x7F
        off_l = offset & 0xFF

        resp = client.apdu_plain(CMD_READ(off_h, off_l, le), sw1,sw2, msg)

        result.extend(resp)
        offset += len(resp)
        remaining -= le

    return result



def main():
    with create_client() as client:

        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")
            
        # Create MF
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )

        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3F01",
            size="00FF", lcs=LCS.INITIALIZED, sec_attr="7F 1F1F1F1F1F1F1F"),
            0x90, 0x00, f"Create EF 3F00/3F01"
        )        

        _3f01_in = hex_pattern_generator(255, 1)

        write_to(client, fid="3F01", offset=0x0000, data=_3f01_in, chunk_size=255,
            msg="write (always allowed at LCS INITIALIZED)")
        
        read_from(client, "3F01", offset=0x0000, length=255,
            msg="read (always allowed at LCS INITIALIZED)")

        client.apdu_plain(CMD_ACTIVATE(), 0x90, 0x00, f"Activate 3F01")

        # read/write is forbiden at LCS ACTIVATED. PIN verification required
        write_to(client, fid="3F01", offset=0x0000, data=_3f01_in, chunk_size=255, sw1=0x69, sw2=0x82,
            msg="write (forbiden at LCS ACTIVATED. PIN verification required)")
        read_from(client, "3F01", offset=0x0000, length=255, sw1=0x69, sw2=0x82,
            msg="read (forbiden at LCS ACTIVATED. PIN verification required)")

        client.apdu_plain(CMD_DEACTIVATE(), 0x69, 0x82,
            "File Deactivation only after PIN Verification")

        client.apdu_plain(CMD_VERIFY(CMD_VERIFY.VERIFY_PIN, "12345678"), 0x90, 0x00,
            "Verify PIN")
        client.apdu_plain(CMD_DEACTIVATE(), 0x90, 0x00,
            "Deactivate 3F01")

        client.apdu_plain(CMD_VERIFY(CMD_VERIFY.RESET_VERIFICATION_STATUS), 0x90, 0x00,
            "Reset PIN to check whether the rules of LCS DEACTIVATED are respected or not.")
        
        write_to(client, fid="3F01", offset=0x0000, data=_3f01_in, chunk_size=255, sw1=0x69, sw2=0x85,
            msg="write (forbiden at LCS DEACTIVATED)")
        
        read_from(client, "3F01", offset=0x0000, length=255, sw1=0x69, sw2=0x85,
            msg="read (forbiden at LCS DEACTIVATED)")

        # Activation is allowed only after PIN verification
        client.apdu_plain(CMD_ACTIVATE(), 0x69, 0x82, f"Activate 3F01")

        client.apdu_plain(CMD_VERIFY(CMD_VERIFY.VERIFY_PIN, "12345678"), 0x90, 0x00, f"Verify PIN")
        client.apdu_plain(CMD_ACTIVATE(), 0x90, 0x00, f"Activate 3F01")

        # After PIN verification and at LCS ACTIVATED reading/wrting is allowed
        write_to(client, fid="3F01", offset=0x0000, data=_3f01_in, chunk_size=255,
            msg="write (allowed if current LCS is ACTIVATED and after PIN verification)")
        
        read_from(client, "3F01", offset=0x0000, length=255,
            msg="read (allowed if current LCS is ACTIVATED and after PIN verification)")

main()