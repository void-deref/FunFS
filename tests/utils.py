
def __remove_whitespaces(plain_str:str) -> str:
    """Helper function intended to recude repeating code"""
    clean_str = ''.join(c for c in plain_str if c.isalnum())
    if len(clean_str) % 2 != 0:
        raise ValueError(f'Input hex string has odd length ({len(clean_str)})')
    return clean_str

def hex_to_bytes(hex_str:str) -> list[int]:
    """
    Converts an input HEX-string into bytes.\n
    Raises exception if the given string will contain a value other than [0-9][a-f][A-F].\n
    :param ascii_str: a string input.\n
    """
    clean_str = __remove_whitespaces(hex_str)
    return list(bytes.fromhex(clean_str))


def bytes_to_hex(byte_data:list, uppercase=True) -> str:
    """
    Converts an input of [list of ]bytes into the HEX-string.
    """
    b = bytes(byte_data)
    fmt = '{:02X}' if uppercase else '{:02x}'
    return ''.join(fmt.format(x) for x in b)


def lv_list(hex_str:str|list|bytes) -> list[int]:

    if isinstance(hex_str, bytes):
        hex_str = bytes_to_hex(list(hex_str))
        
    if isinstance(hex_str, list):
        hex_str = bytes_to_hex(hex_str)
    
    clean_str = __remove_whitespaces(hex_str)
    
    str_len = len(clean_str) // 2

    if str_len <= 255:
        return list(bytes.fromhex(f'{str_len:02x}' + clean_str))
    else:
        return list(bytes.fromhex(f'{str_len:04x}' + clean_str))


def lv_hex(hex_str:str|list|bytes) -> str:
    """
    lv stands for 'length-value' taken from TLV concept.  
    This function takes a hex string as an input and returns it without
    any transformation with its length (in hex) predended to it.
    
    :param hex_str: a string with hexadecimal values
    :returns: length + value string in hex
    """
    if isinstance(hex_str, bytes):
        hex_str = bytes_to_hex(list(hex_str))
    
    if isinstance(hex_str, list):
        hex_str = bytes_to_hex(hex_str)
    
    clean_str = __remove_whitespaces(hex_str)
    
    str_len = len(clean_str) // 2

    if str_len <= 255:
        return f'{str_len:02x}' + clean_str
    else:
        return f'{str_len:04x}' + clean_str


def lv_asn(an_array:str|list|bytes) -> str:
    """
    Same as 'len_asn', but also appends data hex string:  
    00-7F         - as is [hex string]    
    80-FF         - 8180:81FF [hex string]  
    0100 - FFFF   - 820100:82FFFF [hex string]  
    010000 FFFFFF - 83010000:83FFFFFF [hex string]  
    """

    if isinstance(an_array, bytes):
        an_array = bytes_to_hex(list(an_array))
    
    if isinstance(an_array, list):
        an_array = bytes_to_hex(an_array)
    
    clean_str = __remove_whitespaces(an_array)
    
    str_len = len(clean_str) // 2

    if str_len <= 127:
        return f'{str_len:02x}' + clean_str
    else:
        hex_val = hex(str_len)[2:] # trim '0x' prefix
        
        if len(hex_val) % 2 != 0:  # prepend '0' to values like AF6 (if any)
            hex_val = '0' + hex_val
        
        num_bytes  = len(hex_val) // 2 # 0AF6 // 2 = 2. Two bytes are used to encode the length
        first_byte = 0x80 | num_bytes  # 0x80 | 2 = 82. 
        return f'{first_byte:02x}' + hex_val + clean_str


def len_asn(an_array:list|str) -> str:
    """
    Returns a length value formatted in accordance with BER-TLV requirements:  
    00-7F         - as is  
    80-FF         - 8180:81FF  
    0100- FFFF    - 820100:82FFFF  
    010000 FFFFFF - 83010000:83FFFFFF  
    """
    if not isinstance(an_array, str):
        an_array = bytes_to_hex(an_array)
    
    clean_str = ''.join(c for c in an_array if c.isalnum())
    if len(clean_str) % 2 != 0:
        raise ValueError(f'Input hex string has odd length ({len(clean_str)})')
    
    str_len = len(clean_str) // 2

    if str_len <= 127:
        return f'{str_len:02x}'
    else:
        hex_val = hex(str_len)[2:] # trim '0x' prefix
        
        if len(hex_val) % 2 != 0:  # prepend '0' to values like AF6 (if any)
            hex_val = '0' + hex_val
        
        num_bytes  = len(hex_val) // 2 # 0AF6 // 2 = 2. Two bytes are used to encode the length
        first_byte = 0x80 | num_bytes  # 0x80 | 2 = 82. 
        return f'{first_byte:02x}' + hex_val


