from utils import lv_hex, lv_list, bytes_to_hex, hex_to_bytes
from enum import IntEnum, StrEnum


class InsType(IntEnum):
    DEACTIVATE = 0x04
    VERIFY     = 0x20
    CHANGE_REFERENCE_DATA = 0x24
    ACTIVATE   = 0x44
    SELECT     = 0xA4
    READ       = 0xB0
    WRITE      = 0xD0
    CREATE     = 0xE0
    RESET      = 0xF0
    AVAILABLE_MEMORY = 0xF2


class Command:
    def __init__(self, cla:int, cmd_type:InsType, p1:int, p2:int):
        self.cla = cla
        self.ins = cmd_type
        self.p1  = p1
        self.p2  = p2
        self.cmd = [self.cla] + [self.ins] + [self.p1] + [self.p2]

    def append(self, value:int):
        self.cmd.append(value)
    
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
    def __init__(self, selection_type:int, cdata:str|list):
        super().__init__(0x00, InsType.SELECT, selection_type, 0x00)
        self.cmd += lv_list(cdata)


class SecAttr:
    ALWAYS = 0x00
    NEVER  = 0xFF
    SET    = 0x01

    def __init__(self):
        self.amb:int


class FileType(StrEnum):
    EF = "0100"
    LF = "0400"
    DF = "38"

class LCS(StrEnum):
    INITIALIZED = "03"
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
        self.cmd += lv_list("62" + lv_hex(fcp_body))


class CMD_RESET_CARD(Command):
    def __init__(self):
        super().__init__(0x80, InsType.RESET, 0x00, 0x00)

class CMD_GET_AVAILABLE_MEMORY(Command):
    def __init__(self):
        super().__init__(0x80, InsType.AVAILABLE_MEMORY, 0x00, 0x00)

class CMD_WRITE(Command):
    def __init__(self, offset_h:int, offset_l:int, payload:str|list):
        super().__init__(0x00, InsType.WRITE, offset_h, offset_l)

        if isinstance(payload, str):
            payload = hex_to_bytes(payload)
        
        payload_len = len(payload)
        if payload_len > 255:
            raise ValueError(f"Payload length ({payload_len}) exceeds CDATA buffer capacity")
        self.payload = payload

        self.cmd += lv_list(payload)

class CMD_READ(Command):
    def __init__(self, offset_h:int, offset_l:int, le:int):
        super().__init__(0x00, InsType.READ, offset_h, offset_l)

        if le > 255:
            raise ValueError(f"Assigning ({le}) value to Le field which exceeds CDATA buffer capacity")
        self.cmd += [le]

class CMD_ACTIVATE(Command):
    def __init__(self):
        super().__init__(0x00, InsType.ACTIVATE, 0x00, 0x00)

class CMD_DEACTIVATE(Command):
    def __init__(self):
        super().__init__(0x00, InsType.DEACTIVATE, 0x00, 0x00)

class CMD_VERIFY(Command):
    VERIFY_PIN = 0x00
    RESET_VERIFICATION_STATUS = 0xFF
    def __init__(self, mode:int, pin:str|list=None):
        super().__init__(0x00, InsType.VERIFY, mode, 0x00)
        
        pin = pin or []
        if isinstance(pin, str):
            pin = hex_to_bytes(pin)

        pin_len = len(pin)
        if pin_len > 255:
            raise ValueError(f"PIN length ({pin_len}) exceeds CDATA buffer capacity")
        
        self.cmd += lv_list(pin)

class CMD_CHANGE_REFERENCE_DATA(Command):
    UPDATE_PIN = 0x00
    SET_PIN    = 0x01
    def __init__(self, mode:int, attempts:int, curr_pin:str|list=None, new_pin:str|list=None):
        super().__init__(0x00, InsType.CHANGE_REFERENCE_DATA, mode, 0x00)

        match mode:
            case CMD_CHANGE_REFERENCE_DATA.UPDATE_PIN:
                if curr_pin is None or new_pin is None:
                    raise ValueError("Both 'curr_pin' and 'new_pin' must be provided")
                self.cmd += lv_list(lv_list(curr_pin) + [attempts] + lv_list(new_pin))

            case CMD_CHANGE_REFERENCE_DATA.SET_PIN:
                if new_pin is None:
                    raise ValueError("'new_pin' must be provided")
                self.cmd += lv_list([attempts] + lv_list(new_pin))
                
            case _ : raise ValueError(f'Unsupported mode {mode:02x}')