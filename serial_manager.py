
# import serial
# import serial.tools.list_ports

# class SerialManager:
#     def __init__(self):
#         self.ser = None

#     @classmethod
#     def list_ports(cls):
#         return [port.device for port in serial.tools.list_ports.comports()]
    

#     def connect(self, port, baudrate, databits, parity, stopbits):
#         self.ser = serial.Serial(
#             port=port,
#             baudrate=baudrate,
#             bytesize=databits,
#             parity=parity,
#             stopbits=stopbits,
#             timeout=1
#         )

#     def disconnected(self):
#         self.ser.close()
#         self.ser = None
    
#     def is_connected(self):
#         return self.ser is not None and self.ser.is_open
    
#     def send(self, message: str):
#         if self.is_connected():
#             self.ser.write(message.encode("ascii") + b"\r\n")



import serial
import serial.tools.list_ports
from serial_rx_thread import SerialRxThread
from ASTM.astm import ACK, NAK

class SerialManager:

    def __init__(self):
        self.ser = None
        self.rx_thread = None

    @staticmethod
    def list_ports():
        ''' get list of COM porst avilable in this PC '''
        return [ port.device for port in serial.tools.list_ports.comports() ]

    
    def connect(self, port, baudrate, databits, parity, stopbits, on_rx, on_error):
        '''
        Docstring for connect
        
        :param port: serial port to use (COM3,COM4,...)
        :param baudrate: Communication speed (bits per second): 9600, ...
        :param databits: Number of data bits per character [5, 6, 7, 8] -> 8: Each character = 8 data bits
        :param parity: Error-checking bit '[ N': None, 'E' :Even, 'O': Odd]
        :param stopbits: End-of-character marker [1, 1.5, 2]
        --> most used options [COMn, 9600, 8, None, 1]
        :param on_rx: function adds received data to the log ( on data_received )
        :param on_error: function adds error to the log ( on error )
        '''
        self.ser = serial.Serial(
            port=port,
            baudrate=baudrate,
            bytesize=databits,
            parity=parity,
            stopbits=stopbits,
            timeout=1
        )

        # create OBJ from SerialRxThread with current SERIAL (ser)
        self.rx_thread = SerialRxThread(self.ser)
        # connect the Thread "data_received" to the update log func (on_rx)
        self.rx_thread.data_received.connect(on_rx)
        # connect the Thread "error" to the update log func (on_error)
        self.rx_thread.error.connect(on_error)
        # Start the thread and execute its "run()" -> "SerialRxThread.run()"
        self.rx_thread.start()

    # disconnect the thread & serial
    def disconnect(self):
        if self.rx_thread :
            self.rx_thread.stop()
            self.rx_thread = None
        
        if self.ser and self.ser.is_open:
            self.ser.close()
            self.ser = None

    # check if the serial is connected 
    def is_connected(self):
        return self.ser is not None and self.ser.is_open
    
    # send data from app to the serial device
    def send(self, message):
        '''
        Serial ports send bytes, not strings.
        "HELLO"   → string
        b"HELLO"  → bytes
        b"\r\n"   → CRLF → Enter

        '''
        if self.is_connected():
            self.ser.write(message.encode("ascii") + b"\r\n")
    
    def send_ack(self):
        if self.is_connected():
            self.ser.write(ACK)

    def send_nak(self):
        if self.is_connected():
            self.ser.write(NAK)
















