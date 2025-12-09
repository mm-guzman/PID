from data_processor import DataProcessor

processor = DataProcessor(config=None)

# Simulamos un dato fuera de rango
raw_data = {
    'x': 200,   # fuera de rango
    'y': -50,   # fuera de rango
    'z': 100,   # fuera de rango
    'width': 30,
    'height': 1,
    'detected': True
}

processed = processor.process(raw_data)

print("Entrada:", raw_data)
print("Salida procesada:", processed)
