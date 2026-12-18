from config import create_client
from iso7816 import *
from base_client import BaseClass
from utils import hex_pattern_generator


def write_to(client:BaseClass, offset:int, data:str|list, chunk_size:int, sw1:int=0x90, sw2:int=0x00, msg:str=""):
    if isinstance(data, str):
        data = hex_to_bytes(data)
    
    total_length = len(data)
    for i in range(0, total_length, chunk_size):
        chunk = data[i : i + chunk_size]
        lc    = len(chunk)
        off_h = (offset >> 8) & 0x7F
        off_l = offset & 0xFF
        client.apdu_plain(CMD_WRITE(off_h, off_l, chunk), sw1, sw2, msg)
        offset += lc


def read_from(client:BaseClass, offset:int, length:int, chunk_size:int = 255, sw1:int=0x90, sw2:int=0x00, msg:str="") -> list[int]:
    if chunk_size > 255 or chunk_size <= 0:
        raise ValueError("chunk_size must be between 1 and 255")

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
        _3f01_input = hex_pattern_generator(255, 1)
        _3f01_pin   = "01020304"

        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00,
            "Reset memory"
        )
            
        # Create MF
        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00,
            "Create MF"
        )

        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3F01",
            size="00FF", lcs=LCS.INITIALIZED, sec_attr="7F 1F1F1F1F1F1F1F"),
            0x90, 0x00,
            "Create EF 3F00/3F01"
        )

        client.apdu_plain(
            CMD_CHANGE_REFERENCE_DATA(CMD_CHANGE_REFERENCE_DATA.SET_PIN, attempts=3, new_pin=_3f01_pin),
            0x90, 0x00,
            "Set PIN"
        )

        # client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F01"), 0x90, 0x00, f"Select "3F01"")
        
        write_to(client, offset=0x0000, data=_3f01_input, chunk_size=255,
            msg="SUCCESS - write at LCS INITIALIZED)")
        
        read_from(client,  offset=0x0000, length=255,
            msg="SUCCESS - read at LCS INITIALIZED)")

        client.apdu_plain(CMD_ACTIVATE(), 0x90, 0x00,
            "SUCCESS - activate 3F01")


        write_to(client, offset=0x0000, data=_3f01_input, chunk_size=255, sw1=0x69, sw2=0x82,
            msg="FAIL - write at LCS ACTIVATED. PIN verification required")
        
        read_from(client, offset=0x0000, length=255, sw1=0x69, sw2=0x82,
            msg="FAIL - read at LCS ACTIVATED. PIN verification required")


        client.apdu_plain(CMD_VERIFY(CMD_VERIFY.VERIFY_PIN, _3f01_pin), 0x90, 0x00,
            "Verify PIN")

        write_to(client, offset=0x0000, data=_3f01_input, chunk_size=255,
            msg="SUCCESS - write at LCS ACTIVATED and PIN verified")
        
        read_from(client, offset=0x0000, length=255,
            msg="SUCCESS - read  at LCS ACTIVATED and PIN verified")


        client.apdu_plain(CMD_VERIFY(CMD_VERIFY.RESET_VERIFICATION_STATUS), 0x90, 0x00,
            "Reset PIN to check whether the rules of LCS DEACTIVATED are respected.")
        
        client.apdu_plain(CMD_DEACTIVATE(), 0x69, 0x82,
            "FAIL - deactivate 3F01. PIN verification required")

        client.apdu_plain(CMD_VERIFY(CMD_VERIFY.VERIFY_PIN, _3f01_pin), 0x90, 0x00,
            "Verify PIN")
        
        client.apdu_plain(CMD_DEACTIVATE(), 0x90, 0x00,
            "SUCCESS - deactivate 3F01")
        
        write_to(client, offset=0x0000, data=_3f01_input, chunk_size=255, sw1=0x69, sw2=0x85,
            msg="FAIL - write at LCS DEACTIVATED even though PIN is set")
        
        read_from(client, offset=0x0000, length=255, sw1=0x69, sw2=0x85,
            msg="FAIL - read at LCS DEACTIVATED even though PIN is set")


        client.apdu_plain(CMD_ACTIVATE(), 0x69, 0x82,
            "FAIL - activate 3F01. PIN verification reuquired")
        
        client.apdu_plain(CMD_VERIFY(CMD_VERIFY.VERIFY_PIN, _3f01_pin), 0x90, 0x00,
            "Verify PIN")

        client.apdu_plain(CMD_ACTIVATE(), 0x90, 0x00,
            "SUCCESS - activate 3F01")

        # After PIN verification and at LCS ACTIVATED reading/wrting is allowed
        write_to(client, offset=0x0000, data=_3f01_input, chunk_size=255,
            msg="SUCCESS - write at LCS ACTIVATED and PIN verified")
        
        read_from(client, offset=0x0000, length=255,
            msg="SUCCESS - read  at LCS ACTIVATED and PIN verified")

        client.apdu_plain(CMD_VERIFY(CMD_VERIFY.RESET_VERIFICATION_STATUS), 0x90, 0x00,
            "Reset PIN to check whether the rules of LCS ACTIVATED are still respected.")

        write_to(client, offset=0x0000, data=_3f01_input, chunk_size=255, sw1=0x69, sw2=0x82,
            msg="FAIL - write at LCS ACTIVATED. PIN verification required")
        
        read_from(client, offset=0x0000, length=255, sw1=0x69, sw2=0x82,
            msg="FAIL: read at LCS ACTIVATED. PIN verification required")
main()