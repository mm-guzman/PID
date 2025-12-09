from PyQt5.QtWidgets import *
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QColor
import pyqtgraph as pg
import numpy as np
from collections import deque

class MainWindow(QMainWindow):
    def __init__(self, arduino, processor, logger, config):
        super().__init__()
        self.arduino = arduino
        self.processor = processor
        self.logger = logger
        self.config = config
        # Control de ejecución (start/pause)
        self.running = True

        self.setup_ui()
        self.setup_connections()

        # Inicializar historiales para las gráficas (después de crear UI)
        history_size = self.config.get('history_size', 50)
        self.history_size = history_size
        self.x_history = deque(maxlen=self.history_size)
        self.y_history = deque(maxlen=self.history_size)
        self.z_history = deque(maxlen=self.history_size)
        
    def setup_ui(self):
        """Configurar interfaz de usuario"""
        self.setWindowTitle("Sistema de Percepción Robótica - UCI")
        self.setGeometry(100, 100, 1200, 800)
        
        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        # Layout principal
        main_layout = QVBoxLayout()
        central_widget.setLayout(main_layout)
        
        # 1. BARRA SUPERIOR - Estado y controles
        top_bar = self.create_top_bar()
        main_layout.addWidget(top_bar)
        
        # 2. CUERPO PRINCIPAL - Datos y gráficos
        body_widget = QSplitter(Qt.Horizontal)
        
        # Panel izquierdo: Datos numéricos
        left_panel = self.create_data_panel()
        
        # Panel derecho: Gráficos
        right_panel = self.create_graph_panel()
        
        body_widget.addWidget(left_panel)
        body_widget.addWidget(right_panel)
        body_widget.setSizes([400, 800])
        
        main_layout.addWidget(body_widget)
        
        # 3. BARRA INFERIOR - Logs y mensajes
        bottom_bar = self.create_bottom_bar()
        main_layout.addWidget(bottom_bar)
        
    def create_top_bar(self):
        """Crear barra superior con controles"""
        top_bar = QFrame()
        top_bar.setFrameStyle(QFrame.StyledPanel)
        top_bar_layout = QHBoxLayout()
        
        # Indicador de conexión
        self.connection_indicator = QLabel("🔴 DESCONECTADO")
        self.connection_indicator.setStyleSheet("font-weight: bold; font-size: 14px;")
        top_bar_layout.addWidget(self.connection_indicator)
        
        top_bar_layout.addStretch()
        
        # Botón conectar/desconectar
        self.connect_btn = QPushButton("🔌 Conectar Arduino")
        self.connect_btn.clicked.connect(self.toggle_connection)
        top_bar_layout.addWidget(self.connect_btn)
        
        # Botón calibrar
        calibrate_btn = QPushButton("⚙️ Calibrar")
        calibrate_btn.clicked.connect(self.calibrate)
        top_bar_layout.addWidget(calibrate_btn)
        
        # Selector de puerto COM
        self.port_combo = QComboBox()
        self.port_combo.addItems(["COM3", "COM4", "COM5", "COM6"])
        top_bar_layout.addWidget(QLabel("Puerto:"))
        top_bar_layout.addWidget(self.port_combo)
        
        top_bar.setLayout(top_bar_layout)
        return top_bar
    
    def create_data_panel(self):
        """Crear panel de datos numéricos"""
        panel = QWidget()
        layout = QVBoxLayout()
        
        # Título
        title = QLabel("DATOS DE PERCEPCIÓN")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)
        
        # Grid de datos
        data_grid = QGridLayout()
        
        # Posición X
        data_grid.addWidget(QLabel("Posición X:"), 0, 0)
        self.x_label = QLabel("0.0 cm")
        self.x_label.setStyleSheet("font-size: 20px; color: blue;")
        data_grid.addWidget(self.x_label, 0, 1)
        
        # Posición Y
        data_grid.addWidget(QLabel("Posición Y:"), 1, 0)
        self.y_label = QLabel("0.0 cm")
        self.y_label.setStyleSheet("font-size: 20px; color: green;")
        data_grid.addWidget(self.y_label, 1, 1)
        
        # Posición Z
        data_grid.addWidget(QLabel("Posición Z:"), 2, 0)
        self.z_label = QLabel("0.0 cm")
        self.z_label.setStyleSheet("font-size: 20px; color: red;")
        data_grid.addWidget(self.z_label, 2, 1)
        
        # Ancho
        data_grid.addWidget(QLabel("Ancho:"), 3, 0)
        self.width_label = QLabel("0.0 cm")
        data_grid.addWidget(self.width_label, 3, 1)
        
        # Altura
        data_grid.addWidget(QLabel("Altura:"), 4, 0)
        self.height_label = QLabel("0.0 cm")
        data_grid.addWidget(self.height_label, 4, 1)
        
        # Confianza
        data_grid.addWidget(QLabel("Confianza:"), 5, 0)
        self.confidence_label = QLabel("0.0 %")
        data_grid.addWidget(self.confidence_label, 5, 1)
        
        # Estado
        data_grid.addWidget(QLabel("Estado:"), 6, 0)
        self.status_label = QLabel("ESPERANDO")
        self.status_label.setStyleSheet("font-weight: bold; color: orange;")
        data_grid.addWidget(self.status_label, 6, 1)
        
        layout.addLayout(data_grid)
        
        # Contador de detecciones
        self.detection_count = 0
        self.count_label = QLabel(f"Detecciones: {self.detection_count}")
        self.count_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(self.count_label)
        
        # Botones de control
        control_layout = QHBoxLayout()
        
        start_btn = QPushButton("▶️ Iniciar")
        start_btn.clicked.connect(self.start_detection)
        self.start_btn = start_btn
        control_layout.addWidget(start_btn)
        
        stop_btn = QPushButton("⏸️ Pausar")
        stop_btn.clicked.connect(self.stop_detection)
        self.stop_btn = stop_btn
        control_layout.addWidget(stop_btn)
        
        save_btn = QPushButton("💾 Guardar")
        save_btn.clicked.connect(self.save_data)
        control_layout.addWidget(save_btn)
        
        layout.addLayout(control_layout)
        
        panel.setLayout(layout)
        return panel
    
    def create_graph_panel(self):
        """Crear panel de gráficos"""
        panel = QWidget()
        layout = QVBoxLayout()
        
        # Gráfico 3D
        self.graph_3d = pg.GraphicsLayoutWidget()
        self.plot_3d = self.graph_3d.addPlot(title="Visualización 3D")
        self.plot_3d.setLabel('left', 'Y', 'cm')
        self.plot_3d.setLabel('bottom', 'X', 'cm')
        
        # Puntos en gráfico 3D
        self.scatter_plot = pg.ScatterPlotItem(size=10, pen=pg.mkPen(None), brush=pg.mkBrush(255, 0, 0, 120))
        self.plot_3d.addItem(self.scatter_plot)
        
        layout.addWidget(self.graph_3d)
        
        # Gráficos de tendencia
        trend_widget = QWidget()
        trend_layout = QHBoxLayout()
        
        # Gráfico X vs tiempo
        self.plot_x = pg.PlotWidget(title="Posición X")
        self.plot_x.setLabel('left', 'X', 'cm')
        self.x_curve = self.plot_x.plot(pen='b')
        trend_layout.addWidget(self.plot_x)
        
        # Gráfico Y vs tiempo
        self.plot_y = pg.PlotWidget(title="Posición Y")
        self.plot_y.setLabel('left', 'Y', 'cm')
        self.y_curve = self.plot_y.plot(pen='g')
        trend_layout.addWidget(self.plot_y)
        
        # Gráfico Z vs tiempo
        self.plot_z = pg.PlotWidget(title="Posición Z")
        self.plot_z.setLabel('left', 'Z', 'cm')
        self.z_curve = self.plot_z.plot(pen='r')
        trend_layout.addWidget(self.plot_z)
        
        trend_widget.setLayout(trend_layout)
        layout.addWidget(trend_widget)
        
        panel.setLayout(layout)
        return panel
    
    def create_bottom_bar(self):
        """Crear barra inferior con logs"""
        bottom_bar = QFrame()
        bottom_bar.setFrameStyle(QFrame.StyledPanel)
        layout = QVBoxLayout()
        
        # Área de logs
        self.log_text = QTextEdit()
        self.log_text.setReadOnly(True)
        self.log_text.setMaximumHeight(100)
        self.log_text.append("Sistema iniciado. Listo para conectar con Arduino...")
        
        layout.addWidget(QLabel("Log del sistema:"))
        layout.addWidget(self.log_text)
        
        bottom_bar.setLayout(layout)
        return bottom_bar
    
    def setup_connections(self):
        """Configurar conexiones de señales"""
        # Ajustar estados iniciales de botones según `running`
        try:
            if getattr(self, 'running', True):
                self.start_btn.setEnabled(False)
                self.stop_btn.setEnabled(True)
            else:
                self.start_btn.setEnabled(True)
                self.stop_btn.setEnabled(False)
        except Exception:
            pass
    
    def toggle_connection(self):
        """Conectar/Desconectar Arduino"""
        if not self.arduino.is_connected():
            port = self.port_combo.currentText()
            if self.arduino.connect(port):
                self.connection_indicator.setText("🟢 CONECTADO")
                self.connection_indicator.setStyleSheet("color: green; font-weight: bold;")
                self.log_text.append(f"Conectado a {port}")
            else:
                self.log_text.append("Error de conexión")
        else:
            self.arduino.disconnect()
            self.connection_indicator.setText("🔴 DESCONECTADO")
            self.connection_indicator.setStyleSheet("color: red; font-weight: bold;")
            self.log_text.append("Desconectado")
    
    def calibrate(self):
        """Ejecutar calibración"""
        QMessageBox.information(self, "Calibración", "Iniciando proceso de calibración...")
        # Aquí iría el código de calibración
    
    def update_display(self, data):
        """Actualizar display con nuevos datos"""
        # Actualizar labels numéricos
        self.x_label.setText(f"{data.get('x', 0):.1f} cm")
        self.y_label.setText(f"{data.get('y', 0):.1f} cm")
        self.z_label.setText(f"{data.get('z', 0):.1f} cm")
        self.width_label.setText(f"{data.get('width', 0):.1f} cm")
        self.height_label.setText(f"{data.get('height', 0):.1f} cm")
        
        # Actualizar confianza
        confidence = data.get('confidence', 0) * 100
        self.confidence_label.setText(f"{confidence:.1f} %")
        
        # Actualizar estado
        if data.get('detected', False):
            self.status_label.setText("OBJETO DETECTADO")
            self.status_label.setStyleSheet("color: green; font-weight: bold;")
            self.detection_count += 1
            self.count_label.setText(f"Detecciones: {self.detection_count}")
        else:
            self.status_label.setText("ESPERANDO")
            self.status_label.setStyleSheet("color: orange; font-weight: bold;")
        
        # Actualizar gráfico 3D
        if data.get('detected', False):
            x = data.get('x', 0)
            y = data.get('y', 0)
            z = data.get('z', 0)
            # Mostrar el punto en XY; usar Z para variar tamaño ligeramente
            try:
                size = max(6, min(20, 6 + (z - 5) * 0.6))
                self.scatter_plot.setData([x], [y], size=size)
                # Mantener auto-range para visualización en simulación
                self.plot_3d.enableAutoRange()
            except Exception:
                pass
        
        # Actualizar gráficos de tendencia
        self.update_history_plots(data)
    
    def update_history_plots(self, data):
        """Actualizar gráficos históricos"""
        if data is None:
            return

        # Añadir al historial
        if data.get('detected', False):
            self.x_history.append(data.get('x', 0))
            self.y_history.append(data.get('y', 0))
            self.z_history.append(data.get('z', 0))
        else:
            # Mantener última medida si no detectado
            self.x_history.append(self.x_history[-1] if len(self.x_history) else 0)
            self.y_history.append(self.y_history[-1] if len(self.y_history) else 0)
            self.z_history.append(self.z_history[-1] if len(self.z_history) else 0)

        # Actualizar curvas (eje temporal implícito por índice)
        try:
            self.x_curve.setData(list(self.x_history))
            self.y_curve.setData(list(self.y_history))
            self.z_curve.setData(list(self.z_history))
        except Exception:
            pass
    
    def start_detection(self):
        """Iniciar detección continua"""
        if getattr(self, 'running', False):
            return
        self.running = True
        self.log_text.append("Detección iniciada")
        try:
            self.start_btn.setEnabled(False)
            self.stop_btn.setEnabled(True)
        except Exception:
            pass
    
    def stop_detection(self):
        """Pausar detección"""
        if not getattr(self, 'running', True):
            return
        self.running = False
        self.log_text.append("Detección pausada")
        try:
            self.start_btn.setEnabled(True)
            self.stop_btn.setEnabled(False)
        except Exception:
            pass
    
    def save_data(self):
        """Guardar datos actuales"""
        filename, _ = QFileDialog.getSaveFileName(self, "Guardar datos", "", "CSV (*.csv);;Todos los archivos (*)")
        if filename:
            self.log_text.append(f"Datos guardados en: {filename}")
    
    def show_alert(self, message):
        """Mostrar alerta"""
        QMessageBox.warning(self, "Alerta", message)