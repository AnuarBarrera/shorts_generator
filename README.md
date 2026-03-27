# Shorts Generator

Genera clips de YouTube Shorts / TikTok / Reels a partir de un video grabado, usando Whisper (transcripción local) y FFmpeg.

## Requisitos (solo instalar una vez)

```bash
# Instalar ffmpeg
sudo apt install ffmpeg

# Instalar dependencias Python
cd ~/shorts_generator
venv/bin/pip install openai-whisper
```

## Uso

```bash
cd ~/shorts_generator
venv/bin/python shorts_generator.py /ruta/al/video.mp4
```

Los clips quedan en `~/shorts_generator/clips/`:
- `clip_01_00m15s.mp4` — el clip cortado
- `clip_01_00m15s.txt` — título, hook y hashtags listos para copiar

## Pasar los clips al celular

```bash
# 1. Ir a la carpeta de clips
cd ~/shorts_generator/clips

# 2. Levantar servidor HTTP
python3 -m http.server 8090

# 3. Abrir en el celular (misma red WiFi)
http://192.168.0.152:8090

# Si no abre: abrir el puerto en el firewall
sudo ufw allow 8090
```

Descarga los clips desde el navegador del celular y súbelos directo a YouTube Shorts / TikTok.

## Notas

- La transcripción tarda ~5–15 min para un video de 30 min (corre en CPU)
- El warning `FP16 is not supported on CPU` es normal, no afecta el resultado
- Los clips se sobreescriben si corres el script dos veces con el mismo video
