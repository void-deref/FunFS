import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from udp_client import *
from utils import lv_hex, lv_list, bytes_to_hex
from enum import IntEnum


class InsType(IntEnum):
    SELECT = 0xA4
    READ   = 0xB0
    WRITE  = 0xD0
    CREATE = 0xE0


class Command:
    def __init__(self, cla:int, cmd_type:InsType, p1:int, p2:int):
        self.cla = cla
        self.ins = cmd_type
        self.p1  = p1
        self.p2  = p2

    def _build_list(self):
            return self.cmd
    
    def __getitem__(self, index):
        return self._build_list()[index]
    
    def __len__(self):
        return len(self._build_list())

    def __repr__(self):
        return bytes_to_hex(self._build_list())


class CMD_SELECT(Command):
    P1_BY_FID  = 0x00
    P1_BY_PATH = 0x08
    def __init__(self, p1:int, cdata:str|list):
        super().__init__(0x00, InsType.SELECT, p1, 0x00)
        self.cmd = [self.cla] + [self.ins] + [self.p1] + [self.p2] + lv_list(cdata)


class CREATE_PARAMS:
    def __init__(self):
        self._80_file_size = ""

class CMD_CREATE(Command):
    def __init__(self, cdata:str|list):
        super(0x00, InsType.CREATE, 0x00, 0x00)
        self.cmd = [self.cla] + [self.ins] + [self.p1] + [self.p2] + lv_list(cdata)


def main():
    with UDPServer("127.0.0.1", 8485) as udp:
        # udp.apdu_plain("00e0 0000" + lv_hex("62" + lv_hex("8201   38 8302 3F00 8A01   01 8D02 4003" + "8C" + lv_hex("6FFFFFFFFFFFFF") )),
        #     0x90, 0x00,
        #     "create MF"
        # )

        udp.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID,  "3F00"),      0x90, 0x00, "Select MF")
        udp.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 3F01"), 0x90, 0x00, "Select EF 3F01")
        udp.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 3F02"), 0x90, 0x00, "Select EF 3F02")

    # udp_connect() #("127.0.0.1", 8485)
    # print("Connecting to IP 127.0.0.1 at port 8485")

    # udp_apdu_send("00e0 0000" + lv_hex("62" + lv_hex("          8201 38   8302 3F00 8A01 03 8D02 4003" + "8C" + lv_hex("6FFFFFFFFFFFFF") )), "create MF")
    # udp_apdu_send("00e0 0000" + lv_hex("62" + lv_hex("8002 000C 8202 0100 8302 3F01 8A01 03"           + "8C" + lv_hex("6BFFFFFF1111")   )), "create EF 3F01")
    # udp_apdu_send("00e0 0000" + lv_hex("62" + lv_hex("8002 000C 8202 0100 8302 3F02 8A01 03"           + "8C" + lv_hex("6BFFFFFF1111")   )), "create EF 3F02")
    

    # udp_apdu_send("00a4 0800" + lv_hex("3F00 3F01"),      "select 3F01")
    # udp_apdu_send("00d0 0000" + lv_hex("010203"),         "write 010203")
    # udp_apdu_send("00d0 0004" + lv_hex("0405060708090A"), "write 0405060708090A")

    # udp_apdu_send("00b0 0000 0C", "read 3F01")
    # # udp_apdu_send("80fe 0000",    "terminate card usage")
    
    # udp_disconnect()

main()