# src/logger.py
import csv
import json
import os
from datetime import datetime
import pandas as pd

class DataLogger:
    def __init__(self, config):
        self.config = config
        self.log_file = None
        self.csv_writer = None
        self.setup_logging()
        
    def setup_logging(self):
        """Configurar sistema de logging"""
        # Crear directorio de logs si no existe
        log_dir = "data/logs"
        if not os.path.exists(log_dir):
            os.makedirs(log_dir)
        
        # Crear archivo de log con timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.log_file = f"{log_dir}/percepcion_{timestamp}.csv"
        
        # Crear archivo CSV con encabezados
        with open(self.log_file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([
                'timestamp', 'x', 'y', 'z', 
                'width', 'height', 'confidence',
                'detected'
            ])
    
    def log(self, data):
        """Registrar datos en archivo"""
        if not data:
            return
        
        try:
            with open(self.log_file, 'a', newline='') as f:
                writer = csv.writer(f)
                writer.writerow([
                    datetime.now().isoformat(),
                    data.get('x', 0),
                    data.get('y', 0),
                    data.get('z', 0),
                    data.get('width', 0),
                    data.get('height', 0),
                    data.get('confidence', 0),
                    data.get('detected', False)
                ])
        except Exception as e:
            print(f"Error escribiendo log: {e}")
    
    def export_data(self, start_time=None, end_time=None):
        """Exportar datos en diferentes formatos"""
        try:
            # Leer datos del archivo CSV
            df = pd.read_csv(self.log_file)
            
            # Filtrar por rango de tiempo si se especifica
            if start_time and end_time:
                df = df[(df['timestamp'] >= start_time) & (df['timestamp'] <= end_time)]
            
            # Exportar a diferentes formatos
            export_dir = "data/exports"
            if not os.path.exists(export_dir):
                os.makedirs(export_dir)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            
            # CSV
            csv_file = f"{export_dir}/export_{timestamp}.csv"
            df.to_csv(csv_file, index=False)
            
            # JSON
            json_file = f"{export_dir}/export_{timestamp}.json"
            df.to_json(json_file, orient='records', indent=2)
            
            return csv_file, json_file
            
        except Exception as e:
            print(f"Error exportando datos: {e}")
            return None, None
    
    def generate_report(self):
        """Generar reporte estadístico"""
        try:
            df = pd.read_csv(self.log_file)
            
            report = {
                'total_mediciones': len(df),
                'detecciones_exitosas': df['detected'].sum(),
                'tasa_deteccion': df['detected'].mean() * 100,
                'promedio_x': df['x'].mean(),
                'promedio_y': df['y'].mean(),
                'promedio_z': df['z'].mean(),
                'desviacion_x': df['x'].std(),
                'desviacion_y': df['y'].std(),
                'desviacion_z': df['z'].std(),
                'confianza_promedio': df['confidence'].mean() * 100
            }
            
            # Guardar reporte
            report_dir = "data/reports"
            if not os.path.exists(report_dir):
                os.makedirs(report_dir)
            
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            report_file = f"{report_dir}/report_{timestamp}.json"
            
            with open(report_file, 'w') as f:
                json.dump(report, f, indent=2)
            
            return report, report_file
            
        except Exception as e:
            print(f"Error generando reporte: {e}")
            return None, None