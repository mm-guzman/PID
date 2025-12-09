# main.py
import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QMessageBox
from PyQt5.QtCore import QTimer
from src.gui import MainWindow
from src.arduino_com import ArduinoCommunicator
from src.data_processor import DataProcessor
from src.logger import DataLogger
from src.config import Config

class SistemaPercepcionApp:
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.config = Config()
        
        # Inicializar componentes
        self.arduino = ArduinoCommunicator(self.config)
        self.processor = DataProcessor(self.config)
        self.logger = DataLogger(self.config)
        
        #ventana principal
        self.main_window = MainWindow(self.arduino, self.processor, self.logger, self.config)
        
        # Configurar timer para actualización en tiempo real
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_data)
        self.timer.start(200)  # Actualizar cada 200ms
        
    def update_data(self):
        """Actualizar datos en tiempo real"""
        # Permitir lectura cuando estemos en modo simulación incluso si no hay Arduino conectado
        if self.arduino.is_connected() or getattr(self.arduino, 'simulation_mode', False):
            # Leer datos (reales o simulados)
            data = self.arduino.read_data()
            if data:
                # Respetar control de inicio/pausa desde la GUI
                if not getattr(self.main_window, 'running', True):
                    return

                # Procesar datos
                processed_data = self.processor.process(data)

                if processed_data:
                    # Actualizar interfaz
                    self.main_window.update_display(processed_data)

                    # Registrar datos
                    self.logger.log(processed_data)

                    # Verificar alertas
                    self.check_alerts(processed_data)
    
    def check_alerts(self, data):
        """Verificar condiciones de alerta"""
        if data.get('detected', False):
            if data.get('confidence', 0) < 0.8:
                self.main_window.show_alert("Baja confianza en detección")
    
    def run(self):
        """Ejecutar aplicación"""
        self.main_window.show()
        return self.app.exec_()

if __name__ == "__main__":
    app = SistemaPercepcionApp()
    sys.exit(app.run())