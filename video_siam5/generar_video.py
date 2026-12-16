"""Genera el video promocional de SIAM5 (sin audio) con PIL + ffmpeg.

Uso:  python3 generar_video.py   -> crea siam5_promo_sin_audio.mp4
"""
import math
import subprocess
from PIL import Image, ImageDraw, ImageFont

W, H, FPS = 1920, 1080, 30
OUT = "siam5_promo_sin_audio.mp4"

import os

# ---- COLORES CORPORATIVOS (ajustar con los HEX del manual de marca) ----
def hexrgb(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
VERDE = hexrgb(os.environ.get("COLOR_PRIMARIO", "#007A33"))    # verde EPM
LIMA = hexrgb(os.environ.get("COLOR_SECUNDARIO", "#94D60A"))   # verde lima Emvarias
NARANJA = hexrgb(os.environ.get("COLOR_ACENTO", "#EB7B20"))    # naranja Emvarias
BG = (8, 28, 22)
BG2 = (12, 42, 33)

# ---- LOGOS: coloque los PNG (fondo transparente) en la carpeta logos/ ----
DIR = os.path.dirname(os.path.abspath(__file__))
def cargar_logo(nombre, alto):
    ruta = os.path.join(DIR, "logos", nombre)
    if not os.path.exists(ruta):
        return None
    im = Image.open(ruta).convert("RGBA")
    return im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)
LOGOS = {}
def logo(nombre, alto):
    k = (nombre, alto)
    if k not in LOGOS:
        LOGOS[k] = cargar_logo(nombre, alto)
    return LOGOS[k]

def pegar_logos(img, alto, cx, cy, a=1.0, sep=80):
    """Pega emvarias.png y epm.png sobre un panel blanco centrado en (cx, cy)."""
    ls = [l for l in (logo("emvarias.png", alto), logo("epm.png", alto)) if l is not None]
    if not ls or a <= 0:
        return bool(ls)
    total = sum(l.width for l in ls) + sep * (len(ls) - 1)
    pad = int(alto * 0.35)
    ImageDraw.Draw(img).rounded_rectangle(
        [cx - total / 2 - pad, cy - alto / 2 - pad * 0.8, cx + total / 2 + pad, cy + alto / 2 + pad * 0.8],
        int(alto * 0.3), fill=mix(BG, (255, 255, 255), a))
    x = int(cx - total / 2)
    for l in ls:
        m = l.split()[3].point(lambda v: int(v * a))
        img.paste(l, (x, int(cy - l.height / 2)), m)
        x += l.width + sep
    return True
BLANCO = (245, 248, 246)
GRIS = (150, 168, 160)
GRIS_OSC = (60, 72, 68)
CARD = (18, 52, 41)

FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(size, w="Bold"):
    k = (size, w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f"{FD}Inter-{w}.otf", size)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x):
    x = clamp(x); return 1 - (1 - x) ** 3
def prog(t, start, dur): return ease((t - start) / dur)
def mix(c1, c2, a): return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))

def text(d, xy, s, font, fill, a=1.0, anchor="la", bg=BG):
    if a <= 0.01: return
    d.text(xy, s, font=font, fill=mix(bg, fill, clamp(a)), anchor=anchor)

def fondo(d, t):
    d.rectangle([0, 0, W, H], fill=BG)
    # rejilla sutil en movimiento
    off = int(t * 12) % 80
    for x in range(-80, W + 80, 80):
        d.line([(x + off, 0), (x + off, H)], fill=(13, 36, 29), width=1)
    for y in range(0, H, 80):
        d.line([(0, y), (W, y)], fill=(13, 36, 29), width=1)
    # círculos decorativos
    for i, (cx, cy, r) in enumerate([(1650, 180, 260), (220, 950, 200)]):
        rr = r + 10 * math.sin(t * 0.8 + i)
        d.ellipse([cx - rr, cy - rr, cx + rr, cy + rr], outline=(20, 60, 45), width=3)

