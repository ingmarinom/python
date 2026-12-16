# SIAM5 — Guion de narración (vídeo de 1:31)

**Tono:** cercano, seguro y orgulloso. Ritmo pausado (unas 2,5 palabras por segundo).
Haga una pausa breve en cada `/`. Los tiempos coinciden con el vídeo; si termina antes, deje silencio: la imagen sigue.

---

### 0:00 – 0:07 · Apertura
**En pantalla:** "SIAM5 — La nueva generación del sistema de Emvarias"

> Esto es SIAM5. / La nueva generación del sistema que acompaña la operación de Emvarias.

### 0:07 – 0:19 · Nuestro compromiso
**En pantalla:** "Cuidar la ciudad es un compromiso social" · Ambiente sano · Servicio confiable · Gestión transparente

> En Emvarias y en el Grupo EPM, cuidar la ciudad es un compromiso social: / un ambiente más sano, / un servicio confiable / y una gestión transparente para todas las personas.

### 0:19 – 0:28 · El reto
**En pantalla:** Sistema anterior "al límite" → SIAM5

> Para cumplir ese compromiso, la tecnología también debía evolucionar. / Nuestro sistema anterior había llegado a su límite.

### 0:28 – 0:42 · La solución
**En pantalla:** Interfaz · Servicios · Seguridad · Calidad

> Por eso construimos SIAM5 sobre una arquitectura moderna: / una interfaz en React y TypeScript, / servicios en Node, / seguridad con permisos por rol / y pruebas automáticas en cada módulo.

### 0:42 – 0:53 · Cómo lo hicimos
**En pantalla:** Módulos que pasan de "Legado" a "SIAM5"

> Migramos módulo a módulo, / garantizando que cada pantalla haga exactamente lo mismo que antes, / sin poner en riesgo la operación diaria.

### 0:53 – 1:04 · El resultado
**En pantalla:** "Más rápido. Más seguro. Más fácil." + tablero

> El resultado: / un sistema más rápido, más seguro y más fácil de usar, / con información confiable para tomar mejores decisiones.

### 1:04 – 1:21 · Tecnología con propósito
**En pantalla:** Eficiencia → Cuidado de los recursos públicos · Trazabilidad → Transparencia · Información confiable → Mejor servicio de aseo · Datos para decidir → Protección del medio ambiente

> Y cada línea de código responde a nuestro propósito: / eficiencia que cuida los recursos públicos, / trazabilidad que fortalece la transparencia, / información confiable para prestar un mejor servicio de aseo / y datos que nos ayudan a proteger el medio ambiente.

### 1:21 – 1:31 · Cierre
**En pantalla:** "SIAM5 — Tecnología con propósito" · Emvarias · Grupo EPM

> SIAM5. / Tecnología con propósito. / Emvarias, Grupo EPM: / comprometidos con la ciudad.

---

## Cómo unir su voz al vídeo

**Opción A — Me lo envía y yo lo uno.** Grábese leyendo el guion (nota de voz del celular, mp3, m4a o wav) mientras ve el vídeo, súbalo a esta conversación y le devuelvo `siam5_promo_final.mp4`.

**Opción B — Usted mismo, sin programas técnicos.** En CapCut, Clipchamp (viene en Windows) o iMovie: importe el vídeo y su audio, póngalos en la línea de tiempo empezando en 0:00 y exporte en 1080p.

**Opción C — Con ffmpeg:** `./unir_audio.sh mi_voz.m4a` (normaliza el volumen y genera `siam5_promo_final.mp4`).

**Consejos de grabación:** lugar silencioso, celular a un palmo de la boca, y grabe con el vídeo reproduciéndose en silencio para seguir los tiempos.

## Logos y colores corporativos

- Logos en `logos/emvarias.png` y `logos/epm.png` (el de EPM se convirtió a fondo transparente). Se muestran sobre un panel blanco en la apertura, en la esquina superior derecha de cada escena y en el cierre.
- Paleta tomada de los logos: verde EPM `#007A33`, verde lima Emvarias `#94D60A` y naranja Emvarias `#EB7B20`. Para ajustarla al manual de marca:
  `COLOR_PRIMARIO="#XXXXXX" COLOR_SECUNDARIO="#XXXXXX" COLOR_ACENTO="#XXXXXX" python3 generar_video.py`
