"""
==== Tarjetas de proyectos y stack del README ====
Genera en assets/:
  proyecto-*.svg  una tarjeta por proyecto con la captura dentro, etiquetas y texto
  stack-*.svg     una tarjeta por área del stack, pensadas para ir de dos en dos
  boton-*.svg     cápsulas de enlace (Demo, Código...) que van debajo de cada proyecto

GitHub no admite CSS en el README y dibuja las tablas con bordes rectos, por eso
todo va en SVG. Un SVG dentro de un <img> no puede cargar nada de fuera: la
captura se incrusta en base64 y los iconos se leen de scripts/iconos/.

Uso:  python scripts/tarjetas.py              genera las tarjetas
      python scripts/tarjetas.py --iconos     descarga antes los iconos que falten
"""
import base64
import re
import sys
import urllib.request
from pathlib import Path
from xml.sax.saxutils import escape

RAIZ = Path(__file__).resolve().parent.parent
ASSETS = RAIZ / "assets"
ICONOS = Path(__file__).resolve().parent / "iconos"
# Versión fija para que los iconos no cambien solos al regenerar
SIMPLE_ICONS = "https://cdn.jsdelivr.net/npm/simple-icons@15/icons/{}.svg"

SANS = "'Outfit', -apple-system, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "'JetBrains Mono', ui-monospace, SFMono-Regular, Consolas, 'Liberation Mono', monospace"
SUPERFICIE = "#14171e"

# (nombre, color de la marca, icono de Simple Icons o None si no tiene)
T = {
    "React": ("#61dafb", "react"), "TypeScript": ("#3178c6", "typescript"),
    "Supabase": ("#3ecf8e", "supabase"), "PostgreSQL · RLS": ("#4169e1", "postgresql"),
    "PostgreSQL": ("#4169e1", "postgresql"), "Node.js": ("#5fa04e", "nodedotjs"),
    "Laravel": ("#ff2d20", "laravel"), "OpenAPI": ("#6ba539", "openapiinitiative"),
    "Three.js": ("#ffffff", "threedotjs"), "GSAP": ("#88ce02", "greensock"),
    "JavaScript": ("#f7df1e", "javascript"), "Canvas": ("#e34f26", "html5"),
    "Vercel Functions": ("#ffffff", "vercel"), "IA": ("#cbd2de", None),
    "Vite": ("#646cff", "vite"), "Tailwind CSS": ("#06b6d4", "tailwindcss"),
    "HTML5": ("#e34f26", "html5"), "CSS": ("#1572b6", "css"),
    "PHP": ("#777bb4", "php"), "SQL": ("#8b95a7", None), "Java": ("#ed8b00", "openjdk"),
    "Hibernate": ("#bcae79", "hibernate"), "Python": ("#3776ab", "python"),
    "LLM con herramientas": ("#cbd2de", None), "Telegram · grammY": ("#26a5e4", "telegram"),
    "Git": ("#f05032", "git"), "GitHub Actions": ("#2088ff", "githubactions"),
    "Docker": ("#2496ed", "docker"), "Pest": ("#f472b6", None),
    "Maven": ("#c71a36", "apachemaven"), "JUnit": ("#25a162", "junit5"),
    "Vercel": ("#ffffff", "vercel"), "Render": ("#ffffff", "render"),
    "WebGL": ("#ffffff", "webgl"),
}

PROYECTOS = [
    ("distributech", "DistribuTech Pro", "distributech.png",
     ["React", "TypeScript", "Supabase", "PostgreSQL · RLS"],
     "Plataforma B2B de cotizaciones con control de stock."),
    ("agente-citas", "Agente de citas con IA", "agente-citas.jpg",
     ["Node.js", "TypeScript", "Laravel", "OpenAPI"],
     "Asistente para un centro médico ficticio que atiende por Telegram y por chat web. "
     "Consulta, reserva, cambia y cancela citas con herramientas: la IA propone y el paciente "
     "confirma con un botón. Si hace falta, pasa la conversación a una persona."),
    ("studios-bz", "Studios BZ", "studios-bz.jpg",
     ["HTML5", "CSS", "JavaScript"],
     "Web de Studios BZ, dedicada al montaje de vídeo: un videoclip que se reproduce dentro de las letras BZ, "
     "barras con la onda de la canción y cristal líquido con filtros SVG. Sin framework ni librerías."),
    ("banos-celsius", "Baños Celsius", "banos-celsius.jpg",
     ["WebGL", "GSAP", "JavaScript", "Vite"],
     "Web de un baño de vapor y sauna de barrio en València, negocio ficticio, con logo e identidad propios: "
     "agua en WebGL en la portada, el circuito de 4 a 90 grados contado con el scroll y reserva de franjas con aforo."),
    ("portfolio", "Portfolio", "portfolio.jpg",
     ["Three.js", "GSAP", "JavaScript"],
     "Web con carrusel 3D en Three.js, animaciones con GSAP y cristal líquido con filtros SVG."),
    ("shenron", "Shenron", "shenron.jpg",
     ["Canvas", "Vercel Functions", "IA"],
     "Web narrativa guiada por el scroll con un oráculo con IA: el dragón responde a cada deseo con su propia voz."),
]

