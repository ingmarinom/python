"""Video promocional de SIAM5 para la Junta Directiva (sin audio).

Uso:  python3 generar_video.py   -> crea siam5_promo_sin_audio.mp4
Recursos en assets/ (logos, fondos de la presentación y capturas del aplicativo).
"""
import math
import os
import subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, FPS = 1920, 1080, 30
DIR = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(DIR, "siam5_promo_sin_audio.mp4")
A = lambda *p: os.path.join(DIR, "assets", *p)

# ---------------- COLORES CORPORATIVOS EMVARIAS / SIAM5 ----------------
def hx(h): h = h.lstrip("#"); return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
TITULO = hx("#B24910")      # títulos
TEXTO = hx("#666666")       # textos (bold)
GRIS = hx("#929292")
VERDE_OSC = hx("#436100")
NARANJA = hx("#EE7402")
N2, N3, N4, N5 = hx("#FD9333"), hx("#FDAB5D"), hx("#FEC28B"), hx("#FEDA88")
VERDE = hx("#7AD400")
V_CLARO, V_MUY = hx("#E1FFB8"), hx("#F4FFE6")
BLANCO = (255, 255, 255)
FONDO = (250, 248, 246)
CREMA = (255, 246, 237)

FD = "/usr/share/fonts/opentype/inter/"
_fc = {}
def F(size, w="Bold"):
    k = (size, w)
    if k not in _fc:
        _fc[k] = ImageFont.truetype(f"{FD}Inter-{w}.otf", size)
    return _fc[k]

def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def prog(t, s, d): return ease((t - s) / d)
def mix(c1, c2, a): return tuple(int(c1[i] + (c2[i] - c1[i]) * a) for i in range(3))

def text(d, xy, s, font, fill, a=1.0, anchor="la", bg=FONDO):
    if a <= 0.01: return
    d.text(xy, s, font=font, fill=mix(bg, fill, clamp(a)), anchor=anchor)

def rrect(d, box, r, fill=None, outline=None, width=1, a=1.0, bg=FONDO):
    if a <= 0.01: return
    d.rounded_rectangle(box, r, fill=mix(bg, fill, a) if fill else None,
                        outline=mix(bg, outline, a) if outline else None, width=width)

# ---------------- IMÁGENES ----------------
_img = {}
def img(nombre, alto=None, ancho=None):
    k = (nombre, alto, ancho)
    if k not in _img:
        im = Image.open(A(nombre)).convert("RGBA")
        if alto: im = im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)
        elif ancho: im = im.resize((ancho, int(im.height * ancho / im.width)), Image.LANCZOS)
        _img[k] = im
    return _img[k]

def logo(nombre, alto):
    """Logos institucionales en logos/ (emvarias.png, epm.png)."""
    k = ("logo", nombre, alto)
    if k not in _img:
        im = Image.open(os.path.join(DIR, "logos", nombre)).convert("RGBA")
        _img[k] = im.resize((int(im.width * alto / im.height), alto), Image.LANCZOS)
    return _img[k]

_fondo_limpio = []
def fondo_portada():
    """Fondo de la portada sin el sello de aniversario (se cubre con el gris del fondo)."""
    if not _fondo_limpio:
        im = Image.open(A("fondo_portada.png")).convert("RGB")
        gris = im.getpixel((W - 20, H - 30))
        # borde de la curva naranja: recta por (1565, 600) y (1378, 1075)
        x_en = lambda y: 1565 + (y - 600) * (1378 - 1565) / (1075 - 600) + 5
        ImageDraw.Draw(im).polygon([(x_en(560), 560), (W, 560), (W, H), (x_en(H), H)], fill=gris)
        _fondo_limpio.append(im)
    return _fondo_limpio[0]

def logos_portada(base, a):
    pegar(base, logo("emvarias.png", 120), 1735, 740, a)
    pegar(base, logo("epm.png", 105), 1735, 925, a)

def pegar(base, im, cx, cy, a=1.0, escala=1.0):
    if a <= 0.01: return
    if escala != 1.0:
        im = im.resize((max(1, int(im.width * escala)), max(1, int(im.height * escala))), Image.BILINEAR)
    m = im.split()[3]
    if a < 1: m = m.point(lambda v: int(v * a))
    base.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), m)

_sombra = {}
def sombra(w, h, r=24):
    k = (w, h)
    if k not in _sombra:
        s = Image.new("L", (w + 120, h + 120), 0)
        ImageDraw.Draw(s).rounded_rectangle([60, 70, w + 60, h + 70], r, fill=70)
        _sombra[k] = s.filter(ImageFilter.GaussianBlur(22))
    return _sombra[k]

