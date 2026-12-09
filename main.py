import framebuf
from machine import ADC, PWM, Pin, SoftI2C
import time

# --- CONSTANTES DE CONFIGURATION ---
BROCHE_LUMIERE = 1  # A0 (Analogique)
BROCHE_AIMANT = 5  # D2 (Numérique)
BROCHE_LED_PWM = 6  # D3 (Sortie PWM)
BROCHE_BUZZER = 7  # D4 (Sortie Numérique)
BROCHE_BOUTON = 21  # D10 (Entrée Pull-Up)
BROCHE_SCK = 12  # A5 (I2C)
BROCHE_SDA = 11  # A4 (I2C)

SEUIL_NUIT = 1800  # Seuil d'activation (0 à 4095)
SEUIL_MIN_ERR = 10  # En dessous = court-circuit / capteur débranché
SEUIL_MAX_ERR = 4085  # Au-dessus = capteur saturé / débranché
DELAI_ANTI_REBOND = 200  # ms
DELAI_AFFICHAGE = 150  # ms (rafraîchissement écran)
DUREE_BIP = 60  # ms


# --- PILOTE ÉCRAN OLED ---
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
    self.init_display()

  def init_display(self):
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


# --- CLASSE PRINCIPALE DU SYSTÈME ---
class VeilleuseIntelligente:

  def __init__(self):
    # Capteurs
    self.capteur_lum = ADC(Pin(BROCHE_LUMIERE))
    self.capteur_lum.atten(ADC.ATTN_11DB)
    self.capteur_aimant = Pin(BROCHE_AIMANT, Pin.IN)
    self.bouton = Pin(BROCHE_BOUTON, Pin.IN, Pin.PULL_UP)

    # Actionneurs
    self.led_pwm = PWM(Pin(BROCHE_LED_PWM))
    self.led_pwm.freq(1000)
    self.buzzer = Pin(BROCHE_BUZZER, Pin.OUT)

    # Écran I2C avec gestion d'absence au démarrage
    self.i2c = SoftI2C(scl=Pin(BROCHE_SCK), sda=Pin(BROCHE_SDA))
    self.oled = None
    self.connecter_oled()

    # États du système
    self.modes = ["AUTO", "ON", "OFF"]
    self.index_mode = 0
    self.luminosite = 0
    self.aimant_actif = False
    self.intensite_led = 0  # 0 à 100 %
    self.message_etat = "Initialisation"
    self.erreur_capteur = False

    # Chronomètres non bloquants (ticks_ms)
    maintenant = time.ticks_ms()
    self.dernier_clic = maintenant
    self.dernier_affichage = maintenant
    self.fin_bip = 0
    self.dernier_etat_bouton = 1

  def connecter_oled(self):
    try:
      self.oled = SSD1306_I2C(128, 32, self.i2c)
    except OSError:
      self.oled = None

  def declencher_bip(self, duree=DUREE_BIP):
    self.buzzer.value(1)
    self.fin_bip = time.ticks_add(time.ticks_ms(), duree)

  def gerer_buzzer(self, maintenant):
    if self.buzzer.value() == 1 and time.ticks_diff(maintenant, self.fin_bip) >= 0:
      self.buzzer.value(0)

  def lire_capteurs(self):
    # Moyenne sur 5 lectures pour filtrer le bruit analogique
    total = 0
    for _ in range(5):
      total += self.capteur_lum.read()
    self.luminosite = total // 5

    # Détection d'anomalie (capteur débranché ou hors plage)
    if self.luminosite <= SEUIL_MIN_ERR or self.luminosite >= SEUIL_MAX_ERR:
      self.erreur_capteur = True
    else:
      self.erreur_capteur = False

    self.aimant_actif = self.capteur_aimant.value() == 1

  def gerer_bouton(self, maintenant):
    etat_actuel = self.bouton.value()
    if etat_actuel == 0 and self.dernier_etat_bouton == 1:
      if time.ticks_diff(maintenant, self.dernier_clic) > DELAI_ANTI_REBOND:
        self.index_mode = (self.index_mode + 1) % len(self.modes)
        self.dernier_clic = maintenant
        self.declencher_bip()
    self.dernier_etat_bouton = etat_actuel

  def calculer_sorties(self):
    mode = self.modes[self.index_mode]

    # Cas 1 : Sécurité magnétique (ex: boîtier fermé ou mode veille forcée)
    if self.aimant_actif:
      self.intensite_led = 0
      self.message_etat = "Securite aimant"
      return

    # Cas 2 : Modes manuels
    if mode == "ON":
      self.intensite_led = 100
      self.message_etat = "Manuel: 100%"
    elif mode == "OFF":
      self.intensite_led = 0
      self.message_etat = "Manuel: Eteint"

    # Cas 3 : Mode AUTO intelligent avec PWM progressif
    else:
      if self.erreur_capteur:
        # Mode sûr en cas de panne du capteur de lumière
        self.intensite_led = 30
        self.message_etat = "ERR Capteur (30%)"
      elif self.luminosite < SEUIL_NUIT:
        # Plus il fait sombre, plus la LED brille (proportionnel)
        ratio = (SEUIL_NUIT - self.luminosite) / SEUIL_NUIT
        self.intensite_led = int(max(15, min(100, ratio * 100)))
        self.message_etat = f"Nuit: {self.intensite_led}%"
      else:
        self.intensite_led = 0
        self.message_etat = "Jour: Eteint"

  def appliquer_pwm(self):
    duty = int((self.intensite_led / 100) * 65535)
    self.led_pwm.duty_u16(duty)

  def mettre_a_jour_ecran(self, maintenant):
    if time.ticks_diff(maintenant, self.dernier_affichage) < DELAI_AFFICHAGE:
      return
    self.dernier_affichage = maintenant

    if self.oled is None:
      self.connecter_oled()
      return

    try:
      self.oled.fill(0)
      mode = self.modes[self.index_mode]
      self.oled.text(f"Mode:{mode} LED:{self.intensite_led}%", 0, 0)
      self.oled.text(f"Lum:{self.luminosite}/4095", 0, 12)
      self.oled.text(self.message_etat, 0, 24)
      self.oled.show()
    except OSError:
      self.oled = None  # Tente une reconnexion au prochain cycle

  def executer_cycle(self):
    maintenant = time.ticks_ms()
    self.gerer_bouton(maintenant)
    self.gerer_buzzer(maintenant)
    self.lire_capteurs()
    self.calculer_sorties()
    self.appliquer_pwm()
    self.mettre_a_jour_ecran(maintenant)


# --- BOUCLE PRINCIPALE COURTE ET LISIBLE ---
veilleuse = VeilleuseIntelligente()

while True:
  veilleuse.executer_cycle()
