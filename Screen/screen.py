import framebuf
from machine import Pin, SoftI2C
from micropython import const


# --- Pilote intégré pour l'écran OLED SSD1306 ---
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


# --- Votre programme principal ---
i2c = SoftI2C(scl=Pin(12), sda=Pin(11))  # SCK -> A5 (12), SDA -> A4 (11)
oled = SSD1306_I2C(128, 32, i2c)

oled.fill(0)
oled.text("Bonjour !", 0, 0)
oled.text("Nano ESP32", 0, 16)
oled.show()