def pantalla(base, archivo, x, y, w, h, t, a=1.0, zoom=(1.0, 1.08), foco=(0.5, 0.3), titulo="SIAM5"):
    """Captura del aplicativo dentro de una ventana de navegador, con zoom suave."""
    if a <= 0.01: return
    y = y + int(40 * (1 - a))
    barra = 44
    sh = sombra(w, h)
    negro = Image.new("RGB", sh.size, (60, 40, 20))
    base.paste(negro, (x - 60, y - 60), sh.point(lambda v: int(v * a)))
    win = Image.new("RGB", (w, h), BLANCO)
    dw = ImageDraw.Draw(win)
    dw.rectangle([0, 0, w, barra], fill=(242, 239, 236))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        dw.ellipse([20 + i * 26, 15, 34 + i * 26, 29], fill=c)
    dw.rounded_rectangle([110, 9, w - 30, 35], 12, fill=BLANCO)
    dw.text((130, 22), "siam5 · " + titulo, font=F(18, "Medium"), fill=GRIS, anchor="lm")
    cap = Image.open(A("capturas", archivo)).convert("RGB")
    vh = h - barra
    z = zoom[0] + (zoom[1] - zoom[0]) * clamp(t / 7.0)
    esc = min(w / cap.width, vh / cap.height) * z
    cw, ch = int(cap.width * esc), int(cap.height * esc)
    capr = cap.resize((cw, ch), Image.BILINEAR)
    fondo_cap = cap.getpixel((3, cap.height - 3))
    dw.rectangle([0, barra, w, h], fill=fondo_cap)
    ox = int((w - cw) * foco[0]) if cw > w else (w - cw) // 2
    oy = int((vh - ch) * foco[1]) if ch > vh else 0
    win.paste(capr, (ox, barra + oy))
    dw.rectangle([0, 0, w, barra], fill=(242, 239, 236))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        dw.ellipse([20 + i * 26, 15, 34 + i * 26, 29], fill=c)
    dw.rounded_rectangle([110, 9, w - 30, 35], 12, fill=BLANCO)
    dw.text((130, 22), "siam5 · " + titulo, font=F(18, "Medium"), fill=GRIS, anchor="lm")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 18, fill=int(255 * a))
    base.paste(win, (x, y), m)

# ---------------- ELEMENTOS COMUNES ----------------
def fondo(base, d, t):
    d.rectangle([0, 0, W, H], fill=FONDO)
    # curva naranja decorativa (inspirada en la presentación)
    off = 12 * math.sin(t * 0.5)
    d.ellipse([W - 420 + off, H - 300, W + 520 + off, H + 640], fill=CREMA)
    d.rectangle([0, 0, W, 7], fill=NARANJA)

def encabezado(base, d, t, etiqueta, titulo, sub=None, y=78):
    a = prog(t, 0.1, 0.6)
    text(d, (110, y), etiqueta.upper(), F(24, "Bold"), VERDE_OSC, a)
    b = prog(t, 0.3, 0.8)
    text(d, (110 + 30 * (1 - b), y + 38), titulo, F(58, "Bold"), TITULO, b)
    lw = int((W - 220) * prog(t, 0.6, 1.0))
    d.rectangle([110, y + 122, 110 + lw, y + 125], fill=N3)
    if sub:
        text(d, (110, y + 150), sub, F(30, "Bold"), TEXTO, prog(t, 1.0, 0.8))
    pegar(base, img("siam5_logo.png", alto=96), W - 170, 92, prog(t, 0.2, 0.6))
    pie = logo("epm.png", 46)
    pegar(base, pie, W - 110 - pie.width / 2, H - 50, a)
    pegar(base, logo("emvarias.png", 54), W - 110 - pie.width - 36 - logo("emvarias.png", 54).width / 2, H - 52, a)

def check(d, cx, cy, r, a, color=VERDE, bg=FONDO):
    if a <= 0.01: return
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mix(bg, color, a))
    d.line([(cx - r * .45, cy), (cx - r * .1, cy + r * .38), (cx + r * .5, cy - r * .35)],
           fill=mix(bg, BLANCO, a), width=max(3, int(r * .2)), joint="curve")

