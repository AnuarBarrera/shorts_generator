# Shorts Generator

Herramienta de línea de comandos que toma un video largo en español, encuentra
los fragmentos más prometedores y los recorta como clips cortos para YouTube
Shorts, TikTok o Reels. Cada clip viene con un título, un hook y hashtags
sugeridos.

Todo corre en tu máquina: la transcripción usa
[Whisper](https://github.com/openai/whisper) y los cortes
[FFmpeg](https://ffmpeg.org/). No necesita API keys.

## Cómo funciona

1. **Transcribe** el audio con el modelo `small` de Whisper.
2. **Agrupa** los segmentos en ventanas de hasta 55 segundos.
3. **Puntúa** cada ventana:

   | Criterio | Puntos |
   |---|---|
   | Cada palabra clave distinta ("importante", "truco", "error"…) | +2 |
   | Ritmo mayor a 2.5 palabras por segundo | +3 |
   | Frase gancho en las primeras 10 palabras ("¿cómo", "el problema"…) | +5 |
   | Duración de entre 40 y 55 segundos | +1 |

4. **Elige** hasta 5 clips que no se traslapen, con al menos 5 segundos entre ellos.
5. **Recorta** cada clip y genera su archivo de texto.

La selección se basa en reglas simples, no en un modelo de lenguaje.

## Requisitos

- Python 3.9 o superior
- FFmpeg

## Instalación

```bash
sudo apt install ffmpeg   # Debian/Ubuntu

git clone https://github.com/AnuarBarrera/shorts_generator.git
cd shorts_generator
python3 -m venv venv
venv/bin/pip install -r requirements.txt
```

La primera ejecución descarga el modelo de Whisper.

## Uso

```bash
venv/bin/python shorts_generator.py /ruta/al/video.mp4
```

Los resultados quedan en `clips/`, dentro de la carpeta desde donde lo ejecutes:

- `clip_01_00m15s.mp4`: el clip; el nombre indica su posición y el minuto de inicio
- `clip_01_00m15s.txt`: título, hook y hashtags listos para copiar

### Pasar los clips al celular

Con el celular en la misma red WiFi:

```bash
cd clips
python3 -m http.server 8090
```

Abre `http://<IP-de-tu-computadora>:8090` en el navegador del celular. Cualquiera
en la misma red puede ver esa carpeta mientras el servidor esté activo; ciérralo
con `Ctrl+C` al terminar.

## Personalización

Los ajustes son constantes al inicio de `shorts_generator.py`:

| Constante | Qué controla |
|---|---|
| `KEYWORDS` | Palabras que suman puntos |
| `HOOK_PHRASES` | Frases gancho |
| `MAX_CLIPS` | Máximo de clips por video |
| `TARGET_MIN`, `TARGET_MAX` | Rango de duración ideal, en segundos |
| `MIN_WINDOW` | Duración mínima de una ventana |
| `MIN_GAP` | Separación mínima entre clips |

El modelo y el idioma se cambian en la función `transcribe()`.

## Limitaciones

- **No convierte a formato vertical:** los clips conservan las dimensiones del video original.
- **Los cortes pueden no ser exactos:** se copian los streams sin recodificar, lo que es rápido pero depende de los keyframes del video.
- **Está pensado para español**, tanto la transcripción como las palabras clave.
- **La transcripción en CPU es lenta:** unos 5 a 15 minutos para un video de 30. El aviso `FP16 is not supported on CPU` es normal.
- **Sobrescribe** los clips con el mismo nombre que ya existan en `clips/`.

## Tests

```bash
venv/bin/python -m pytest
```

Los tests simulan Whisper, así que no descargan el modelo.

## Licencia

[Apache License 2.0](LICENSE)