STACK = [
    ("frontend", "Frontend", ["React", "TypeScript", "Vite", "Tailwind CSS", "HTML5", "CSS", "JavaScript", "Three.js"]),
    ("backend", "Datos y backend", ["Node.js", "PHP", "Laravel", "PostgreSQL", "Supabase", "SQL", "Java", "Hibernate", "Python"]),
    ("ia", "IA y bots", ["LLM con herramientas", "Telegram · grammY"]),
    ("herramientas", "Herramientas", ["Git", "GitHub Actions", "Docker", "Pest", "Maven", "JUnit", "Vercel", "Render"]),
]

# Retraso del reflejo en segundos: en orden de izquierda a derecha para que recorra cada fila como una ola
BOTONES = {"Demo": 0, "Web": 0, "Panel demo": .2, "Telegram": .4, "Código": .6}

# Ancho estimado de cada letra a 13 px seminegrita (como en contacto.py); textLength corrige la diferencia real
ANCHAS, ESTRECHAS = set("mwMW@"), set("iljt.·-r:, ")


def ancho_texto(texto, tam):
    return sum(11 if c in ANCHAS else 4.4 if c in ESTRECHAS else 7.4 for c in texto) * tam / 13


def partir(texto, tam, ancho):
    lineas, actual = [], ""
    for palabra in texto.split():
        prueba = f"{actual} {palabra}".strip()
        if ancho_texto(prueba, tam) > ancho and actual:
            lineas.append(actual)
            actual = palabra
        else:
            actual = prueba
    return lineas + [actual]


