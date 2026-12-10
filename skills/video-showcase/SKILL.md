---
name: video-showcase
description: Crea videos showcase dinámicos (motion graphics en Remotion, 1080p, con texto y música original, sin voz) de una web, app o repositorio, usando capturas reales y los colores y estilo de cada proyecto. Úsala siempre que pidan un video de un proyecto, elevator pitch, demo, tráiler, showcase, reel o video resumen de uno o varios proyectos (por ejemplo, de una hackathon), aunque solo peguen una URL o un enlace de GitHub y digan "ahora quiero un video de este", incluso si primero hay que levantar el proyecto.
---

# Video showcase de proyectos

Convierte una web o un repositorio en un video corto que **muestra el producto en movimiento**. Sirve para presentar proyectos de una hackathon, un portafolio o un producto propio.

## Estilo acordado

Un video con voz y pantallas estáticas con rótulos se siente como una presentación de PowerPoint con sonido. Por eso el estilo es este:

- **Sin voz.** Todo se explica con textos cortos en pantalla.
- **Con sonido:** música original sincronizada con los cortes.
- **Cada interfaz se mueve:** ventanas en 3D, zoom a la función que se explica, cursor que hace clic, texto que se escribe, resultados que aparecen, transiciones en cada corte. Ningún plano queda quieto más de 2 segundos.
- **Identidad propia por proyecto:** colores, tipografía, motivo de fondo, transición y música salen de la web del proyecto. Dos videos no deben verse como la misma plantilla recoloreada.
- **Un solo video final** por pedido, salvo que pidan variantes.
- Formato: 1920x1080, 30 fps, H.264 + AAC. Duración la que pidan; si no dicen, entre 30 y 50 s.
- Si piden acortarlo "sin reducir contenido", se acelera el ritmo y se conservan las escenas.

## Antes de empezar

Aclara solo lo que cambie el resultado y no puedas deducir: qué proyecto y qué duración. Si dicen "los demás", cuenta los que aún no tienen video, y al entregar explica esa interpretación.

Herramientas y versiones: [references/herramientas.md](references/herramientas.md). Si hay skills de Remotion instaladas, carga `remotion-best-practices` antes de escribir el código.

## Flujo de trabajo

Trabaja en la carpeta temporal de la sesión. Solo el resultado va a la carpeta del usuario: `video-<slug>/<slug>-showcase.mp4`.

### 1. Conocer y probar el proyecto

Si hay que levantarlo desde un repositorio, sigue [references/levantar-proyectos.md](references/levantar-proyectos.md).

```powershell
python -P <skill>/scripts/capturar.py <url> <trabajo>/capturas
```

Lee `info.json` (secciones, botones, colores, fuentes, errores) y **mira las imágenes**. Después escribe un script de Playwright propio para recorrer las funciones principales como lo haría una persona (filtros, búsqueda, chat o IA, carrito, juego) y captura cada estado: antes, durante y después.

- Espera la respuesta de verdad (`page.expect_response` o el cambio en el DOM) antes de capturar. Una pausa fija suele capturar el indicador de carga.
- No crees cuentas, no envíes mensajes ni pedidos, no hagas pagos. Si un flujo termina en WhatsApp o correo, captura el enlace generado y detente ahí.
- Usa datos claramente ficticios en los formularios ("Cliente de ejemplo").
- Anota qué funcionó, qué falló y qué no se pudo probar. Lo necesitas para la entrega.

### 2. Guion

Define de 5 a 9 escenas. Estructura que funcionó:

| Escena | Contenido |
|---|---|
| Intro | Nombre y promesa en una frase |
| Portada | La primera pantalla, con la idea del proyecto |
| 2 a 5 funciones | Una por escena, con la interacción animada. La más fuerte (IA, juego, carrito) recibe más tiempo |
| Mosaico | Muro de productos, tarjetas o contenido, para mostrar amplitud |
| Móvil | 2 o 3 teléfonos, solo si se ve bien en móvil |
| Cierre | Nombre, frase y URL |

Referencias de ritmo: título de 3 a 6 palabras, una sola idea por escena, escenas de 2,5 a 5 s. En un resumen de varios proyectos, el mismo tiempo para cada uno, sin sugerir ganador.