def tarjeta(d, x, y, w, h, color, titulo, cuerpo, a, ft=34, fc=26, ancho_txt=None):
    if a <= 0.01: return
    y = y + int(40 * (1 - a))
    rrect(d, [x + 6, y + 8, x + w + 6, y + h + 8], 22, fill=(236, 230, 224), a=a)
    rrect(d, [x, y, x + w, y + h], 22, fill=BLANCO, outline=color, width=3, a=a)
    d.rectangle([x + 3, y + 30, x + 12, y + h - 30], fill=mix(BLANCO, color, a))
    text(d, (x + 40, y + 36), titulo, F(ft, "Bold"), color, a, bg=BLANCO)
    for i, linea in enumerate(cuerpo):
        text(d, (x + 40, y + 36 + ft + 22 + i * (fc + 12)), linea, F(fc, "SemiBold"), TEXTO, a, bg=BLANCO)

# ---------------- ESCENAS ----------------
def esc_portada(base, d, t, dur):
    base.paste(fondo_portada(), (0, 0))
    logos_portada(base, prog(t, 0.2, 1.0))
    a = prog(t, 0.4, 1.2)
    pegar(base, img("siam5_logo.png", alto=480), 480, 330, a, 0.8 + 0.2 * a)
    for i, (s, c) in enumerate([("Sistema Integrado de Aseo", TITULO),
                                ("para Medellín y sus", TEXTO), ("Cinco Corregimientos", TEXTO)]):
        b = prog(t, 1.6 + i * 0.35, 0.8)
        text(d, (800 + 30 * (1 - b), 230 + i * 70), s, F(52 if i == 0 else 46, "Bold"), c, b, bg=BLANCO)
    c = prog(t, 3.2, 1.0)
    text(d, (110, 930), "Tecnología propia al servicio de la ciudad", F(48, "Bold"), BLANCO, c, bg=(232, 100, 20))

def esc_compromiso(base, d, t, dur):
    encabezado(base, d, t, "Nuestro compromiso", "Cuidar la ciudad es un compromiso social")
    a = prog(t, 0.8, 1.2)
    # Linda Calle, personaje de cultura ciudadana de Emvarias
    if a > 0.01:
        r = 300 * (0.8 + 0.2 * a)
        d.ellipse([440 - r, 575 - r, 440 + r, 575 + r], fill=mix(FONDO, N5, a * 0.55))
        d.ellipse([310, 880, 570, 915], fill=mix(FONDO, (225, 215, 205), a))
    flota = 6 * math.sin(t * 2.2)
    pegar(base, img("linda_calle.png", alto=660), 440, 570 + 30 * (1 - a) + flota, a)
    items = [(NARANJA, "Medellín y sus 5 corregimientos", ["Un servicio de aseo que llega", "a cada rincón del territorio."]),
             (VERDE_OSC, "Un ambiente más sano", ["Gestión responsable de", "los residuos de la ciudad."]),
             (TITULO, "Un servicio confiable", ["Que la gente pueda contar", "con nosotros, todos los días."])]
    for i, (c, h, s) in enumerate(items):
        tarjeta(d, 820, 300 + i * 205, 960, 175, c, h, s, prog(t, 2.0 + i * 1.6, 0.8))
    text(d, (W / 2, 950), "Para cumplirlo, necesitamos ver la operación completa.", F(34, "Bold"),
         NARANJA, prog(t, 9.5, 1.0), "mm")

def esc_que_es(base, d, t, dur):
    encabezado(base, d, t, "Qué es SIAM5", "Conecta, controla y transforma la operación")
    pantalla(base, "cumplimiento_ruta.jpg", 900, 330, 910, 540, t, prog(t, 0.8, 0.9), titulo="Cumplimiento de ruta")
    for i, (c, h, s) in enumerate([(NARANJA, "CONECTAR", "Reúne la información de la operación"),
                                   (VERDE_OSC, "CONTROLAR", "Muestra recursos y procesos"),
                                   (TITULO, "DECIDIR", "Convierte datos en gestión")]):
        b = prog(t, 1.6 + i * 1.1, 0.7)
        y = 340 + i * 170
        rrect(d, [110, y, 820, y + 140], 20, fill=BLANCO, outline=c, width=3, a=b)
        text(d, (150, y + 32), h, F(38, "ExtraBold"), c, b, bg=BLANCO)
        text(d, (150, y + 88), s, F(27, "SemiBold"), TEXTO, b, bg=BLANCO)
    text(d, (W / 2, 950), "De registrar lo que ocurre a comprender y gestionar lo que ocurre.",
         F(34, "Bold"), NARANJA, prog(t, 6.0, 1.0), "mm")