def chip(d, s, a):
    text(d, (120, 90), s.upper(), F(26, "SemiBold"), NARANJA, a)
    d.rectangle([120, 130, 120 + int(80 * a), 134], fill=VERDE)

def titulo(d, s, t, y=190, size=64, start=0.2):
    a = prog(t, start, 0.8)
    text(d, (120, y + 30 * (1 - a)), s, F(size), BLANCO, a)

def check(d, cx, cy, r, a, color=VERDE):
    if a <= 0: return
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mix(BG, color, a))
    p = [(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)]
    d.line(p, fill=mix(BG, BLANCO, a), width=max(3, int(r * .18)), joint="curve")

# ---------------- ESCENAS ----------------
def esc_intro(d, t, dur):
    a = prog(t, 0.3, 1.2)
    f = F(int(220 + 40 * (1 - a)), "ExtraBold")
    text(d, (W / 2, H / 2 - 60), "SIAM5", f, BLANCO, a, "mm")
    lw = int(520 * prog(t, 1.2, 1.0))
    d.rectangle([W / 2 - lw / 2, H / 2 + 70, W / 2 + lw / 2, H / 2 + 78], fill=VERDE)
    text(d, (W / 2, H / 2 + 150), "La nueva generación del sistema de Emvarias",
         F(48, "Medium"), GRIS, prog(t, 2.0, 1.0), "mm")
    if not pegar_logos(d._image, 100, W / 2, H / 2 + 290, prog(t, 2.8, 1.0)):
        text(d, (W / 2, H / 2 + 215), "Grupo EPM", F(36, "SemiBold"), LIMA, prog(t, 2.8, 1.0), "mm")

def esc_compromiso(d, t, dur):
    chip(d, "01 · Nuestro compromiso", prog(t, 0, .6))
    titulo(d, "Cuidar la ciudad es un", t)
    titulo(d, "compromiso social", t, y=270, start=0.5)
    items = [("Ambiente sano", "Gestión responsable de los residuos"),
             ("Servicio confiable", "Una operación que no se detiene"),
             ("Gestión transparente", "Cuentas claras para la ciudadanía")]
    for i, (h, s) in enumerate(items):
        a = prog(t, 2.0 + i * 1.6, 0.8)
        x = 120 + i * 570; y = 470 + 60 * (1 - a)
        d.rounded_rectangle([x, y, x + 520, y + 380], 28, fill=mix(BG, CARD, a),
                            outline=mix(BG, VERDE, a), width=2)
        # icono
        cx, cy = x + 90, y + 100
        if i == 0:   # hoja
            d.ellipse([cx - 45, cy - 25, cx + 45, cy + 25], fill=mix(BG, VERDE, a))
            d.line([(cx - 50, cy + 20), (cx + 40, cy - 15)], fill=mix(BG, BG2, a), width=5)
        elif i == 1:  # escudo
            d.polygon([(cx, cy - 45), (cx + 40, cy - 28), (cx + 34, cy + 20), (cx, cy + 45),
                       (cx - 34, cy + 20), (cx - 40, cy - 28)], fill=mix(BG, VERDE, a))
        else:  # ojo / transparencia
            d.ellipse([cx - 48, cy - 26, cx + 48, cy + 26], outline=mix(BG, VERDE, a), width=6)
            d.ellipse([cx - 14, cy - 14, cx + 14, cy + 14], fill=mix(BG, LIMA, a))
        text(d, (x + 50, y + 200), h, F(46), BLANCO, a, bg=CARD)
        text(d, (x + 50, y + 275), s, F(27, "Regular"), GRIS, a, bg=CARD)

