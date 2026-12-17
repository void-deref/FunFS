# import sys
# from pathlib import Path
# sys.path.append(str(Path(__file__).resolve().parents[1]))

from config import create_client
from base_client import BaseClass
from iso7816 import *

def main():
    with create_client() as client:

        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")
        
        # Create MF
        client.apdu_plain(
            CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )

        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="1100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "SUCCESS: create 3F00/1100"
        )

        # get back to MF
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00"), 0x90, 0x00, "Select MF")

        client.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="1100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x6A, 0x8A, "FAIL: can't create 3F00/1100"
        )

        # change to DF 1100
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "1100"), 0x90, 0x00, "Select DF 1100")

        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1101",
            size="0004", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "SUCCESS: create EF 3F00/1100/1101"
        )

        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1101",
            size="0004", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x6A, 0x89, "FAIL: can't create EF 3F00/1100/1101"
        )

        # get back to MF
        client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00"), 0x90, 0x00, "Select MF")
        client.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1101",
            size="0004", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "SUCCESS: we can create EF 3F00/1101"
        )
main()