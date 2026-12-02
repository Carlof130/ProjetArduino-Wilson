import time
from machine import Pin

# Sur l'Arduino Nano ESP32, la broche D2 correspond au GPIO 7
buzzer = Pin(7, Pin.OUT)

while True:
  buzzer.value(1)  # Active le buzzer (émet un bip)
  time.sleep(0.5)  # Sonne pendant 0,5 seconde

  buzzer.value(0)  # Coupe le buzzer (silence)
  time.sleep(0.5)  # Silence pendant 0,5 seconde
