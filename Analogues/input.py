import time
from machine import ADC, Pin

# Sur l'Arduino Nano ESP32, la broche A0 correspond au GPIO 1
sensor_pin = ADC(Pin(7))

# Permet de lire toute la plage de tension jusqu'à 3.3V (au lieu de 1.1V par défaut)
sensor_pin.atten(ADC.ATTN_11DB)

while True:
  # Lecture de la valeur analogique (résolution 12 bits : de 0 à 4095)
  value = sensor_pin.read()

  # Affichage dans la console (équivalent de Serial.println)
  print(value)

  # Pause de 50 millisecondes (équivalent de delay(50))
  time.sleep_ms(50)
