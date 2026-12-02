import time
from machine import Pin

# Sur l'Arduino Nano ESP32, la broche D4 correspond au GPIO 7
led = Pin(7, Pin.OUT)

while True:
  led.value(1)  # Allume la LED
  time.sleep(0.5)  # Attend 0,5 seconde

  led.value(0)  # Éteint la LED
  time.sleep(0.5)  # Attend 0,5 seconde
