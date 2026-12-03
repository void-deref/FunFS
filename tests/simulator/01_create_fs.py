import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

from udp_client import *
from utils import lv_hex, lv_list, bytes_to_hex
from enum import IntEnum, StrEnum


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


class FileType(StrEnum):
    EF = "0100"
    LF = "0400"
    DF = "38"

class LCS(StrEnum):
    INITIALIZED  = "03"
    ACTIVATED   = "05"
    DEACTIVATED = "04"
    TERMINATED  = "0F"

class CMD_CREATE(Command):
    def __init__(self,
            desc:str=None,
            fid:str =None,
            size:str=None,
            aid:str =None,
            sfi:str =None,
            lcs:str =None,
            sec_attr:str=None,
            sec_domain_fid:str =None):
        
        super().__init__(0x00, InsType.CREATE, 0x00, 0x00)
        self.size = "80" + lv_hex(size) if size is not None else ""
        self.desc = "82" + lv_hex(desc) if desc is not None else ""
        self.fid  = "83" + lv_hex(fid)  if fid is not None else  ""
        self.aid  = "84" + lv_hex(aid)  if aid is not None else  ""
        self.sfi  = "88" + lv_hex(sfi)  if sfi is not None else  ""
        self.lcs  = "8A" + lv_hex(lcs)  if lcs is not None else  ""
        self.sec_attr       = "8C" + lv_hex(sec_attr) if sec_attr is not None else ""
        self.sec_domain_fid = "8D" + lv_hex(sec_domain_fid) if sec_domain_fid is not None else ""

        fcp_body = (
            self.size + self.desc + self.fid +
            self.aid + self.sfi + self.lcs +
            self.sec_attr + self.sec_domain_fid
        )
        self.cmd = \
            [self.cla] + [self.ins] + [self.p1] + [self.p2] + lv_list("62" + lv_hex(fcp_body))



"""
Creates the file hierarchy with the following structure:
  MF_.
     |_ EF 3F01
     |_ EF 3F02
     |_ 1100_.
             |_ EF 1101
             |_ EF 1102
     |_ 1200_.
             |_ EF 1201
             |_ EF 1202
             |_ 2100_.
                     |_ EF 2101
                     |_ EF 2102
                     |_ 3100_.
                             |_ EF 3101
                             |_ EF 3102
                     |_ 3200_.
                             |_ EF 3201
                             |_ EF 3202
                             |_ EF 3203
                             |_ EF 3204
                     |_ 3300_.
                             |_ EF 3301
                             |_ EF 3302
                             |_ EF 3303
                             |_ EF 3304
                             |_ 4100_.
                                     |_ EF 4101
                                     |_ 5100_.
                                             |_ EF 5101
                                             |_ 6100_.
                                                     |_ EF 6101
                                                     |_ 7100_.
    .________________________________________________________|
    |_ EF 7101
    |_ 8100_.         
            |_ EF 8101
            |_ 9100_.         
                    |_ EF 9101
                    |_ A100_.         
                            |_ EF A101
                            |_ B100_.         
                                    |_ EF B101
                                    |_ C100_.         
                                            |_ EF C101
                                            |_ D100_.         
                                                    |_ EF D101
                                                    |_ E100_.         
                                                            |_ EF E101
                                                            |_ F100_.         
                                                                    |_ EF F101
                                                                    |_ EF F102
                                                                    |_ EF F103
                                                                    |_ EF F104
                                                                    |_ EF F105
                                                                    |_ EF F106
                                                                    |_ EF F107
                                                                    |_ EF F108
                                                                    |_ EF F109
                                                                    |_ EF F10A
                                                                    |_ EF F10B
                                                                    |_ EF F10C
                                                                    |_ EF F10D
                                                                    |_ EF F10E
                                                                    |_ EF F10F
                                                                    |_ EF F110
                                                                    |_ EF F111
                                                                    |_ EF F112
                                                                    |_ EF F113
                                                                    |_ EF F114

"""
def main():
    with UDPServer("127.0.0.1", 8485) as udp:
        # level 0
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3F00",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create MF"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3F01",
            size="7FFF", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F01"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3F02",
            size="007F", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF",),
            0x90, 0x00, "Create EF 3F02"
        )

        # level 1
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="1100",
            lcs=LCS.INITIALIZED,sec_attr="6FFFFFFFFFFFFF",sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1100" # level 1, folder ID 1
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1101",
            size="000B", lcs=LCS.INITIALIZED,sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1100/1101"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1102",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1100/1102"
        )
        
        udp.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_FID, "3F00"), 0x90, 0x00, "Select MF")
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="1200",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200" # level 1, folder ID 2
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1201",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/1201"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="1202",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/1202"
        )

        # level 2
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="2100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="2101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/2101"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="2102",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/2102"
        )

        # level 3
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/3101"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3102",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/3102"
        )
        udp.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100"), 0x90, 0x00, "Select 3F00/1200/2100")
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3200",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3200"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3201",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3200/3201"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3202",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3200/3202"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3203",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3200/3203"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3204",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3200/3204"
        )
        udp.apdu_plain(CMD_SELECT(CMD_SELECT.P1_BY_PATH, "3F00 1200 2100"), 0x90, 0x00, "Select 3F00/1200/2100")
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="3300",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3300"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3301",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3300/3301"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3302",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3300/3302"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3303",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3300/3303"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="3304",
            size="000A", lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3300/3304"
        )
        
        # level 4
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="4100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="4101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/4101"
        )
        
        # level 5
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="5100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="5101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/5101"
        )
        
        # level 6
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="6100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="6101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/6101"
        )
        
        # level 7
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="7100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="7101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/7101"
        )

        # level 8
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="8100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="8101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/8101"
        )

        # level 9
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="9100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/6100/7100/8100/9100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="9101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/9101"
        )

        # level A
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="A100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="A101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/A101"
        )

        # level B
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="B100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="B101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/B101"
        )

        # level C
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="C100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="C101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/C101"
        )
        
        # level D
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="D100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="D101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/D101"
        )

        # level E
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="E100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="E101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/E101"
        )

        # level F
        udp.apdu_plain(CMD_CREATE(desc=FileType.DF, fid="F100",
            lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF", sec_domain_fid="4003"),
            0x90, 0x00, "Create DF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F101",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F101"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F102",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F102"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F103",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F103"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F104",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F104"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F105",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F105"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F106",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F106"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F107",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F107"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F108",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F108"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F109",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F109"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10A",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F10A"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10B",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F10B"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10C",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F10C"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10D",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F10D"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10E",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F10E"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F10F",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F10F"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F110",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F110"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F111",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F111"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F112",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F112"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F113",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F113"
        )
        udp.apdu_plain(CMD_CREATE(desc=FileType.EF, fid="F114",
            size="000B",lcs=LCS.INITIALIZED, sec_attr="6FFFFFFFFFFFFF"),
            0x90, 0x00, "Create EF 3F00/1200/2100/3100/4100/5100/6100/7100/8100/9100/A100/B100/C100/D100/E100/F100/F114"
        )
main()