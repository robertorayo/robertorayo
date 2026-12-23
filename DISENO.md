# Diseño del README de perfil — decisiones tomadas

## Noviembre de 2026

- **Base elegida:** boceto C «vitrina» (cabecera con línea de terminal animada y proyectos en filas alternas con captura), adaptado a la estética del portfolio.
- **Paleta:** la monocroma del portfolio: negros `#06070a` y `#0c0e13`, superficie `#14171e`, textos `#ffffff`, `#cbd2de`, `#8b95a7` y `#4f5868`, bordes blancos con poca opacidad. Sin colores de acento.
- **Cabecera (`assets/banner.svg`):** solo versión oscura (decidido así aunque GitHub esté en tema claro). Rejilla tenue, brillo blanco arriba a la derecha, «PORTFOLIO · DESARROLLADOR FULL-STACK» en monoespaciada, el nombre en degradado de blanco a plata y una línea `>` que escribe tres frases sacadas de la descripción. Animación con CSS dentro del SVG; con `prefers-reduced-motion` se queda la primera frase escrita.
- **Tipografía:** Outfit y JetBrains Mono, como el portfolio, con fuentes del sistema de respaldo. No se incrustan en el SVG: en GitHub se verá la de respaldo.
- **Proyectos:** tabla HTML con captura y texto alternados (DistribuTech Pro, Agente de citas, Portfolio y Shenron). Capturas en color, guardadas en `assets/`. Etiquetas de tecnología con shields.io en `#14171e` y logotipos en `#cbd2de`.
- **Contenido:** el mismo que el README anterior (descripción, proyectos con sus enlaces, stack por áreas y contacto con correo).
- **Sin párrafo de descripción:** repetía la bio del perfil y las frases del banner. Se queda solo la bio.
- **Stack:** cada área de la tabla con insignias de shields.io `for-the-badge` en el color de cada marca (excepción a la paleta monocroma, a propósito). Lo que no tiene logotipo (SQL, LLM con herramientas, Pest) va sin icono.
- **Lenguajes (`assets/lenguajes.svg`):** tarjeta propia generada por `scripts/lenguajes.py`, que suma los bytes por lenguaje de los repositorios públicos propios (sin forks) con la API de GitHub. Linguist ya excluye `vendor/`. Es estática: para ponerla al día se vuelve a ejecutar el script y se hace commit. Se descartó gitskins.com por la misma razón que github-readme-stats (servicio externo) y una Action con commits automáticos a `main`.
- **Contacto (`assets/contacto-*.svg`):** cápsulas monocromas con icono redondo, etiqueta y dato, generadas por `scripts/contacto.py`. El enlace va en el README, alrededor de cada imagen.
- **Descartado:** estadísticas de github-readme-stats (poco fiables y cifras que no aportan), gráfico de contribuciones con serpiente (GitHub ya lo muestra en el perfil), versión clara de la cabecera, bocetos A (tarjetas 2×2) y B (solo texto y tabla) y la paleta azul y violeta del primer boceto C.

## Diciembre de 2026

- **Estilo uniforme:** el README mezclaba el banner redondeado con tablas de bordes rectos (GitHub no admite CSS y siempre dibuja así las tablas). Proyectos y stack pasan a tarjetas SVG con el mismo marco que el banner (`rx=16`, rejilla, brillo y borde blanco tenue), generadas por `scripts/tarjetas.py`.
- **Proyectos:** una tarjeta por proyecto (`assets/proyecto-*.svg`) con la captura incrustada en base64, en filas alternas como antes. Dentro de un `<img>` un SVG no admite enlaces, así que los enlaces van debajo, en cápsulas (`assets/boton-*.svg`). Se eligió la opción A de las tres previsualizaciones.
- **Etiquetas:** cápsulas oscuras con el icono y el borde del color de cada marca, iguales en proyectos y stack. Sustituyen a las insignias de shields.io (monocromas en proyectos y de color sólido `for-the-badge` en el stack). Los iconos son de Simple Icons, guardados en `scripts/iconos/`; lo que no tiene icono lleva un punto.
- **Stack:** cuatro tarjetas (`assets/stack-*.svg`) de dos en dos con el mismo alto (la opción C). Esto reemplaza lo anterior de la rejilla 2×2 descartada solo para el stack; los proyectos siguen en filas.
- **Sustituye** lo de noviembre sobre Proyectos y Stack (tablas con shields.io) y amplía la excepción de la paleta: el color de cada marca aparece en todas las etiquetas, no solo en el stack.
- **Texto alternativo:** la descripción ya solo existe dentro de la imagen, así que el `alt` de cada tarjeta en el README repite el texto completo, las tecnologías y qué muestra la captura. Si cambia el texto en el script, hay que cambiarlo también ahí.
- **Sin rótulo numerado en los proyectos:** se quita la línea monoespaciada «01 · B2B», «02 · IA»… de encima del título; no aportaba. Cada tarjeta empieza por el título y el bloque de texto sigue centrado. Las tarjetas del stack conservan su rótulo de área.
- **Botones de enlace con vida:** se veían sosos. Ahora llevan borde en degradado, filo de luz arriba, halo y un reflejo que los cruza cada 4,5 s con la flecha empujando a la vez. El retraso va por tipo de botón (Demo/Web, Panel demo, Telegram, Código) para que la luz recorra cada fila como una ola. Sigue monocromo, sin acento. Es animación CSS dentro del SVG porque GitHub no admite CSS ni hover en el README; con `prefers-reduced-motion` se quedan quietos.
- **Cambiar un texto:** se edita `scripts/tarjetas.py`, se vuelve a ejecutar y se hace commit de los SVG.
- **Baños Celsius:** quinta tarjeta, la tercera de la lista (entre el agente de citas y el portfolio), con botones Web y Código. Etiquetas WebGL, GSAP, JavaScript y Vite; el icono de WebGL viene de Simple Icons como los demás.
- **Studios BZ:** sexta tarjeta, la tercera de la lista (entre el agente de citas y Baños Celsius), solo con el botón Web porque el código es privado. Etiquetas HTML5, CSS y JavaScript.
