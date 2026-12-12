# import sys
# from pathlib import Path
# sys.path.append(str(Path(__file__).resolve().parents[1]))

import socket
from base_client import BaseClass


class UDPClient(BaseClass):
    def __init__(self, host:str, port:int, timeout:float):
        self.host = host
        self.port = port
        self.socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        self.socket.settimeout(timeout)

    def _send(self, cmd:bytes):
        self.socket.send(cmd)
    
    def _receive(self) -> bytes:
        try:
            return self.socket.recv(260) # 260 - the maximum bytes the UDP interface is ready to accept
        except socket.timeout as exc:
            raise TimeoutError(f"{self.host}:{self.port} insn't available")
        except ConnectionResetError as exc:
            raise ConnectionError(f"{self.host}:{self.port} insn't available")

    
    def _connect(self):
        self.socket.connect((self.host, self.port))
        print(f"[INFO]: Connected to\n[INFO]: IP {self.host}\n[INFO]: Port {self.port}\n")


    def _disconnect(self):
        self.socket.close()
        print("[INFO]: Connection terminated\n")


    def __enter__(self):
        self._connect()
        return self


    def __exit__(self, exc_type, exc_val, exc_tb):
        self._disconnect()
        return False