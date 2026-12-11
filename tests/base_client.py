# import sys
# from pathlib import Path
# sys.path.append(str(Path(__file__).resolve().parents[1]))

from abc import ABC, abstractmethod
import time
from utils import bytes_to_hex, hex_to_bytes, SW_list

TEST_UART = True
client_config = {}

if TEST_UART:
    client_config = {"protocol": "uart", "port": "COM3", "baudrate": 115200, "timeout":5.0}
else: # UDP
    client_config = {"protocol": "udp", "host": "127.0.0.1", "port": 8485}

class BaseClass(ABC):
    
    def apdu_plain(self,cmd:str|list, exp_sw1:int|None=None, exp_sw2:int|None=None, cmd_name:str=None):
        if isinstance(cmd, str):
            cmd = hex_to_bytes(cmd)

        if len(cmd) == 4:
            cmd.append(0)

        if cmd_name:
            print(f'\nCommand: {cmd_name}')

        self._parse_cdata(cmd)
        
        cmd       = bytearray(cmd)
        startTime = time.time()
        self._send(cmd)
        resp      = self._receive()
        duration  = time.time() - startTime

        sw1, sw2 = self._parse_rdata(resp)
        print(f'duration: {str(round(duration, 2))}\n')

        is_sw1_mismatch = (exp_sw1 is not None and sw1 != exp_sw1)
        is_sw2_mismatch = (exp_sw2 is not None and sw2 != exp_sw2)
        if is_sw1_mismatch or is_sw2_mismatch:
            exp_sw1_str = f'{exp_sw1:02x}' if exp_sw1 is not None else 'xx'
            exp_sw2_str = f'{exp_sw2:02x}' if exp_sw2 is not None else 'xx'
            description, info_text = self._parse_sw(sw1, sw2)

            raise ValueError(f"\n\nCard response error: {description} {info_text}"
                                        f"\nexpected: {exp_sw1_str}{exp_sw2_str} "
                                        f"\ngot:      {sw1:02x}{sw2:02x} ")

    def _parse_cdata(self, cmd:list):
        str_cmd   = f"{bytes_to_hex(cmd[0:2])} {bytes_to_hex(cmd[2:4])}"
        str_cmd  += " "  + bytes_to_hex(cmd[4:5])
        if len(cmd) > 5:
            str_cmd += " " + bytes_to_hex(cmd[5:])
        print(f">> {str_cmd}")


    def _parse_rdata(self, resp:bytes):
        resp = list(resp)

        sw1, sw2 = resp[-2:]
        description, info_text = self._parse_sw(sw1, sw2)

        if len(resp) > 2:
            print(f'<< {bytes_to_hex(resp[:-2])}')
        print(f'<< {sw1:02x}{sw2:02x} [{description}{info_text}]')

        return sw1, sw2


    def _parse_sw(self, sw1:int, sw2:int) -> tuple[str, str]:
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


    def __enter__(self):
        self._connect()
        return self


    def __exit__(self, exc_type, exc, tb):
        self._disconnect()


    @abstractmethod
    def _send(self, cmd:bytes):
        pass


    @abstractmethod
    def _receive(self) -> bytes:
        pass

    
    @abstractmethod
    def _connect(self):
        pass


    @abstractmethod
    def _disconnect(self):
        pass
