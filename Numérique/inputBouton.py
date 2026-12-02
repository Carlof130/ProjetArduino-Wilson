import time
from machine import Pin

# Sur l'Arduino Nano ESP32, la broche D6 correspond au GPIO 9
# Pin.PULL_UP maintient la broche à 1 (HIGH) au repos, et passe à 0 (LOW) quand on appuie
bouton = Pin(21, Pin.IN, Pin.PULL_UP)

while True:
  if bouton.value() == 0:
    print("Bouton appuyé !")
  else:
    print("Relâché")

  # Petite pause pour éviter les rebonds électriques du bouton
  time.sleep_ms(100)