def escena_captura(n, titulo, archivo, nombre, puntos, foco=(0.5, 0.2), zoom=(1.0, 1.1)):
    def esc(base, d, t, dur):
        encabezado(base, d, t, f"SIAM5 en acción  ·  {n}/4", titulo)
        pantalla(base, archivo, 640, 250, 1180, 720, t, prog(t, 0.4, 0.9), zoom=zoom, foco=foco, titulo=nombre)
        for i, p in enumerate(puntos):
            b = prog(t, 1.2 + i * 0.9, 0.7)
            y = 300 + i * 150
            check(d, 150, y + 30, 26, b, NARANJA if i % 2 == 0 else VERDE)
            for j, linea in enumerate(p):
                text(d, (195, y + 10 + j * 40), linea, F(32, "Bold" if j == 0 else "SemiBold"),
                     TITULO if j == 0 else TEXTO, b)
    return esc

esc_flota = escena_captura(1, "Seguimiento de flota en vivo", "flota_alertas.jpg", "Mapa de flota",
                           [["Posición GPS", "en vivo"], ["Alertas de", "cada vehículo"], ["Exceso de velocidad,", "desvíos y paradas"]],
                           foco=(0.6, 0.3), zoom=(1.0, 1.15))
esc_despachos = escena_captura(2, "Gestión de despachos", "despachos.jpg", "Control del despacho vehicular",
                               [["Llamados y", "revisiones"], ["Salidas de", "cada base"], ["Exportación", "inmediata"]],
                               foco=(0.0, 0.0), zoom=(1.2, 1.35))
esc_control = escena_captura(3, "Centro de control vehicular", "centro_control.jpg", "Centro de control",
                             [["Qué está", "operando"], ["Qué está", "en taller"], ["Qué requiere", "atención"]],
                             foco=(0.0, 0.0), zoom=(1.0, 1.12))
esc_pesajes = escena_captura(4, "Pesajes y disposición final", "toneladas.jpg", "Toneladas dispuestas por año",
                             [["Toneladas", "por mes"], ["Comparación", "frente a la meta"], ["Crecimiento", "año a año"]],
                             foco=(0.0, 0.0), zoom=(1.0, 1.2))

def esc_integracion(base, d, t, dur):
    encabezado(base, d, t, "Integración y trazabilidad", "Una operación conectada vale más")
    cx, cy = W / 2, 545
    nodos = [(-560, -150, NARANJA, "FLOTA Y GPS", "Ubicación y eventos"),
             (560, -150, VERDE, "BASES Y MOVIMIENTOS", "Entradas, salidas y zonas"),
             (-560, 150, VERDE, "DESPACHOS", "Llamados y novedades"),
             (560, 150, NARANJA, "PESAJES Y DISPOSICIÓN", "Toneladas dispuestas")]
    for i, (dx, dy, c, h, s) in enumerate(nodos):
        l = prog(t, 1.8 + i * 0.6, 0.8)
        if l > 0:
            d.line([(cx, cy), (cx + dx * l, cy + dy * l)], fill=N4, width=6)
    for i, (dx, dy, c, h, s) in enumerate(nodos):
        a = prog(t, 2.3 + i * 0.6, 0.6)
        x, y = cx + dx, cy + dy
        r = 62 * (0.6 + 0.4 * a)
        if a > 0.01:
            d.ellipse([x - r, y - r, x + r, y + r], fill=mix(FONDO, c, a))
            d.ellipse([x - 16, y - 16, x + 16, y + 16], fill=mix(FONDO, BLANCO, a))
        text(d, (x, y + 95), h, F(30, "ExtraBold"), c if c == NARANJA else VERDE_OSC, a, "mm")
        text(d, (x, y + 135), s, F(24, "SemiBold"), TEXTO, a, "mm")
    a = prog(t, 0.8, 0.8)
    rx, ry = 230 * (0.7 + 0.3 * a), 110 * (0.7 + 0.3 * a)
    if a > 0.01:
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], fill=mix(FONDO, NARANJA, a))
    text(d, (cx, cy), "SIAM5", F(72, "ExtraBold"), BLANCO, a, "mm", bg=NARANJA)
    pasos = ["Capturar", "Validar", "Consolidar", "Consultar"]
    for i, p in enumerate(pasos):
        b = prog(t, 5.0 + i * 0.5, 0.5)
        x = 560 + i * 270
        rrect(d, [x - 110, 940, x + 110, 1000], 30, fill=N5 if i % 2 == 0 else V_CLARO, a=b)
        text(d, (x, 970), p, F(28, "Bold"), TITULO if i % 2 == 0 else VERDE_OSC, b, "mm",
             bg=N5 if i % 2 == 0 else V_CLARO)
        if i < 3: text(d, (x + 135, 970), "→", F(34, "Bold"), GRIS, b, "mm")

