import time
import serial
import serial.tools.list_ports

from base_client import BaseClass

class UARTClient(BaseClass):
    def __init__(self, port:str, baudrate:int = 115200, timeout:float = 5.0):
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self.ser: serial.Serial | None = None


    def _send(self, cmd: bytes, cmd_len:int=260):
        if not self.ser or not self.ser.is_open:
            raise ConnectionError(f"The port {self.port} isn't opened")

        header = cmd[0:5]
        self.ser.write(header)
        self.ser.flush()

        time.sleep(0.1)

        if header[4] != 0x00:
            self.ser.write(cmd[5:])
            self.ser.flush()


    def _receive(self, resp_len:int=260) -> bytes:
        if not self.ser or not self.ser.is_open:
            raise ConnectionError(f"The port {self.port} isn't opened")

        raw_len = self.ser.read(2)
        time.sleep(0.1)
        
        resp_len = int.from_bytes(raw_len, byteorder='little')
        return self.ser.read(resp_len)


    def _connect(self) -> None:
        if self.ser and self.ser.is_open:
            return
        try:
            self.ser = serial.Serial(
                port=self.port,
                baudrate=self.baudrate,
                bytesize=serial.EIGHTBITS,
                parity=serial.PARITY_NONE,
                stopbits=serial.STOPBITS_ONE,
                timeout=self.timeout
            )
            # sleep for a moment.
            time.sleep(0.1)
            self.ser.reset_input_buffer()
            self.ser.reset_output_buffer()
            print(f"[INFO]: connection with {self.port} at speedrate {self.baudrate} has been established")
        except serial.SerialException as e:
            print(f"[ERROR]: failed to open port {self.port}: {e}")
            raise


    def _disconnect(self):
        if self.ser and self.ser.is_open:
            self.ser.close()
            print(f"[INFO]: Port {self.port} has been closed")


    def __enter__(self):
        self._connect()
        return self


    def __exit__(self, exc_type, exc_val, exc_tb):
        self._disconnect()
        return False


    @staticmethod
    def list_available_ports() -> list[str]:
        """Display available COM-ports"""
        ports = serial.tools.list_ports.comports()
        return [port.device for port in ports]