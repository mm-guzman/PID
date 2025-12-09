import numpy as np
from collections import deque

class DataProcessor:
    def __init__(self, config):
        self.config = config
        self.history_size = 50
        self.x_history = deque(maxlen=self.history_size)
        self.y_history = deque(maxlen=self.history_size)
        self.z_history = deque(maxlen=self.history_size)
        
    def process(self, data):
        """Procesar datos crudos"""
        if not data:
            return None
        
        # Aplicar filtro de mediana si hay historial
        if data.get('detected', False):
            # Filtrar valores atípicos
            filtered_data = self.apply_filters(data)
            
            # Calcular confianza basada en consistencia
            confidence = self.calculate_confidence(filtered_data)
            filtered_data['confidence'] = confidence
            
            # Actualizar historial
            self.update_history(filtered_data)
            
            return filtered_data
        else:
            return data
    
    def apply_filters(self, data):
        """Aplicar filtros a los datos"""
        # Filtro de mediana para reducir ruido
        if len(self.x_history) > 2:
            data['x'] = np.median(list(self.x_history)[-3:] + [data['x']])
            data['y'] = np.median(list(self.y_history)[-3:] + [data['y']])
            data['z'] = np.median(list(self.z_history)[-3:] + [data['z']])
        
        # Validación de rangos plausibles
        data = self.validate_ranges(data)
        
        return data
    
    def validate_ranges(self, data):
        """Validar que los datos estén en rangos plausibles"""
        # Rangos operativos del sistema
        min_x, max_x = -20, 20  # cm
        min_y, max_y = 0, 30    # cm
        min_z, max_z = 5, 40    # cm
        min_w, max_w = 2, 15    # cm
        min_h, max_h = 5, 20    # cm
        
        # Validar cada valor
        data['x'] = max(min_x, min(data['x'], max_x))
        data['y'] = max(min_y, min(data['y'], max_y))
        data['z'] = max(min_z, min(data['z'], max_z))
        data['width'] = max(min_w, min(data['width'], max_w))
        data['height'] = max(min_h, min(data['height'], max_h))
        
        return data
    
    def calculate_confidence(self, data):
        """Calcular confianza en la medición"""
        confidence = 0.95  # Base
        
        # Reducir confianza si hay mucha variación
        if len(self.x_history) > 5:
            x_std = np.std(list(self.x_history))
            y_std = np.std(list(self.y_history))
            z_std = np.std(list(self.z_history))
            
            # Ajustar confianza basado en desviación estándar
            if x_std > 2 or y_std > 2 or z_std > 2:
                confidence *= 0.8
        
        return min(confidence, 1.0)
    
    def update_history(self, data):
        """Actualizar historial de mediciones"""
        self.x_history.append(data['x'])
        self.y_history.append(data['y'])
        self.z_history.append(data['z'])