def esc_autonomia(base, d, t, dur):
    encabezado(base, d, t, "Más autonomía tecnológica", "Una plataforma propia de Emvarias")
    a = prog(t, 1.0, 0.8)
    x, y = 110, 300
    rrect(d, [x, y, x + 760, y + 520], 24, fill=(244, 242, 240), outline=(220, 216, 212), width=2, a=a)
    text(d, (x + 50, y + 50), "MODELO CONTRATADO", F(36, "ExtraBold"), GRIS, a, bg=(244, 242, 240))
    for i, s in enumerate(["Plataforma externa", "Costos atados al contrato", "Cambios sujetos al proveedor"]):
        text(d, (x + 50, y + 150 + i * 110), "•  " + s, F(32, "SemiBold"), GRIS, a, bg=(244, 242, 240))
    c = prog(t, 2.6, 0.8)
    if c > 0:
        ax = 900 + int(110 * c)
        d.line([(900, 560), (ax, 560)], fill=NARANJA, width=10)
        d.polygon([(ax, 535), (ax + 40, 560), (ax, 585)], fill=NARANJA)
    b = prog(t, 3.2, 0.8)
    x = 1060
    rrect(d, [x + 6, y + 10, x + 756, y + 530], 24, fill=(236, 226, 216), a=b)
    rrect(d, [x, y, x + 750, y + 520], 24, fill=BLANCO, outline=NARANJA, width=4, a=b)
    text(d, (x + 50, y + 50), "CAPACIDAD SIAM5", F(36, "ExtraBold"), NARANJA, b, bg=BLANCO)
    for i, s in enumerate(["Plataforma institucional", "Mejoras según necesidades", "Integración progresiva"]):
        e = prog(t, 4.0 + i * 0.9, 0.6)
        check(d, x + 75, y + 168 + i * 110, 24, e, VERDE, bg=BLANCO)
        text(d, (x + 120, y + 150 + i * 110), s, F(32, "Bold"), TEXTO, e, bg=BLANCO)
    text(d, (W / 2, 950), "Emvarias decide cómo evoluciona su tecnología y hace un mejor uso de los recursos.",
         F(32, "Bold"), TITULO, prog(t, 6.5, 1.0), "mm")

def esc_proposito(base, d, t, dur):
    encabezado(base, d, t, "Tecnología con propósito", "Alineado con el compromiso social")
    text(d, (110, 280), "de Emvarias y del Grupo EPM", F(40, "Bold"), NARANJA, prog(t, 0.8, 0.8))
    pares = [("Flota visible", "Servicio más oportuno a la ciudadanía"),
             ("Trazabilidad", "Transparencia en la gestión"),
             ("Control de pesajes", "Cuidado del medio ambiente"),
             ("Plataforma propia", "Cuidado de los recursos públicos")]
    for i, (izq, der) in enumerate(pares):
        st = 2.0 + i * 3.6
        a = prog(t, st, 0.7)
        y = 380 + i * 150
        rrect(d, [110, y, 700, y + 115], 22, fill=BLANCO, outline=NARANJA, width=3, a=a)
        text(d, (405, y + 58), izq, F(38, "Bold"), TITULO, a, "mm", bg=BLANCO)
        l = prog(t, st + 0.6, 0.8)
        if l > 0:
            xe = 720 + int(400 * l)
            d.line([(720, y + 58), (xe, y + 58)], fill=VERDE, width=7)
            d.ellipse([xe - 12, y + 46, xe + 12, y + 70], fill=VERDE)
        b = prog(t, st + 1.2, 0.7)
        rrect(d, [1140, y, 1810, y + 115], 22, fill=NARANJA, a=b)
        text(d, (1475, y + 58), der, F(32, "Bold"), BLANCO, b, "mm", bg=NARANJA)

