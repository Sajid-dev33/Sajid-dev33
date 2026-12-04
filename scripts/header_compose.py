"""
Compone un header.png único para el README de perfil de Sajid-dev33:
  1. Descarga el banner del capsule-render (onda azul + texto "Sajid") como SVG.
  2. Lo rasteriza a PNG en alta resolución con cairosvg.
  3. Descarga el avatar de GitHub y lo recorta en círculo con anillo azul.
  4. Pega el avatar "a un ladito" sobre el azul del banner.
  5. Guarda /home/z/my-project/download/header.png
"""
import io
import urllib.request
import cairosvg
from PIL import Image, ImageDraw, ImageFilter

OUT = "/home/z/my-project/download/header.png"

# ── Paleta ──
RING_COLOR = (31, 111, 235, 255)   # #1F6FEB
SHADOW = (0, 0, 0, 90)             # sombra suave bajo el avatar

# ── 1. Banner capsule-render (SVG) ──
banner_url = (
    "https://capsule-render.vercel.app/api?type=waving"
    "&color=0:0d1117,50:1f3a8a,100:1f6feb"
    "&height=220&section=header"
    "&text=Sajid&fontSize=64&fontColor=ffffff&fontAlignY=40"
    "&desc=Android%20dev%20%E2%80%A2%20Backend%20tinkerer%20%E2%80%A2%20Student%20at%20Duoc%20UC"
    "&descAlignY=62&descSize=18"
)
print("Descargando banner SVG...")
svg_data = urllib.request.urlopen(banner_url, timeout=30).read()
# Rasterizar a 2x para nitidez. El SVG del capsule-render es ~1310x220 por defecto.
banner_png = cairosvg.svg2png(bytestring=svg_data, output_width=1310, output_height=220)
banner = Image.open(io.BytesIO(banner_png)).convert("RGBA")
print("  banner:", banner.size)

# ── 2. Avatar de GitHub ──
avatar_url = "https://github.com/Sajid-dev33.png?s=400"
print("Descargando avatar...")
avatar_data = urllib.request.urlopen(avatar_url, timeout=30).read()
avatar = Image.open(io.BytesIO(avatar_data)).convert("RGBA")
print("  avatar:", avatar.size)

# ── 3. Recortar avatar en círculo con anillo azul ──
AVATAR_FINAL = 150     # px del avatar ya montado
RING = 6               # grosor del anillo azul
CANVAS_A = AVATAR_FINAL + RING * 2 + 6  # margen para sombra
# Cuadrar el avatar
w, h = avatar.size
side = min(w, h)
left = (w - side) // 2
top = (h - side) // 2
avatar = avatar.crop((left, top, left + side, top + side))
avatar = avatar.resize((AVATAR_FINAL, AVATAR_FINAL), Image.LANCZOS)

# Lienzo transparente para el avatar con anillo
ac = Image.new("RGBA", (CANVAS_A, CANVAS_A), (0, 0, 0, 0))
d = ImageDraw.Draw(ac)
# Anillo azul (círculo lleno, luego se le "hace un agujero" pegando el avatar)
d.ellipse((0, 0, CANVAS_A - 1, CANVAS_A - 1), fill=RING_COLOR)
# Máscara circular del TAMAÑO DEL AVATAR (150x150) para recortarlo
avatar_mask = Image.new("L", (AVATAR_FINAL, AVATAR_FINAL), 0)
dm = ImageDraw.Draw(avatar_mask)
dm.ellipse((0, 0, AVATAR_FINAL - 1, AVATAR_FINAL - 1), fill=255)
# Recortar el avatar en círculo (transparente fuera)
avatar_circle = Image.new("RGBA", (AVATAR_FINAL, AVATAR_FINAL), (0, 0, 0, 0))
avatar_circle.paste(avatar, (0, 0), avatar_mask)
# Pegar el avatar circular en el centro del anillo (tapa el agujero)
offset = (CANVAS_A - AVATAR_FINAL) // 2
ac.alpha_composite(avatar_circle, (offset, offset))
# Sombra suave: difuminar una copia oscura y ponerla debajo
shadow = Image.new("RGBA", (CANVAS_A, CANVAS_A), (0, 0, 0, 0))
ds = ImageDraw.Draw(shadow)
ds.ellipse((4, 6, CANVAS_A - 1 + 4, CANVAS_A - 1 + 6), fill=(0, 0, 0, 80))
shadow = shadow.filter(ImageFilter.GaussianBlur(8))

print("  avatar con anillo:", ac.size)

# ── 4. Componer: pegar avatar sobre el banner "a un ladito" ──
# Banner 1310x220. Avatar ~162. Lo pego a la izquierda, centrado vertical.
banner_w, banner_h = banner.size
ax = 60                                   # margen izquierdo
ay = (banner_h - CANVAS_A) // 2 - 5       # centrado vertical con leve ajuste

# Primero la sombra, luego el avatar
banner.alpha_composite(shadow, (ax, ay + 4))
banner.alpha_composite(ac, (ax, ay))

# ── 5. Guardar ──
banner.convert("RGBA").save(OUT, "PNG")
print("OK ->", OUT, banner.size)

# Verificación
chk = Image.open(OUT)
print("verificación:", chk.size, chk.mode, "| alpha extrema:", chk.getextrema()[3]) 