def esc_reto(d, t, dur):
    chip(d, "02 · El reto", prog(t, 0, .6))
    titulo(d, "La tecnología también", t)
    titulo(d, "debía evolucionar", t, y=270, start=0.5)
    # ventana vieja
    a = prog(t, 1.5, 0.8)
    x, y = 160, 470
    d.rectangle([x, y, x + 700, y + 420], fill=mix(BG, (40, 44, 46), a), outline=mix(BG, GRIS_OSC, a), width=3)
    d.rectangle([x, y, x + 700, y + 50], fill=mix(BG, (70, 74, 76), a))
    text(d, (x + 20, y + 12), "Sistema anterior", F(26, "Medium"), (200, 200, 200), a, bg=(70, 74, 76))
    for r in range(6):
        d.rectangle([x + 30, y + 80 + r * 52, x + 30 + 640 - (r % 3) * 120, y + 112 + r * 52],
                    fill=mix(BG, (60, 64, 66), a))
    # sello "límite"
    b = prog(t, 3.0, 0.6)
    if b > 0:
        d.rounded_rectangle([x + 380, y + 300, x + 680, y + 390], 14, outline=mix(BG, (220, 90, 70), b), width=5)
        text(d, (x + 530, y + 345), "AL LÍMITE", F(40, "ExtraBold"), (220, 90, 70), b, "mm")
    # flecha y SIAM5
    c = prog(t, 4.6, 0.9)
    if c > 0:
        ax = 920 + int(200 * c)
        d.line([(920, 680), (ax, 680)], fill=VERDE, width=10)
        d.polygon([(ax, 655), (ax + 40, 680), (ax, 705)], fill=VERDE)
    e = prog(t, 5.6, 0.9)
    d.rounded_rectangle([1220, 520, 1760, 840], 30, fill=mix(BG, VERDE, e))
    text(d, (1490, 680), "SIAM5", F(110, "ExtraBold"), BLANCO, e, "mm", bg=VERDE)

def esc_arquitectura(d, t, dur):
    chip(d, "03 · La solución", prog(t, 0, .6))
    titulo(d, "Una arquitectura moderna", t)
    capas = [("Interfaz", "React + TypeScript"),
             ("Servicios", "API REST en Node + TypeScript"),
             ("Seguridad", "Autenticación y permisos por rol"),
             ("Calidad", "Pruebas automáticas en cada módulo")]
    for i, (h, s) in enumerate(capas):
        a = prog(t, 1.3 + i * 2.2, 0.9)
        y = 340 + i * 165
        x = 120 + int(300 * (1 - a))
        col = mix(CARD, VERDE, 0.25 * (3 - i) / 3)
        d.rounded_rectangle([x, y, x + 1680, y + 135], 22, fill=mix(BG, col, a),
                            outline=mix(BG, VERDE, a), width=2)
        d.rounded_rectangle([x, y, x + 18, y + 135], 9, fill=mix(BG, LIMA, a))
        text(d, (x + 60, y + 68), h, F(48), BLANCO, a, "lm", bg=col)
        text(d, (x + 480, y + 68), s, F(40, "Regular"), (210, 225, 218), a, "lm", bg=col)
        check(d, x + 1600, y + 68, 32, prog(t, 2.0 + i * 2.2, 0.6))

def esc_modulos(d, t, dur):
    chip(d, "04 · Cómo lo hicimos", prog(t, 0, .6))
    titulo(d, "Migración módulo a módulo", t)
    text(d, (120, 290), "Cada pantalla hace exactamente lo mismo que antes: paridad funcional.",
         F(38, "Regular"), GRIS, prog(t, 0.9, 0.8))
    mods = ["Consultas", "Formularios", "Procesos", "Reportes", "Gráficos", "Menús", "Acceso", "Seguridad"]
    for i, m in enumerate(mods):
        col, row = i % 4, i // 4
        x = 120 + col * 430; y = 420 + row * 270
        a = prog(t, 1.4 + i * 0.25, 0.6)
        flip = prog(t, 3.2 + i * 0.75, 0.5)
        fill = mix(GRIS_OSC, VERDE, flip)
        d.rounded_rectangle([x, y, x + 390, y + 220], 24, fill=mix(BG, fill, a))
        text(d, (x + 30, y + 40), m, F(42), BLANCO, a, bg=fill)
        etiqueta = "SIAM5" if flip > 0.5 else "Legado"
        text(d, (x + 30, y + 150), etiqueta, F(30, "SemiBold"), (230, 240, 235), a, bg=fill)
        check(d, x + 330, y + 160, 28, flip, LIMA)

