"""Revisa un video renderizado: hoja de contactos y datos tecnicos.

Uso:  python -P revisar.py <video.mp4> <hoja.jpg> [--cada 1.5] [--columnas 4]

Usa el ffmpeg que trae imageio-ffmpeg (no hace falta instalar ffmpeg aparte).
Imprime duracion, pistas y volumen. La hoja de contactos hay que abrirla y mirarla:
ahi se ven textos cortados, elementos encimados, capturas vacias y escenas congeladas.
"""
import argparse
import math
import re
import subprocess

import imageio_ffmpeg

FF = imageio_ffmpeg.get_ffmpeg_exe()


def correr(*args):
    return subprocess.run([FF, "-hide_banner", *args], capture_output=True, text=True, errors="replace").stderr


def main(a):
    datos = correr("-i", a.video, "-af", "volumedetect", "-f", "null", "-")
    dur = re.search(r"Duration: (\d+):(\d+):([\d.]+)", datos)
    if not dur:
        raise SystemExit("no se pudo leer el video:\n" + datos[-1500:])
    h, m, s = dur.groups()
    total = int(h) * 3600 + int(m) * 60 + float(s)
    pistas = [l.strip() for l in datos.splitlines() if re.search(r"Stream #0:\d.*(Video|Audio):", l)]
    volumen = re.findall(r"(mean_volume|max_volume): (-?[\d.]+) dB", datos)
    print(f"duracion: {total:.2f} s")
    for p in pistas[:2]:
        print(p)
    print("volumen:", dict(volumen) or "SIN AUDIO")

    cuadros = max(1, math.ceil((total - a.cada / 2) / a.cada))
    filas = math.ceil(cuadros / a.columnas)
    filtro = f"fps=1/{a.cada},scale=480:-2,tile={a.columnas}x{filas}:padding=6:color=white"
    salida = correr("-y", "-ss", str(a.cada / 2), "-i", a.video, "-vf", filtro, "-frames:v", "1", "-q:v", "3", a.hoja)
    if "Error" in salida:
        print(salida[-800:])
    print(f"hoja de contactos: {a.hoja} ({cuadros} cuadros, uno cada {a.cada} s)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("video")
    ap.add_argument("hoja")
    ap.add_argument("--cada", type=float, default=1.5)
    ap.add_argument("--columnas", type=int, default=4)
    main(ap.parse_args())