**El texto solo afirma lo que se comprobó.** Describe lo que la función hace de verdad: si la "IA" es una búsqueda por palabras clave, escribe "recomienda según las palabras de tu consulta", no "inteligencia artificial". No inventes cifras, valoraciones ni funciones.

### 3. Construir en Remotion

Copia la plantilla e instala. Usa un nombre de carpeta corto (`rm`): en Windows, una ruta larga impide que Remotion abra su navegador de render.

```powershell
Copy-Item -Recurse "<skill>/assets/plantilla-remotion" "<trabajo>/rm"
```

```powershell
npm ci --prefix "<trabajo>/rm"
```

Si ya existe un proyecto Remotion instalado, reutilízalo y agrega otra composición.

1. Copia las capturas a `public/<carpeta>/`.
2. Llena `src/guion.json` (o crea otro y pásalo con `--props=ruta.json`): `marca`, `intro`, `escenas` (`ventana`, `mosaico`, `moviles`) y `cierre`. La duración total sale de la suma de frames. En `moviles` van hasta 3 capturas verticales; en `ventana`, `zoom` y `cursor` usan coordenadas sobre la captura de 1920x1080.
3. La plantilla da un primer corte. **Luego edita `Showcase.tsx`** o crea una composición nueva para lo que la hace propia: motivo de fondo, transición, tipografía de la marca y escenas especiales de sus funciones. Técnicas que funcionaron en los videos anteriores:

- Ventanas de navegador en 3D con zoom hacia la función que se explica.
- Cursor que hace clic, filtros y buscadores animados, texto que se escribe y respuestas que aparecen.
- Muro inclinado de productos o tarjetas para mostrar amplitud.
- Recortes de una captura para enfocar un panel (chat, carrito).
- Teléfonos con capturas móviles.
- Barra de progreso y un bloque con el color de cada proyecto, en los resúmenes de varios.

Reglas de Remotion: anima solo con `useCurrentFrame()`, `interpolate` y `spring`; nada de transiciones o animaciones CSS, porque no se renderizan. Usa `random("semilla")` en vez de `Math.random()`, `<Img>` y `staticFile()`.

Para funciones con movimiento continuo (un juego, una animación), graba muchos cuadros del elemento y reprodúcelos en secuencia.

### 4. Música

```powershell
python -P <skill>/scripts/musica.py <guion.json> <trabajo>/rm/public/<carpeta>/musica.wav --estilo energetico
```

Estilos: `energetico`, `chiptune`, `suave`. Cambia `--semilla` para variar los ruidos. Para un carácter muy propio, adapta las notas y el ritmo de `scripts/musica.py`. No uses canciones comerciales.

### 5. Revisar antes de entregar

Ejecuta desde la carpeta `rm`. Primero cuadros sueltos, que son rápidos (mitad y final de cada escena, y algún corte):

```powershell
npx remotion still Showcase out/f.jpg --frame=120 --scale=0.5
```

Mira cada imagen y corrige: texto cortado o encimado, zoom que corta diálogos, tarjetas recortadas, botones flotantes que tapan contenido, capturas en estado de carga, tildes mal dibujadas en fuentes decorativas. Luego renderiza y revisa el archivo final:

```powershell
npx remotion render Showcase "<salida>.mp4" --crf=19
```

```powershell
python -P <skill>/scripts/revisar.py "<salida>.mp4" <trabajo>/hoja.jpg
```

Comprueba duración exacta, pista de audio, volumen (en los videos entregados: media cercana a -19 dB y máximo bajo 0 dB) y abre la hoja de contactos.

Problemas ya resueltos: [references/problemas-resueltos.md](references/problemas-resueltos.md).

### 6. Entregar

Envía el `.mp4` y resume en pocas líneas:

- Duración, formato y qué muestra.
- **Qué se probó y qué no.** Si solo cargaste y capturaste, dilo. Ver los cuadros y medir el volumen no es lo mismo que ver el video en reproducción o escuchar el audio.
- **Todo lo que alteraste para capturar:** elementos ocultos, solicitudes bloqueadas o redirigidas, datos de prueba, respaldo de la web usado porque una API falló.
- Fallos del proyecto que aparecieron en las pruebas. Si el video es para un jurado o un cliente, esto importa tanto como el video.
- Servidores que quedaron encendidos y cómo apagarlos.

Guarda la fuente editable si la piden: copia el proyecto sin `node_modules` ni `out` a `video-<slug>/fuente/`.