def esc_resultado(d, t, dur):
    chip(d, "05 · El resultado", prog(t, 0, .6))
    titulo(d, "Más rápido. Más seguro. Más fácil.", t, size=60)
    a = prog(t, 0.8, 0.9)
    x0, y0, x1, y1 = 120, 330, 1800, 1000
    d.rounded_rectangle([x0, y0 + 40 * (1 - a), x1, y1], 24, fill=mix(BG, (240, 244, 242), a))
    if a < 0.3: return
    # barra superior y menú lateral
    d.rounded_rectangle([x0, y0, x1, y0 + 70], 24, fill=VERDE)
    d.rectangle([x0, y0 + 40, x1, y0 + 70], fill=VERDE)
    d.text((x0 + 40, y0 + 35), "SIAM5", font=F(36, "ExtraBold"), fill=BLANCO, anchor="lm")
    d.rectangle([x0, y0 + 70, x0 + 300, y1 - 24], fill=(226, 234, 230))
    for i, m in enumerate(["Inicio", "Operación", "Reportes", "Indicadores", "Usuarios"]):
        sel = i == 3
        if sel: d.rectangle([x0, y0 + 110 + i * 70, x0 + 300, y0 + 170 + i * 70], fill=(200, 228, 212))
        d.text((x0 + 40, y0 + 140 + i * 70), m, font=F(30, "SemiBold" if sel else "Regular"),
               fill=(20, 60, 40) if sel else (80, 95, 88), anchor="lm")
    # tarjetas KPI
    kpis = ["Rapidez", "Seguridad", "Usabilidad", "Confiabilidad"]
    for i, k in enumerate(kpis):
        b = prog(t, 1.5 + i * 0.5, 0.6)
        kx = x0 + 340 + i * 345; ky = y0 + 110
        d.rounded_rectangle([kx, ky, kx + 320, ky + 130], 16, fill=mix((240, 244, 242), BLANCO, b),
                            outline=mix((240, 244, 242), (200, 215, 208), b), width=2)
        d.text((kx + 24, ky + 40), k, font=F(30, "SemiBold"), fill=mix((240, 244, 242), (30, 50, 40), b))
        check(d, kx + 270, ky + 65, 24, b)
    # gráfico de barras (ilustrativo)
    gx, gy = x0 + 340, y0 + 290
    d.rounded_rectangle([gx, gy, gx + 1340, gy + 350], 16, fill=BLANCO)
    vals = [.45, .55, .5, .65, .7, .62, .78, .82, .8, .9, .88, .95]
    for i, v in enumerate(vals):
        b = prog(t, 2.8 + i * 0.12, 0.7)
        bh = int(260 * v * b)
        bx = gx + 50 + i * 105
        d.rounded_rectangle([bx, gy + 310 - bh, bx + 60, gy + 310], 8, fill=VERDE if i % 2 else LIMA)
    d.text((gx + 1320, gy + 335), "Imagen ilustrativa", font=F(20, "Regular"), fill=(150, 160, 155), anchor="rs")