def esc_futuro(base, d, t, dur):
    encabezado(base, d, t, "Visión estratégica", "Preparada para el futuro de Emvarias")
    pilares = [("01", "AUTONOMÍA"), ("02", "INTEGRACIÓN"), ("03", "TRAZABILIDAD"),
               ("04", "INTELIGENCIA"), ("05", "ESCALABILIDAD")]
    cols = [NARANJA, VERDE_OSC, TITULO, NARANJA, VERDE_OSC]
    for i, (n, p) in enumerate(pilares):
        a = prog(t, 0.8 + i * 0.4, 0.7)
        x = 110 + i * 345
        rrect(d, [x, 330 + 40 * (1 - a), x + 315, 610], 22, fill=BLANCO, outline=cols[i], width=3, a=a)
        text(d, (x + 157, 410 + 40 * (1 - a)), n, F(64, "ExtraBold"), cols[i], a, "mm", bg=BLANCO)
        text(d, (x + 157, 530), p, F(28, "ExtraBold"), TEXTO, a, "mm", bg=BLANCO)
    b = prog(t, 3.5, 0.9)
    rrect(d, [110, 700, 1810, 900], 30, fill=NARANJA, a=b)
    text(d, (W / 2, 765), "Objetivo de transición", F(30, "SemiBold"), BLANCO, b, "mm", bg=NARANJA)
    text(d, (W / 2, 835), "SIAM5 a partir del 1 de enero de 2027", F(56, "ExtraBold"), BLANCO, b, "mm", bg=NARANJA)

def esc_cierre(base, d, t, dur):
    corte = dur - 3.5
    if t < corte:
        d.rectangle([0, 0, W, H], fill=BLANCO)
        a = prog(t, 0.2, 1.0)
        pegar(base, img("siam5_logo.png", alto=440), 560, 470, a, 0.85 + 0.15 * a)
        text(d, (1000, 330), "La operación de hoy,", F(56, "Bold"), TEXTO, prog(t, 1.0, 0.8), bg=BLANCO)
        text(d, (1000, 405), "preparada para la", F(56, "Bold"), TEXTO, prog(t, 1.3, 0.8), bg=BLANCO)
        text(d, (1000, 480), "ciudad de mañana.", F(56, "ExtraBold"), NARANJA, prog(t, 1.6, 0.8), bg=BLANCO)
        b = prog(t, 2.6, 0.9)
        pegar(base, logo("emvarias.png", 130), 1185, 780, b)
        pegar(base, logo("epm.png", 112), 1560, 780, b)
        d.rectangle([0, H - 14, W, H], fill=NARANJA)
    else:
        base.paste(fondo_portada(), (0, 0))
        logos_portada(base, 1.0)
        pegar(base, img("siam5_logo.png", alto=300), 330, 300)
        d.text((560, 300), "¡Gracias!", font=F(170, "ExtraBold"), fill=NARANJA, anchor="lm")
        d.text((110, 930), "Comprometidos con la ciudad", font=F(52, "Bold"), fill=BLANCO, anchor="ls")
        a = clamp((t - corte) / 0.6)
        if a < 1:
            blanco = Image.new("RGB", (W, H), BLANCO)
            base.paste(Image.blend(blanco, base, a))

ESCENAS = [  # (función, segundos) — coinciden con NARRATIVA.md
    (esc_portada, 8), (esc_compromiso, 15), (esc_que_es, 11),
    (esc_flota, 7), (esc_despachos, 6), (esc_control, 9), (esc_pesajes, 7),
    (esc_integracion, 10), (esc_autonomia, 11), (esc_proposito, 19),
    (esc_futuro, 9), (esc_cierre, 11),
]

def main(solo=None):
    total = sum(d for _, d in ESCENAS)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                           "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT],
                          stdin=subprocess.PIPE)
    t0 = 0
    for fn, dur in ESCENAS:
        for n in range(int(dur * FPS)):
            t = n / FPS
            base = Image.new("RGB", (W, H), FONDO)
            d = ImageDraw.Draw(base)
            if fn not in (esc_portada, esc_cierre):
                fondo(base, d, t0 + t)
            fn(base, d, t, dur)
            if fn not in (esc_portada, esc_cierre):
                d.rectangle([0, H - 8, int(W * (t0 + t) / total), H], fill=NARANJA)
            fade = min(clamp(t / 0.35), clamp((dur - t) / 0.35))
            if fn is esc_portada: fade = min(1, clamp((dur - t) / 0.35))
            if fn is esc_cierre: fade = clamp(t / 0.35)
            if fade < 1:
                base = Image.blend(Image.new("RGB", (W, H), BLANCO), base, fade)
            ff.stdin.write(base.tobytes())
        t0 += dur
    ff.stdin.close(); ff.wait()
    print(f"Listo: {OUT} ({total} s)")

if __name__ == "__main__":
    main()