def mezcla(color, fondo, peso):
    a = [int(color[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(fondo[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * peso + y * (1 - peso)):02x}" for x, y in zip(a, b))


def icono(slug):
    if not slug:
        return None
    ruta = ICONOS / f"{slug}.svg"
    if not ruta.exists():
        return None
    trazo = re.search(r' d="([^"]+)"', ruta.read_text(encoding="utf-8"))
    return trazo.group(1) if trazo else None


def descargar_iconos():
    ICONOS.mkdir(exist_ok=True)
    for slug in sorted({s for _, s in T.values() if s}):
        ruta = ICONOS / f"{slug}.svg"
        if ruta.exists():
            continue
        try:
            peticion = urllib.request.Request(SIMPLE_ICONS.format(slug), headers={"User-Agent": "readme-tarjetas"})
            with urllib.request.urlopen(peticion, timeout=15) as r:
                contenido = r.read()
            # Solo se guarda un SVG de verdad: lo que ya existe no se vuelve a descargar
            if not contenido.lstrip().startswith(b"<svg"):
                raise ValueError("la respuesta no es un SVG")
            ruta.write_bytes(contenido)
            print(f"Icono {slug}")
        except Exception as e:
            print(f"Sin icono {slug}: {e}")


ALTO_CAPSULA, TAM_CAPSULA, HUECO = 44, 20, 10


def capsula(nombre, x, y):
    """Devuelve (svg, ancho) de una etiqueta con icono o punto del color de la marca."""
    color, slug = T[nombre]
    trazo = icono(slug)
    texto = ancho_texto(nombre, TAM_CAPSULA)
    ancho = 14 + 20 + 10 + texto + 18
    r = ALTO_CAPSULA / 2
    marca = (f'<g transform="translate({x + 14} {y + 12}) scale(.8333)"><path d="{trazo}" fill="{color}"/></g>' if trazo
             else f'<circle cx="{x + 24}" cy="{y + r}" r="5" fill="{color}"/>')
    svg = (f'<rect x="{x}" y="{y}" width="{ancho:.1f}" height="{ALTO_CAPSULA}" rx="{r}" fill="{mezcla(color, SUPERFICIE, .12)}" '
           f'stroke="{color}" stroke-opacity=".45"/>{marca}'
           f'<text x="{x + 44}" y="{y + r + 7}" class="sans" font-size="{TAM_CAPSULA}" font-weight="600" fill="#e6edf3" '
           f'textLength="{texto:.1f}" lengthAdjust="spacingAndGlyphs">{escape(nombre)}</text>')
    return svg, ancho


def capsulas(nombres, x0, y0, ancho_max):
    """Coloca las etiquetas en filas; devuelve (svg, alto total)."""
    partes, x, y = [], x0, y0
    for n in nombres:
        _, ancho = capsula(n, 0, 0)
        if x > x0 and x + ancho > x0 + ancho_max:
            x, y = x0, y + ALTO_CAPSULA + HUECO
        partes.append(capsula(n, x, y)[0])
        x += ancho + HUECO
    return "".join(partes), y + ALTO_CAPSULA - y0


def marco(ancho, alto, cuerpo, titulo, extra_defs=""):
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}" role="img" aria-label="{escape(titulo, {'"': '&quot;'})}">
  <!-- Generado por scripts/tarjetas.py: no editar a mano -->
  <defs>
    <linearGradient id="fondo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#06070a"/><stop offset="1" stop-color="#0c0e13"/></linearGradient>
    <radialGradient id="brillo" cx=".85" cy="0" r=".7"><stop offset="0" stop-color="#ffffff" stop-opacity=".07"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
    <pattern id="rejilla" width="32" height="32" patternUnits="userSpaceOnUse"><path d="M32 0H0V32" fill="none" stroke="#ffffff" stroke-opacity=".03"/></pattern>
    <clipPath id="marco"><rect width="{ancho}" height="{alto}" rx="16"/></clipPath>{extra_defs}
  </defs>
  <style>
    .sans {{ font-family: {SANS}; }}
    .mono {{ font-family: {MONO}; }}
  </style>
  <g clip-path="url(#marco)">
    <rect width="{ancho}" height="{alto}" fill="url(#fondo)"/>
    <rect width="{ancho}" height="{alto}" fill="url(#rejilla)"/>
    <rect width="{ancho}" height="{alto}" fill="url(#brillo)"/>
  </g>
  <rect x=".5" y=".5" width="{ancho - 1}" height="{alto - 1}" rx="16" fill="none" stroke="#ffffff" stroke-opacity=".13"/>
{cuerpo}
</svg>
"""


def tarjeta_proyecto(indice, clave, titulo, captura, tags, texto):
    ancho, alto, borde = 1280, 460, 36
    foto_w, foto_h = 660, alto - 2 * borde
    foto_izquierda = indice % 2 == 0
    foto_x = borde if foto_izquierda else ancho - borde - foto_w
    texto_x = foto_x + foto_w + 52 if foto_izquierda else borde + 20
    texto_w = ancho - foto_w - 2 * borde - 72

    ruta = ASSETS / captura
    if not ruta.exists():
        sys.exit(f"Falta la captura assets/{captura}: guárdala ahí o corrige su nombre en PROYECTOS")
    tipo = "image/png" if ruta.suffix.lower() == ".png" else "image/jpeg"
    datos = base64.b64encode(ruta.read_bytes()).decode()
    defs = f'\n    <clipPath id="foto"><rect x="{foto_x}" y="{borde}" width="{foto_w}" height="{foto_h}" rx="12"/></clipPath>'

    # Margen de 24 px porque el ancho es estimado y GitHub usa la fuente de respaldo
    lineas = partir(texto, 20, texto_w - 24)
    etiquetas, alto_etiquetas = capsulas(tags, texto_x, 0, texto_w)
    bloque = 44 + 22 + alto_etiquetas + 26 + len(lineas) * 28
    y = (alto - bloque) / 2

    cuerpo = (
        f'  <image x="{foto_x}" y="{borde}" width="{foto_w}" height="{foto_h}" preserveAspectRatio="xMidYMin slice" '
        f'clip-path="url(#foto)" href="data:{tipo};base64,{datos}"/>\n'
        f'  <rect x="{foto_x + .5}" y="{borde + .5}" width="{foto_w - 1}" height="{foto_h - 1}" rx="12" fill="none" stroke="#ffffff" stroke-opacity=".12"/>\n'
        f'  <text x="{texto_x}" y="{y + 36}" class="sans" font-size="40" font-weight="700" letter-spacing="-.5" fill="#ffffff">{escape(titulo)}</text>\n'
        f'  <g transform="translate(0 {y + 66})">{etiquetas}</g>\n'
    )
    base = y + 66 + alto_etiquetas + 26
    for i, linea in enumerate(lineas):
        cuerpo += f'  <text x="{texto_x}" y="{base + 20 + i * 28}" class="sans" font-size="20" fill="#cbd2de">{escape(linea)}</text>\n'

    alt = f"{titulo}. {texto} Hecho con {', '.join(tags)}."
    return marco(ancho, alto, cuerpo, alt, defs)


ANCHO_STACK, MARGEN_STACK = 600, 28


def alto_stack(nombres):
    return 32 + 18 + 24 + capsulas(nombres, MARGEN_STACK, 0, ANCHO_STACK - 2 * MARGEN_STACK)[1] + 32


def tarjeta_stack(etiqueta, nombres, alto):
    etiquetas, _ = capsulas(nombres, MARGEN_STACK, 32 + 18 + 24, ANCHO_STACK - 2 * MARGEN_STACK)
    cuerpo = (f'  <text x="{MARGEN_STACK}" y="{32 + 14}" class="mono" font-size="15" font-weight="600" letter-spacing="3.5" fill="#8b95a7">{escape(etiqueta.upper())}</text>\n'
              f'  {etiquetas}')
    return marco(ANCHO_STACK, alto, cuerpo, f"{etiqueta}: {', '.join(nombres)}")


def boton(texto, retraso):
    alto = 40
    ancho = round(18 + ancho_texto(texto, 14) + 8 + 10 + 18)
    r = (alto - 1) / 2
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{ancho}" height="{alto}" viewBox="0 0 {ancho} {alto}" role="img" aria-label="{escape(texto)}">
  <!-- Generado por scripts/tarjetas.py: no editar a mano -->
  <defs>
    <linearGradient id="fondo" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1c2029"/><stop offset="1" stop-color="#0c0e13"/></linearGradient>
    <linearGradient id="borde" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#ffffff" stop-opacity=".7"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".18"/><stop offset="1" stop-color="#ffffff" stop-opacity=".45"/></linearGradient>
    <linearGradient id="reflejo" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#ffffff" stop-opacity="0"/><stop offset=".5" stop-color="#ffffff" stop-opacity=".28"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></linearGradient>
    <radialGradient id="halo" cx=".5" cy="0" r=".9"><stop offset="0" stop-color="#ffffff" stop-opacity=".14"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient>
    <clipPath id="capsula"><rect x=".5" y=".5" width="{ancho - 1}" height="{alto - 1}" rx="{r}"/></clipPath>
  </defs>
  <style>
    .reflejo {{ transform: translateX(-60px); animation: barrido 4.5s ease-in-out {retraso}s infinite; }}
    .flecha {{ animation: empuje 4.5s ease-in-out {retraso}s infinite; }}
    @keyframes barrido {{ 0% {{ transform: translateX(-60px); }} 30%, 100% {{ transform: translateX({ancho + 20}px); }} }}
    @keyframes empuje {{ 0%, 12%, 34%, 100% {{ transform: translate(0, 0); }} 22% {{ transform: translate(2px, -2px); }} }}
    @media (prefers-reduced-motion: reduce) {{ .reflejo {{ display: none; }} .flecha {{ animation: none; }} }}
  </style>
  <g clip-path="url(#capsula)">
    <rect width="{ancho}" height="{alto}" fill="url(#fondo)"/>
    <rect width="{ancho}" height="{alto}" fill="url(#halo)"/>
    <g transform="skewX(-20)"><rect class="reflejo" x="0" y="0" width="40" height="{alto}" fill="url(#reflejo)"/></g>
  </g>
  <rect x=".5" y=".5" width="{ancho - 1}" height="{alto - 1}" rx="{r}" fill="none" stroke="url(#borde)"/>
  <path d="M{r} 1.5H{ancho - r}" stroke="#ffffff" stroke-opacity=".35" stroke-linecap="round"/>
  <text x="18" y="25" font-family="{SANS}" font-size="14" font-weight="600" fill="#ffffff" textLength="{ancho_texto(texto, 14):.1f}" lengthAdjust="spacingAndGlyphs">{escape(texto)}</text>
  <path class="flecha" d="M{ancho - 26} {alto / 2 + 4}l7-7m-5 0h5v5" fill="none" stroke="#cbd2de" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/>
</svg>
"""


def guardar(nombre, svg):
    (ASSETS / nombre).write_text(svg, encoding="utf-8")
    print(f"Guardado {nombre}")


if __name__ == "__main__":
    if "--iconos" in sys.argv:
        descargar_iconos()
    sin_icono = sorted({n for n, (_, s) in T.items() if s and not icono(s)})
    if sin_icono:
        print("Aviso: sin icono, se dibuja un punto:", ", ".join(sin_icono))

    for i, (clave, *resto) in enumerate(PROYECTOS):
        guardar(f"proyecto-{clave}.svg", tarjeta_proyecto(i, clave, *resto))
    # Todas las tarjetas del stack con el mismo alto para que la rejilla de dos en dos cuadre
    alto = max(alto_stack(nombres) for _, _, nombres in STACK)
    for clave, etiqueta, nombres in STACK:
        guardar(f"stack-{clave}.svg", tarjeta_stack(etiqueta, nombres, alto))
    for texto, retraso in BOTONES.items():
        guardar(f"boton-{texto.lower().replace('ó', 'o').replace(' ', '-')}.svg", boton(texto, retraso))