def parse_tlv(target_tag:int, buffer:list) -> list[int]:
    tag    = 0
    length = 1
    idx = 2

    if buffer[0] != 0x61:
        return []
    
    while idx < buffer[1]:
        tag    = buffer[idx]
        idx += 1
        length = buffer[idx]
        idx += 1
        if tag == target_tag:
            return buffer[idx: idx + length]
        else:
            idx += length
    return []


SW_list = {
    0x9000: "OK",
    0x6100: "Response bytes still available (ISO 7816)",
    0x6283: "Selected file is in deactivated state",
    0x6581: "Memory failure",
    0x6582: "Memory full",
    0x6601: "STK: HANDLER OVERFLOW",
    0x6602: "STK: HANDLER NOT AVAILABLE",
    0x6603: "STK: UNAVAILABLE ELEMENT",
    0x6604: "STK: MENU ENTRY NOT FOUND",
    0x6605: "STK: REGISTRY ERROR",
    0x6606: "STK: EVENT NOT SUPPORTED",
    0x6607: "STK: EVENT ALREADY REGISTERED",
    0x6608: "STK: OUT OF TLV BOUNDARIES",
    0x6609: "STK: TERMINAL PROFILE NOT AVAILABLE",
    0x660a: "STK: ALLOWED LENGTH EXCEEDED",
    0x660b: "STK: NO TIMER AVAILABLE",
    0x660c: "STK: INVALID TIMER ID",
    0x660d: "STK: EVENT NOT ALLOWED",
    0x660e: "STK: BAD INPUT PARAMETER",
    0x660f: "STK: COMMAND NOT ALLOWED",
    0x6610: "STK: NO SERVICE ID AVAILABLE",
    0x6611: "STK: INVALID SERVICE ID",
    0x6612: "STK: TAR NOT DEFINED",
    0x6700: "Wrong length",
    0x6703: "Attempt to write at odd address",
    0x6981: "Command incompatible with file structure",
    0x6982: "Security conditions not satisfied",
    0x6984: "Data not usable",
    0x6985: "Conditions of use not satisfied",
    0x6a80: "The parameters in the data field are incorrect",
    0x6a81: "Function not supported",
    0x6a82: "File not found",
    0x6a83: "Wrong FID",
    0x6a84: "Not enough memory space",
    0x6a85: "The 3F00 FID value is reserved for MF",
    0x6a86: "Incorrect P1 or P2 parameter",
    0x6a87: "Lc inconsistent with P1-P2",
    0x6a88: "Referenced data not found",
    0x6a89: "File with the same FID already exists in the current folder",
    0x6a8a: "Folder with the same FID already existst in the current folder",
    0x6a8b: "Proprietary format not supported",
    0x6c00: "Response bytes still available (CAT)",
    0x6d00: "Instruction code not supported or invalid",
    0x6e00: "Class code not supported or invalid",
    0x6f00: "Command aborted more exact diagnosis not possible (e.g., operating system error)",
    0x6f01: "PIN is blocked",

    ################# UICC (ETSI 102 221, clause 10.2)
    0x9100: "Normal ending, Proactive command is waiting",
    0x9200: "Extra information concerning an ongoing data transfer session",
    0x9300: "USAT is bisy",

    ################# Warnings
    0x6200: "Warining: NVM left unchanged",
    0x6281: "Warining: part of returned data may be corrupted",
    0x6282: "Warining: end of file/record reached before reading Le bytes or unsuccessful search",
    0x6283: "Warining: selected file invalidated",
    0x6285: "Warining: selected file in termination state",
    0x62f1: "Warining: more data available",
    0x62f2: "Warining: More data available and proactive command pending",
    0x62f3: "Warining: Response data available",
    0x63f1: "Warining: more data expected",
    0x63f2: "Warining: more data expected and proactive command pending",
    0x63c0: "Warining: Verification attemps left",
    ################# Errors
    0x6400: "state of NVM unchanged",
    0x6500: "state of NVM changed",

    0x6800: "CLA not supported: no further info",
    0x6881: "CLA not supported: logical channel not supported",
    0x6882: "CLA not supported: SM not supported",
    0x6b00: "wrong parameters P1-P2",   
}

_BASE_HEX_PATTERN = bytes(range(256)).hex().upper()


def hex_pattern_generator(bytes_len:int, start_byte:int = 0) -> str:

    if bytes_len <= 0:
        return ""

    # Сдвигаем начало шаблона на нужный байт (1 байт = 2 hex-символа)
    offset = (start_byte & 0xFF) * 2
    shifted_pattern = _BASE_HEX_PATTERN[offset:] + _BASE_HEX_PATTERN[:offset]
    pattern_len = len(shifted_pattern)  # 512 символов

    bytes_len *= 2
    repeats = (bytes_len + pattern_len - 1) // pattern_len

    return (shifted_pattern * repeats)[:bytes_len]