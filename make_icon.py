"""Membuat icon.ico (jalankan sekali: python make_icon.py). Butuh Pillow."""
from PIL import Image, ImageDraw, ImageFont

S = 1024
img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# latar rounded gradient biru -> ungu
grad = Image.new("RGBA", (S, S))
gp = grad.load()
for y in range(S):
    for x in range(S):
        t = (x + y) / (2 * S)
        gp[x, y] = (int(31 + 90 * t), int(111 - 40 * t), int(235 - 20 * t), 255)
mask = Image.new("L", (S, S), 0)
ImageDraw.Draw(mask).rounded_rectangle((40, 40, S - 40, S - 40), radius=210, fill=255)
img.paste(grad, (0, 0), mask)

font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
try:
    f_big = ImageFont.truetype(font_path, 230)
except OSError:
    f_big = ImageFont.load_default()

def centered(text, cy, fill):
    w = d.textlength(text, font=f_big)
    d.text(((S - w) / 2, cy), text, font=f_big, fill=fill, anchor="lm")

centered("SVG", 270, (255, 255, 255, 255))
centered("EPS", 760, (255, 214, 102, 255))

# panah ke bawah
cx = S // 2
d.polygon([(cx - 70, 440), (cx + 70, 440), (cx + 70, 520),
           (cx + 150, 520), (cx, 640), (cx - 150, 520), (cx - 70, 520)],
          fill=(255, 255, 255, 255))

sizes = [(16, 16), (24, 24), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)]
img.save("icon.ico", sizes=sizes)
img.resize((72, 72), Image.LANCZOS).save("icon.png")
print("icon.ico dan icon.png dibuat")
