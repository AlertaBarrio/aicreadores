"""Coloca una tarjeta (PNG con transparencia) sobre la pantalla de una toma de video.

Uso: python3 tarjeta.py entrada.mp4 salida.mp4 tarjeta.png X Y ANCHO SEGUNDO

La tarjeta aparece en SEGUNDO con un fundido corto. La cámara de la toma
debe estar fija: el cuadro justo antes de SEGUNDO sirve de referencia de la
pantalla limpia,
y donde algo pasa por delante (un brazo, una mano) la tarjeta se oculta, así
lo que está frente a la pantalla queda por delante del mensaje.
"""
import subprocess
import sys

import cv2
import numpy as np


def main():
    src, dst, card_path = sys.argv[1:4]
    x, y, w = (int(v) for v in sys.argv[4:7])
    t0 = float(sys.argv[7])

    cap = cv2.VideoCapture(src)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
    vw = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    vh = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))

    card = cv2.imread(card_path, cv2.IMREAD_UNCHANGED)
    h = round(card.shape[0] * w / card.shape[1])
    card = cv2.resize(card, (w, h), interpolation=cv2.INTER_AREA)
    x = max(0, min(x, vw - w))
    y = max(0, min(y, vh - h))
    rgb = card[:, :, :3].astype(np.float32)
    alpha = card[:, :, 3].astype(np.float32) / 255.0

    enc = subprocess.Popen(
        ["ffmpeg", "-nostdin", "-y", "-loglevel", "error",
         "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{vw}x{vh}", "-r", str(fps),
         "-i", "-", "-c:v", "libx264", "-preset", "fast", "-crf", "12",
         "-pix_fmt", "yuv420p", dst],
        stdin=subprocess.PIPE)

    ref = None
    k_open = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (11, 11))
    k_fill = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (31, 31))
    i = 0
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        roi = frame[y:y + h, x:x + w]
        t = i / fps
        if ref is None or t < t0:
            ref_raw = roi.astype(np.float32)
            ref = cv2.GaussianBlur(roi, (5, 5), 0)
        f = min(1.0, max(0.0, (t - t0) / 0.35))
        if f > 0:
            diff = cv2.absdiff(cv2.GaussianBlur(roi, (5, 5), 0), ref).max(axis=2)
            occ = (diff > 30).astype(np.uint8) * 255
            occ = cv2.morphologyEx(occ, cv2.MORPH_OPEN, k_open)
            occ = cv2.morphologyEx(occ, cv2.MORPH_CLOSE, k_fill)
            # Rellena los huecos dentro de la silueta (manga de color parecido a la pantalla).
            cnts, _ = cv2.findContours(occ, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            occ = np.zeros_like(occ)
            cv2.drawContours(occ, [c for c in cnts if cv2.contourArea(c) > 400], -1, 255, cv2.FILLED)
            occ = cv2.GaussianBlur(occ, (5, 5), 0).astype(np.float32) / 255.0
            a = (alpha * f * (1.0 - occ))[:, :, None]
            # Cambia solo la parte de pantalla: en los bordes del brazo o la mano,
            # donde el cuadro mezcla piel y pantalla, la pantalla se reemplaza por
            # la tarjeta sin dejar un halo del color de fondo.
            cur = roi.astype(np.float32)
            solid = rgb * a + cur * (1.0 - a)
            edge = cur + a * (rgb - ref_raw)
            # Tarjeta sólida donde la pantalla está libre; mezcla fina solo junto
            # a lo que pasa por delante.
            wt = np.clip(cv2.GaussianBlur(occ, (21, 21), 0) * 4.0, 0.0, 1.0)[:, :, None]
            roi[:] = np.clip(solid * (1.0 - wt) + edge * wt, 0, 255).astype(np.uint8)
        enc.stdin.write(frame.tobytes())
        i += 1

    enc.stdin.close()
    if enc.wait() != 0 or i == 0:
        sys.exit("No se pudo armar la toma con la tarjeta")


if __name__ == "__main__":
    main()
