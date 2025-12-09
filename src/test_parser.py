from arduino_com import ArduinoCommunicator

# Config de prueba (puede ser None)
arduino = ArduinoCommunicator(config=None)

# PRUEBA 1: Mensaje correcto OBJ
input_data = "OBJ:10.5,7.2,18.9,6.3,12.1;"
output = arduino.parse_data(input_data)

print("Entrada:", input_data)
print("Salida:", output)

# PRUEBA 2: Mensaje de NO_OBJ
input_data = "NO_OBJ;"
output = arduino.parse_data(input_data)

print("\nEntrada:", input_data)
print("Salida:", output)

# PRUEBA 3: Mensaje corrupto
input_data = "OBJ:BAD_DATA;"
output = arduino.parse_data(input_data)

print("\nEntrada:", input_data)
print("Salida (debe ser None):", output)
