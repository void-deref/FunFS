import sys
from pathlib import Path
sys.path.append(str(Path(__file__).resolve().parents[1]))

import socket
import time
from utils import bytes_to_hex, hex_to_bytes, SW_list



class UDPServer:
    def __init__(self, ip:str, port:int):
        self.ip = ip
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def apdu_plain(self, cmd:str|list, exp_sw1:int|None=None, exp_sw2:int|None=None, cmd_name:str=None):
        if isinstance(cmd, str):
            cmd = hex_to_bytes(cmd)

        if len(cmd) == 4:
            cmd.append(0)

        if cmd_name:
            print(f'\nCommand: {cmd_name}')

        self.__parse_cdata(cmd)
        
        cmd       = bytearray(cmd)
        startTime = time.time()
        self.socket.send(cmd)
        resp      = self.socket.recv(261)
        duration  = time.time() - startTime

        sw1, sw2 = self.__parse_rdata(resp)
        print(f'duration: {str(round(duration, 2))}\n')

        is_sw1_mismatch = (exp_sw1 is not None and sw1 != exp_sw1)
        is_sw2_mismatch = (exp_sw2 is not None and sw2 != exp_sw2)
        if is_sw1_mismatch or is_sw2_mismatch:
            exp_sw1_str = f'{exp_sw1:02x}' if exp_sw1 is not None else 'xx'
            exp_sw2_str = f'{exp_sw2:02x}' if exp_sw2 is not None else 'xx'
            description, info_text = self.__parse_sw(sw1, sw2)

            raise ValueError(f"\n\nCard response error: {description} {info_text}"
                                        f"\nexpected: {exp_sw1_str}{exp_sw2_str} "
                                        f"\ngot:      {sw1:02x}{sw2:02x} ")


    def __parse_cdata(self, cmd:list):
        str_cmd   = f"{bytes_to_hex(cmd[0:2])} {bytes_to_hex(cmd[2:4])}"
        str_cmd  += " "  + bytes_to_hex(cmd[4:5])
        if len(cmd) > 5:
            str_cmd += " " + bytes_to_hex(cmd[5:])
        print(f">> {str_cmd}")


    def __parse_rdata(self, resp:bytes):
        resp = list(resp)

        sw1, sw2 = resp[-2:]
        description, info_text = self.__parse_sw(sw1, sw2)

        if len(resp) > 2:
            print(f'<< {bytes_to_hex(resp)}')
        print(f'<< {sw1:02x}{sw2:02x} [{description}{info_text}]')

        return sw1, sw2


    def __parse_sw(self, sw1:int, sw2:int) -> tuple[str, str]:
        sw1sw2 = (sw1 << 8) | sw2
        
        if sw1 in (0x61, 0x6C):
            sw1sw2 &= 0xFF00
            info_text = f' ({sw2} bytes remaining)'
        elif sw1 == 0x63:
            sw1sw2 &= 0xFFF0
            info_text = f' ({sw2 & 0x0F} attempts left)'
        else:
            info_text = ''
            
        description = SW_list.get(sw1sw2, 'To be classified')
        return description, info_text


    def __connect(self):
        print(f"[INFO]: Connected to\n[INFO]: IP {self.ip}\n[INFO]: Port {self.port}\n")
        self.socket.connect((self.ip, self.port))


    def __disconnect(self):
        print("[INFO]: Connection terminated\n")
        self.socket.close()


    def __enter__(self):
        self.__connect()
        return self


    def __exit__(self, exc_type, exc_val, exc_tb):
        self.__disconnect()
        return False