def esc_alineacion(d, t, dur):
    chip(d, "06 · Tecnología con propósito", prog(t, 0, .6))
    titulo(d, "El desarrollo, alineado con nuestro", t, size=58)
    titulo(d, "compromiso social", t, y=262, size=58, start=0.5)
    text(d, (420, 400), "SIAM5", F(34, "SemiBold"), LIMA, prog(t, 1.0, .6), "mm")
    text(d, (1500, 400), "Emvarias · Grupo EPM", F(34, "SemiBold"), NARANJA, prog(t, 1.0, .6), "mm")
    pares = [("Eficiencia", "Cuidado de los recursos públicos"),
             ("Trazabilidad", "Transparencia ante la ciudadanía"),
             ("Información confiable", "Mejor servicio de aseo"),
             ("Datos para decidir", "Protección del medio ambiente")]
    for i, (izq, der) in enumerate(pares):
        st = 1.8 + i * 3.2
        a = prog(t, st, 0.7)
        y = 460 + i * 140
        d.rounded_rectangle([120, y, 720, y + 105], 20, fill=mix(BG, CARD, a), outline=mix(BG, VERDE, a), width=2)
        text(d, (420, y + 52), izq, F(40), BLANCO, a, "mm", bg=CARD)
        l = prog(t, st + 0.6, 0.8)
        if l > 0:
            xe = 740 + int(420 * l)
            d.line([(740, y + 52), (xe, y + 52)], fill=NARANJA, width=6)
            d.ellipse([xe - 10, y + 42, xe + 10, y + 62], fill=NARANJA)
        b = prog(t, st + 1.2, 0.7)
        d.rounded_rectangle([1180, y, 1800, y + 105], 20, fill=mix(BG, VERDE, b))
        text(d, (1490, y + 52), der, F(33, "SemiBold"), BLANCO, b, "mm", bg=VERDE)

def esc_cierre(d, t, dur):
    a = prog(t, 0.3, 1.0)
    text(d, (W / 2, H / 2 - 120), "SIAM5", F(200, "ExtraBold"), BLANCO, a, "mm")
    text(d, (W / 2, H / 2 + 30), "Tecnología con propósito", F(64, "SemiBold"), LIMA, prog(t, 1.4, 0.9), "mm")
    lw = int(700 * prog(t, 2.2, 0.9))
    d.rectangle([W / 2 - lw / 2, H / 2 + 110, W / 2 + lw / 2, H / 2 + 116], fill=VERDE)
    if pegar_logos(d._image, 110, W / 2, H / 2 + 230, prog(t, 3.0, 0.9), sep=100):
        text(d, (W / 2, H / 2 + 380), "Comprometidos con la ciudad", F(38, "Regular"), GRIS, prog(t, 3.8, 0.9), "mm")
    else:
        text(d, (W / 2, H / 2 + 190), "Emvarias · Grupo EPM", F(52), BLANCO, prog(t, 3.0, 0.9), "mm")
        text(d, (W / 2, H / 2 + 260), "Comprometidos con la ciudad", F(38, "Regular"), GRIS, prog(t, 3.8, 0.9), "mm")

ESCENAS = [  # (función, duración en segundos)
    (esc_intro, 7), (esc_compromiso, 12), (esc_reto, 9), (esc_arquitectura, 14),
    (esc_modulos, 11), (esc_resultado, 11), (esc_alineacion, 17), (esc_cierre, 10),
]

def main():
    total = sum(d for _, d in ESCENAS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264",
                           "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                           "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    t0 = 0
    for fn, dur in ESCENAS:
        for n in range(int(dur * FPS)):
            t = n / FPS
            img = Image.new("RGB", (W, H), BG)
            d = ImageDraw.Draw(img)
            fondo(d, t0 + t)
            fn(d, t, dur)
            if fn not in (esc_intro, esc_cierre):
                ls = [l for l in (logo("emvarias.png", 54), logo("epm.png", 54)) if l]
                pegar_logos(img, 54, W - 140 - (sum(l.width for l in ls) + 36 * (len(ls) - 1)) / 2,
                            110, 1.0, sep=36)
            # barra de progreso
            d.rectangle([0, H - 8, int(W * (t0 + t) / total), H], fill=VERDE)
            # fundido entre escenas
            fade = min(clamp(t / 0.4), clamp((dur - t) / 0.4))
            if fade < 1:
                img = Image.blend(Image.new("RGB", (W, H), BG), img, fade)
            ff.stdin.write(img.tobytes())
        t0 += dur
    ff.stdin.close(); ff.wait()
    print(f"Listo: {OUT} ({total} s)")

if __name__ == "__main__":
    main()
