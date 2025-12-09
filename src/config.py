import json
import os

class Config:
    def __init__(self):
        self.config_file = "config.json"
        self.default_config = {
            'serial_port': 'COM3',
            'baudrate': 9600,
            'update_interval': 200,  # ms
            'history_size': 50,
            'calibration': {
                'x_offset': 0.0,
                'y_offset': 0.0,
                'z_offset': 0.0,
                'scale_factor': 1.0
            },
            'alerts': {
                'min_confidence': 0.8,
                'position_tolerance': 3.0,  # mm
                'dimension_tolerance': 0.05  # 5%
            },
            'display': {
                'theme': 'light',
                'language': 'es',
                'auto_save': True,
                'save_interval': 300  # segundos
            }
        }
        self.config = self.load_config()
    
    def load_config(self):
        """Cargar configuración desde archivo"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except:
                return self.default_config
        else:
            return self.default_config
    
    def save_config(self):
        """Guardar configuración en archivo"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
            return True
        except Exception as e:
            print(f"Error guardando configuración: {e}")
            return False
    
    def get(self, key, default=None):
        """Obtener valor de configuración"""
        keys = key.split('.')
        value = self.config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key, value):
        """Establecer valor de configuración"""
        keys = key.split('.')
        config_ref = self.config
        
        for k in keys[:-1]:
            if k not in config_ref:
                config_ref[k] = {}
            config_ref = config_ref[k]
        
        config_ref[keys[-1]] = value
        self.save_config()