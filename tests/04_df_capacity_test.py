# import sys
# from pathlib import Path
# sys.path.append(str(Path(__file__).resolve().parents[1]))

from config import create_client
from iso7816 import *

def test_mf_20_EF(files_max:int):
    """
    Create 20 EFs under MF and fail on 21st
    """
    _10_bytes  = "0004"

    with create_client() as client:

        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")

        # Create MF
        client.apdu_plain(
            CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )
        sw1 = 0x90
        sw2 = 0x00
        for file_id in range(1, files_max):
            ef_name = f"3F{file_id:02x}"

            if ef_name == f"3F{(files_max - 1):02x}":
                sw1 = 0x65
                sw2 = 0x82

            client.apdu_plain(
                CMD_CREATE(desc=FileType.EF, fid=ef_name,
                size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
                sw1, sw2, f"Create EF {ef_name}"
            )


def test_mf_20_DF(files_max:int):
    """
    Create 20 DFs under MF and fail on 21st
    """
    _10_bytes  = "0004"

    with create_client() as client:

        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")

        # Create MF
        client.apdu_plain(
            CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )
        sw1 = 0x90
        sw2 = 0x00
        for file_id in range(1, files_max):
            df_name = f"{file_id:02x}00"

            if df_name == f"{(files_max - 1):02x}00":
                sw1 = 0x65
                sw2 = 0x82

            client.apdu_plain(
                CMD_CREATE(desc=FileType.DF, fid=df_name,
                lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
                sw1, sw2, f"Create DF {df_name}"
            )
            
            client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00"), 0x90, 0x00, "Select MF")


def test_mf_7_df_20_EF(df_total, ef_total:int):
    """
    Create 7 DFs under MF and fail on 8th.
    Also in each DF create 20 EFs and fail on each 21st.
    """
    _10_bytes  = "0004"
   
    with create_client() as client:
        
        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")

        # Create MF
        client.apdu_plain(
            CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )

        df_sw1 = 0x90
        df_sw2 = 0x00
        ef_sw1 = 0x90
        ef_sw2 = 0x00

        for df_id in range(1, df_total):
            df_name = f"{df_id:02x}00"

            if df_name == f"{(df_total - 1):02x}00":
                df_sw1 = 0x65
                df_sw2 = 0x82
                ef_sw1 = 0x65
                ef_sw2 = 0x82

            client.apdu_plain(
                CMD_CREATE(desc=FileType.DF, fid=df_name,
                lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
                df_sw1, df_sw2, f"Create DF {df_name}"
            )

            # even though DF creation fails, keep trying to create a new EFs to ensure that
            # the FunFS returns correct SWs
            for ef_id in range(1, ef_total):
                ef_name = f"{df_id:02x}{ef_id:02x}"
    
                if ef_name == f"{df_id:02x}{(ef_total - 1):02x}":
                    ef_sw1 = 0x65
                    ef_sw2 = 0x82
    
                client.apdu_plain(
                    CMD_CREATE(desc=FileType.EF, fid=ef_name,
                    size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
                    ef_sw1, ef_sw2, f"Create EF {ef_name}"
                )
            
            client.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00"), 0x90, 0x00, "Select MF")
            if df_sw1 == 0x65: # no we can quit
                break
            else:
                ef_sw1 = 0x90
                ef_sw2 = 0x00


def test_nesting_7_df_20_EF(df_total, ef_total:int):
    """
    Create nesting hierarchy with 7 DFs and fail on 8th.
    Also in each DF create 20 EFs and fail on each 21st.
    """
    _10_bytes  = "0004"
   
    with create_client() as client:
        
        client.apdu_plain(CMD_RESET_CARD(), 0x90, 0x00, "Reset memory")

        # Create MF
        client.apdu_plain(
            CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )

        df_sw1 = 0x90
        df_sw2 = 0x00
        ef_sw1 = 0x90
        ef_sw2 = 0x00

        for df_id in range(1, df_total):
            df_name = f"{df_id:02x}00"

            if df_name == f"{df_total:02x}00":
                df_sw1 = 0x65
                df_sw2 = 0x82
                ef_sw1 = 0x65
                ef_sw2 = 0x82

            client.apdu_plain(
                CMD_CREATE(desc=FileType.DF, fid=df_name,
                lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
                df_sw1, df_sw2, f"Create DF {df_name}"
            )

            # even though DF creation fails, keep trying to create a new EFs to ensure that
            # the FunFS returns the correct SWs
            for ef_id in range(1, ef_total):
                ef_name = f"{df_id:02x}{ef_id:02x}"
    
                if ef_name == "0807":
                    ef_sw1 = 0x65
                    ef_sw2 = 0x82
    
                client.apdu_plain(
                    CMD_CREATE(desc=FileType.EF, fid=ef_name,
                    size=_10_bytes, lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
                    ef_sw1, ef_sw2, f"Create EF {ef_name}"
                )
            
            if ef_sw1 == 0x65: # now we can quit
                break
            else:
                ef_sw1 = 0x90
                ef_sw2 = 0x00


def main():
    test_mf_20_EF(22)
    test_mf_20_DF(22)
    test_mf_7_df_20_EF(9, 22)
    test_nesting_7_df_20_EF(9, 20)

main()