import serial
import serial.tools.list_ports
import time
from threading import Thread
import queue
import random

class ArduinoCommunicator:
    def __init__(self, config):
        self.config = config
        self.serial_port = None
        self.connected = False
        self.data_queue = queue.Queue()
        self.simulation_mode = True  # Cambia a False con Arduino real
        
    def connect(self, port, baudrate=9600):
        """Conectar al puerto serial"""
        if self.simulation_mode:
            print(f"[MODO SIMULACIÓN] Conectado a {port}")
            self.connected = True
            return True
            
        try:
            self.serial_port = serial.Serial(
                port=port,
                baudrate=baudrate,
                timeout=1
            )
            time.sleep(2)
            self.connected = True
            
            self.reading = True
            self.read_thread = Thread(target=self.read_serial_thread)
            self.read_thread.daemon = True
            self.read_thread.start()
            
            return True
        except Exception as e:
            print(f"Error de conexión: {e}")
            return False
    
    def disconnect(self):
        """Desconectar puerto serial"""
        self.reading = False
        self.connected = False
        if self.serial_port and self.serial_port.is_open:
            self.serial_port.close()
        print("[SIMULACIÓN] Desconectado")
    
    def is_connected(self):
        """Verificar estado de conexión"""
        return self.connected
    
    def read_serial_thread(self):
        """Hilo para lectura continua del puerto serial"""
        while self.reading and self.serial_port and self.serial_port.is_open:
            try:
                if self.serial_port.in_waiting:
                    line = self.serial_port.readline().decode('utf-8').strip()
                    if line:
                        self.data_queue.put(line)
            except Exception as e:
                print(f"Error lectura serial: {e}")
                time.sleep(0.1)
    
    def read_data(self):
        """Leer datos del Arduino"""
        # Intentar leer datos reales primero
        try:
            if not self.data_queue.empty():
                data_str = self.data_queue.get_nowait()
                return self.parse_data(data_str)
        except queue.Empty:
            pass
        
        # Modo simulación
        if self.simulation_mode and self.connected:
            if random.random() > 0.7:  # 30% probabilidad de objeto
                x = random.uniform(8, 12)
                y = random.uniform(6, 9)
                z = random.uniform(15, 25)
                ancho = random.uniform(6, 9)
                altura = random.uniform(10, 14)
                
                simulated_data = f"OBJ:{x:.1f},{y:.1f},{z:.1f},{ancho:.1f},{altura:.1f};"
                print(f"[SIM] {simulated_data}")
                return self.parse_data(simulated_data)
            else:
                return self.parse_data("NO_OBJ;")
        
        return None
    
    def parse_data(self, data_str):
        """Parsear datos"""
        try:
            if data_str.startswith("OBJ:"):
                data_clean = data_str[4:-1]
                values = data_clean.split(',')
                
                if len(values) >= 5:
                    return {
                        'x': float(values[0]),
                        'y': float(values[1]),
                        'z': float(values[2]),
                        'width': float(values[3]),
                        'height': float(values[4]),
                        'detected': True,
                        'confidence': random.uniform(0.85, 0.98),
                        'timestamp': time.time()
                    }
            elif data_str == "NO_OBJ;":
                return {
                    'detected': False,
                    'confidence': 0.0,
                    'timestamp': time.time()
                }
        except Exception as e:
            print(f"Error parseando: {e}")
        
        return None
    
    def send_command(self, command):
        """Enviar comando al Arduino"""
        if self.is_connected():
            if self.simulation_mode:
                print(f"[SIM] Comando: {command}")
                return True
            try:
                self.serial_port.write(f"{command};".encode())
                return True
            except Exception as e:
                print(f"Error: {e}")
        return False
    
    def get_available_ports(self):
        """Obtener puertos COM disponibles"""
        if self.simulation_mode:
            return ["COM3", "COM4", "COM5", "COM6"]
        
        ports = serial.tools.list_ports.comports()
        return [port.device for port in ports]