from machine import Pin
from time import sleep
from micropython import const


def color565(r, g, b):
    return ((r & 0xF8) << 8) | ((g & 0xFC) << 3) | (b >> 3)


class Display:
    SWRESET = const(0x01)
    SLPOUT = const(0x11)
    DISPLAY_ON = const(0x29)
    DISPLAY_OFF = const(0x28)
    SET_COLUMN = const(0x2A)
    SET_PAGE = const(0x2B)
    WRITE_RAM = const(0x2C)
    MADCTL = const(0x36)
    PIXFMT = const(0x3A)

    ROTATIONS = {
        0: 0x48,
        90: 0x28,
        180: 0x88,
        270: 0xE8
    }

    def __init__(self, spi, cs, dc, rst,
                 width=240, height=320,
                 rotation=0, mirror=False, bgr=True,
                 x_offset=0, y_offset=0):

        if rotation not in self.ROTATIONS:
            raise ValueError("Rotation must be 0, 90, 180 or 270")

        self.spi = spi
        self.cs = cs
        self.dc = dc
        self.rst = rst
        self.width = width
        self.height = height
        self.rotation = rotation
        self.x_offset = x_offset
        self.y_offset = y_offset

        madctl = self.ROTATIONS[rotation]

        if not bgr:
            madctl ^= 0x08
        if mirror:
            madctl ^= 0x40

        self.madctl = madctl

        self.cs.init(Pin.OUT, value=1)
        self.dc.init(Pin.OUT, value=0)
        self.rst.init(Pin.OUT, value=1)

        self.reset()
        self.initialize()
        self.clear(color565(0, 0, 0))

    def reset(self):
        self.cs.value(1)
        self.rst.value(1)
        sleep(0.05)
        self.rst.value(0)
        sleep(0.1)
        self.rst.value(1)
        sleep(0.15)

    def write_cmd(self, command, data=None):
        self.cs.value(0)
        try:
            self.dc.value(0)
            self.spi.write(bytes([command]))
            if data is not None:
                self.dc.value(1)
                self.spi.write(data)
        finally:
            self.cs.value(1)

    def initialize(self):
        self.write_cmd(self.SWRESET)
        sleep(0.15)

        self.write_cmd(0xCF, bytes([0x00, 0xC1, 0x30]))
        self.write_cmd(0xED, bytes([0x64, 0x03, 0x12, 0x81]))
        self.write_cmd(0xE8, bytes([0x85, 0x00, 0x78]))
        self.write_cmd(0xCB, bytes([0x39, 0x2C, 0x00, 0x34, 0x02]))
        self.write_cmd(0xF7, bytes([0x20]))
        self.write_cmd(0xEA, bytes([0x00, 0x00]))

        self.write_cmd(0xC0, bytes([0x23]))
        self.write_cmd(0xC1, bytes([0x10]))
        self.write_cmd(0xC5, bytes([0x3E, 0x28]))
        self.write_cmd(0xC7, bytes([0x86]))

        self.write_cmd(self.MADCTL, bytes([self.madctl]))
        self.write_cmd(self.PIXFMT, bytes([0x55]))

        self.write_cmd(0xB1, bytes([0x00, 0x18]))
        self.write_cmd(0xB6, bytes([0x08, 0x82, 0x27]))
        self.write_cmd(0xF2, bytes([0x00]))
        self.write_cmd(0x26, bytes([0x01]))

        self.write_cmd(0xE0, bytes([
            0x0F, 0x31, 0x2B, 0x0C, 0x0E,
            0x08, 0x4E, 0xF1, 0x37, 0x07,
            0x10, 0x03, 0x0E, 0x09, 0x00
        ]))

        self.write_cmd(0xE1, bytes([
            0x00, 0x0E, 0x14, 0x03, 0x11,
            0x07, 0x31, 0xC1, 0x48, 0x08,
            0x0F, 0x0C, 0x31, 0x36, 0x0F
        ]))

        self.write_cmd(self.SLPOUT)
        sleep(0.12)
        self.write_cmd(self.DISPLAY_ON)
        sleep(0.12)

    def block(self, x0, y0, x1, y1, data):
        x0 += self.x_offset
        x1 += self.x_offset
        y0 += self.y_offset
        y1 += self.y_offset

        self.cs.value(0)
        try:
            self.dc.value(0)
            self.spi.write(bytes([self.SET_COLUMN]))
            self.dc.value(1)
            self.spi.write(bytes([
                x0 >> 8, x0 & 255,
                x1 >> 8, x1 & 255
            ]))

            self.dc.value(0)
            self.spi.write(bytes([self.SET_PAGE]))
            self.dc.value(1)
            self.spi.write(bytes([
                y0 >> 8, y0 & 255,
                y1 >> 8, y1 & 255
            ]))

            self.dc.value(0)
            self.spi.write(bytes([self.WRITE_RAM]))
            self.dc.value(1)
            self.spi.write(data)
        finally:
            self.cs.value(1)

    def clear(self, color=0):
        row = color.to_bytes(2, "big") * self.width
        chunk_height = max(1, min(8, 2048 // (self.width * 2)))

        for y in range(0, self.height, chunk_height):
            h = min(chunk_height, self.height - y)
            self.block(0, y, self.width - 1, y + h - 1, row * h)

    def fill_rectangle(self, x, y, w, h, color):
        if w <= 0 or h <= 0:
            return

        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.width, x + w)
        y1 = min(self.height, y + h)

        if x0 >= x1 or y0 >= y1:
            return

        actual_w = x1 - x0
        row = color.to_bytes(2, "big") * actual_w
        chunk_height = max(1, min(8, 2048 // (actual_w * 2)))

        for cy in range(y0, y1, chunk_height):
            ch = min(chunk_height, y1 - cy)
            self.block(x0, cy, x1 - 1, cy + ch - 1, row * ch)

    def draw_pixel(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.block(x, y, x, y, color.to_bytes(2, "big"))

    def draw_text8x8(self, x, y, text, color, background=0):
        from framebuf import FrameBuffer, RGB565

        if not text:
            return

        width = len(text) * 8
        height = 8
        buf = bytearray(width * height * 2)
        fb = FrameBuffer(buf, width, height, RGB565)

        fg = ((color & 255) << 8) | (color >> 8)
        bg = ((background & 255) << 8) | (background >> 8)

        fb.fill(bg)
        fb.text(text, 0, 0, fg)

        self.block(x, y, x + width - 1, y + height - 1, buf)

    def display_on(self):
        self.write_cmd(self.DISPLAY_ON)

    def display_off(self):
        self.write_cmd(self.DISPLAY_OFF)

    def invert(self, enable=True):
        self.write_cmd(0x21 if enable else 0x20)

    def cleanup(self):
        self.clear(0)
        self.display_off()
        self.spi.deinit()


