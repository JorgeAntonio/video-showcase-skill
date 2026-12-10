"""Musica original sintetizada con numpy, sincronizada con los cortes del guion.

Uso:  python -P musica.py <guion.json> <salida.wav> [--estilo energetico|chiptune|suave] [--semilla N]

No usa canciones ni muestras de terceros, asi que el video se puede publicar sin
problemas de derechos. Cada corte entre escenas lleva un barrido y el cierre un acorde.
"""
import argparse
import json
import wave

import numpy as np

SR = 44100
ESTILOS = {
    # bpm, forma de onda, volumen de bombo, palmas, hi-hat
    "energetico": dict(bpm=118, onda="pluck", bombo=0.60, palmas=0.18, hat=0.11),
    "chiptune": dict(bpm=120, onda="cuadrada", bombo=0.48, palmas=0.15, hat=0.06),
    "suave": dict(bpm=92, onda="pluck", bombo=0.28, palmas=0.0, hat=0.05),
}
# La menor - Fa - Do - Sol: (nota del bajo, notas del acorde) en MIDI
ACORDES = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [60, 64, 67, 72]), (43, [59, 62, 67, 71])]
ARPEGIO = [(0, 3), (0.75, 2), (1.5, 3), (2, 1), (2.5, 2), (3.25, 0)]


def componer(guion, estilo, semilla):
    e = ESTILOS[estilo]
    fps = guion.get("fps", 30)
    duraciones = [guion["intro"]["duracion"]] + [s["duracion"] for s in guion["escenas"]] + [guion["cierre"]["duracion"]]
    total = sum(duraciones) / fps
    cortes = [float(c) for c in np.cumsum(duraciones)[:-1] / fps]
    beat = 60 / e["bpm"]
    compas = beat * 4
    n = int(SR * total)
    mezcla = np.zeros((n, 2))
    rng = np.random.default_rng(semilla)

    def t(d):
        return np.arange(int(SR * d)) / SR

    def hz(m):
        return 440 * 2 ** ((m - 69) / 12)

    def poner(t0, sig, g=1.0, pan=0.0):
        i = int(max(t0, 0) * SR)
        if i >= n:
            return
        s = sig[: n - i] * g
        mezcla[i : i + len(s), 0] += s * np.sqrt((1 - pan) / 2)
        mezcla[i : i + len(s), 1] += s * np.sqrt((1 + pan) / 2)

    def nota(m, d=0.35, caida=12.0):
        x, f = t(d), hz(m)
        if e["onda"] == "cuadrada":
            s = np.where((x * f) % 1 < 0.25, 0.55, -0.55) * np.exp(-caida * 0.3 * x)
        else:
            s = (np.sin(2 * np.pi * f * x) + 0.4 * np.sin(4 * np.pi * f * x) * np.exp(-8 * x)
                 + 0.2 * np.sin(6 * np.pi * f * x) * np.exp(-15 * x)) * np.exp(-caida * x)
        return s * np.minimum(1, x / 0.004) * np.minimum(1, (d - x) / 0.02)

    x = t(0.3)
    bombo = np.sin(2 * np.pi * (50 * x + (110 / 32) * (1 - np.exp(-32 * x)))) * np.exp(-12 * x)
    x = t(0.05)
    hat = np.diff(rng.standard_normal(len(x)), prepend=0) * np.exp(-80 * x)
    x = t(0.2)
    palma = np.diff(rng.standard_normal(len(x)), prepend=0) * np.exp(-22 * x)

    # el ritmo entra despues de la intro y se retira en el cierre
    entra, sale = cortes[0], cortes[-1]
    for b in range(int(np.ceil(total / compas))):
        bajo, notas = ACORDES[b % 4]
        t0 = b * compas
        x = t(compas)
        env = np.minimum(1, x / 0.08) * np.minimum(1, (compas - x) / 0.08)
        for j, m in enumerate(notas[:3]):
            poner(t0, np.sin(2 * np.pi * hz(m) * x) * env, 0.04, (j - 1) * 0.5)
        if t0 < sale:
            for paso, idx in ARPEGIO:
                poner(t0 + paso * beat, nota(notas[idx] + 12), 0.14, 0.1)
                poner(t0 + (paso + 0.375) * beat, nota(notas[idx] + 12, 0.2, 18), 0.04, -0.6)
        for k in range(8):
            tk = t0 + k * beat / 2
            if not (entra - 0.01 <= tk < sale):
                continue
            x = t(beat / 2)
            f = hz(bajo - 12 + (12 if k % 2 else 0))
            poner(tk, (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x)) * np.exp(-7 * x) * np.minimum(1, x / 0.005), 0.23)
            if k % 2 == 0:
                poner(tk, bombo, e["bombo"])
                if k % 4 == 2:
                    poner(tk, palma, e["palmas"])
            else:
                poner(tk, hat, e["hat"], 0.35)

    for c in cortes:
        x = t(0.34)
        ruido = np.convolve(rng.standard_normal(len(x)), np.ones(7) / 7, "same")
        poner(c - 0.24, ruido * np.sin(np.pi * x / 0.34) ** 3, 0.34)

    poner(sale, bombo, 0.7)
    for j, m in enumerate([69, 72, 76, 81, 84]):
        poner(sale + j * 0.06, nota(m, 1.7, 2.6), 0.16, (j - 2) / 4)

    fi, fo = int(SR * 0.08), int(SR * 0.6)
    mezcla[:fi] *= np.linspace(0, 1, fi)[:, None]
    mezcla[-fo:] *= np.linspace(1, 0, fo)[:, None]
    mezcla = np.tanh(mezcla * 1.15)
    mezcla *= 0.82 / np.abs(mezcla).max()
    return mezcla, total


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("guion")
    ap.add_argument("salida")
    ap.add_argument("--estilo", choices=ESTILOS, default="energetico")
    ap.add_argument("--semilla", type=int, default=7)
    a = ap.parse_args()
    with open(a.guion, encoding="utf-8") as fh:
        mezcla, total = componer(json.load(fh), a.estilo, a.semilla)
    with wave.open(a.salida, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes((mezcla * 32767).astype(np.int16).tobytes())
    print(f"ok: {a.salida} ({total:.2f} s, estilo {a.estilo})")
