import time
import framebuf
from machine import ADC, Pin, SoftI2C


# --- 1. Pilote intégré pour l'écran OLED SSD1306 ---
class SSD1306_I2C(framebuf.FrameBuffer):

  def __init__(self, width, height, i2c, addr=0x3C):
    self.width = width
    self.height = height
    self.i2c = i2c
    self.addr = addr
    self.pages = self.height // 8
    self.buffer = bytearray(self.pages * self.width)
    self.temp = bytearray(2)
    self.write_list = [b"\x40", None]
    super().__init__(self.buffer, self.width, self.height, framebuf.MONO_VLSB)
    for cmd in (
        0xAE,
        0x20,
        0x00,
        0x40,
        0xA1,
        0xA8,
        self.height - 1,
        0xC8,
        0xD3,
        0x00,
        0xDA,
        0x02 if self.width > 2 * self.height else 0x12,
        0xD5,
        0x80,
        0xD9,
        0xF1,
        0xDB,
        0x30,
        0x81,
        0xFF,
        0xA4,
        0xA6,
        0xAD,
        0x30,
        0x8D,
        0x14,
        0xAF,
    ):
      self.write_cmd(cmd)
    self.fill(0)
    self.show()

  def write_cmd(self, cmd):
    self.temp[0] = 0x80
    self.temp[1] = cmd
    self.i2c.writeto(self.addr, self.temp)

  def show(self):
    for cmd in (0x21, 0, self.width - 1, 0x22, 0, self.pages - 1):
      self.write_cmd(cmd)
    self.write_list[1] = self.buffer
    self.i2c.writevto(self.addr, self.write_list)


# --- 2. Configuration des composants (broches séparées) ---
capteur_lumiere = ADC(Pin(1))  # Broche A0 (GPIO 1)
capteur_lumiere.atten(ADC.ATTN_11DB)  # Plage 0 - 3.3V (valeur de 0 à 4095)

capteur_magnetique = Pin(5, Pin.IN)  # Broche D2 (GPIO 5)
led_veilleuse = Pin(6, Pin.OUT)  # Broche D3 (GPIO 6)
led_interne = Pin(48, Pin.OUT)  # LED intégrée (GPIO 48)
buzzer = Pin(7, Pin.OUT)  # Broche D4 (GPIO 7)
bouton = Pin(21, Pin.IN, Pin.PULL_UP)  # Broche D10 (GPIO 21)

# Initialisation de l'écran OLED
i2c = SoftI2C(scl=Pin(12), sda=Pin(11))  # A5 (12), A4 (11)
oled = SSD1306_I2C(128, 32, i2c)

# --- 3. Variables de la veilleuse ---
MODES = ["AUTO", "ON", "OFF"]
index_mode = 0
SEUIL_NUIT = 1500  # Ajustez cette valeur selon votre capteur (0 = noir, 4095 = très clair)
dernier_etat_bouton = 1


def bip_court():
  buzzer.value(1)
  time.sleep_ms(50)
  buzzer.value(0)


# --- 4. Boucle principale ---
while True:
  # Lecture des capteurs
  luminosite = capteur_lumiere.read()
  aimant_detecte = capteur_magnetique.value()
  etat_bouton = bouton.value()

  # Gestion de l'appui sur le bouton pour changer de mode
  if etat_bouton == 0 and dernier_etat_bouton == 1:
    index_mode = (index_mode + 1) % len(MODES)
    bip_court()
    time.sleep_ms(150)  # Anti-rebond
  dernier_etat_bouton = etat_bouton

  mode_actuel = MODES[index_mode]

  # Indicateur LED interne si un aimant est détecté
  led_interne.value(aimant_detecte)

  # Logique d'allumage de la veilleuse
  if aimant_detecte == 1:
    # Si l'aimant est présent (ex: couvercle fermé), on éteint par sécurité
    veilleuse_allumee = False
    raison = "Aimant actif"
  elif mode_actuel == "ON":
    veilleuse_allumee = True
    raison = "Manuel ON"
  elif mode_actuel == "OFF":
    veilleuse_allumee = False
    raison = "Manuel OFF"
  else:  # Mode AUTO
    if luminosite < SEUIL_NUIT:
      veilleuse_allumee = True
      raison = "Nuit detectee"
    else:
      veilleuse_allumee = False
      raison = "Jour detecte"

  # Application sur la LED de la veilleuse
  led_veilleuse.value(1 if veilleuse_allumee else 0)

  # Mise à jour de l'écran OLED
    # Mise à jour de l'écran OLED sécurisée
  try:
    oled.fill(0)
    oled.text(
        f"Mode: {mode_actuel} [{'ON' if veilleuse_allumee else 'OFF'}]", 0, 0
    )
    oled.text(f"Lum: {luminosite}/4095", 0, 12)
    oled.text(raison, 0, 24)
    oled.show()
  except OSError:
    print("Erreur de communication avec l'écran OLED (vérifiez les fils)")

  time.sleep_ms(50)
