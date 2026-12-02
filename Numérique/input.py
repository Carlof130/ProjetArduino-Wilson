import time
from machine import Pin

# Configuration des broches (numérotation GPIO de l'Arduino Nano ESP32)
led = Pin(48, Pin.OUT)  # D13 = GPIO 48 (LED intégrée)
button_pin = Pin(7, Pin.IN)  # D3 = GPIO 7 (capteur magnétique)

while True:
  # Lecture de l'état du capteur (1 = HIGH, 0 = LOW)
  val = button_pin.value()

  if val == 1:
    led.value(1)  # Allume la LED (HIGH)
  else:
    led.value(0)  # Éteint la LED (LOW)

  # Courte pause pour éviter de saturer le processeur
  time.sleep_ms(10)
