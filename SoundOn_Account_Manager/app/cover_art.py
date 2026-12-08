"""Cover art otomatis (tanpa fitur premium SoundOn, tanpa pustaka tambahan).

Menggambar sampul abstrak 3000x3000 PNG (gradien, cahaya, gelombang) dari judul + artis.
Judul yang sama selalu menghasilkan gambar yang sama, judul berbeda -> gambar berbeda.
Tanpa teks di gambar: toko musik menolak sampul yang teksnya tidak sama dengan metadata.
Digambar 1000x1000 lalu diperbesar 3x (gambar halus, jadi tidak terlihat kotak-kotak).
"""
import hashlib
import math
import os
import random
import re
import struct
import zlib
from pathlib import Path

SIZE = 3000
LOW = 1000
SCALE = SIZE // LOW
COVER_DIR = Path(os.path.expanduser('~')) / 'SoundOnAccounts' / 'covers'

# Palet (latar gelap, warna 1, warna 2, warna 3)
PALETTES = [
    ((12, 10, 30), (255, 94, 58), (255, 200, 87), (120, 60, 220)),     # senja
    ((6, 18, 34), (0, 200, 200), (60, 120, 255), (255, 80, 160)),      # neon laut
    ((20, 8, 24), (255, 60, 120), (255, 170, 60), (90, 40, 200)),      # merah muda
    ((4, 24, 20), (40, 220, 140), (240, 230, 90), (20, 120, 200)),     # hutan
    ((16, 16, 20), (240, 240, 245), (255, 90, 31), (90, 90, 110)),     # monokrom oranye
    ((26, 12, 6), (255, 140, 40), (255, 220, 160), (200, 50, 40)),     # api
    ((8, 10, 40), (150, 110, 255), (90, 220, 255), (255, 120, 210)),   # ungu langit
    ((30, 24, 20), (230, 190, 140), (160, 110, 80), (250, 240, 220)),  # pastel hangat
    ((2, 12, 26), (255, 214, 0), (0, 170, 255), (255, 255, 255)),      # biru kuning
    ((22, 6, 30), (190, 40, 255), (255, 60, 90), (40, 20, 120)),       # malam
]
STYLES = ('aurora', 'matahari', 'gelombang', 'orbit')


def _rng(text):
    return random.Random(int(hashlib.sha256(text.encode('utf-8')).hexdigest()[:16], 16))


def _mix(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t)


def _smooth(e0, e1, x):
    t = min(1.0, max(0.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)


def _render(seed_text, style=None):
    """Kembalikan baris piksel resolusi rendah: list of bytes (LOW x LOW, RGB)."""
    r = _rng(seed_text)
    bg, c1, c2, c3 = r.choice(PALETTES)
    style = style if style in STYLES else r.choice(STYLES)
    n = LOW
    # Gumpalan cahaya (gaussian, terpisah per sumbu agar cepat).
    blobs = []
    for col in (c1, c2, c3, c1 if r.random() < .5 else c2):
        cx, cy = r.uniform(.1, .9) * n, r.uniform(.1, .9) * n
        rad = r.uniform(.18, .42) * n
        k = 1.0 / (rad * rad)
        blobs.append((col, [math.exp(-((x - cx) ** 2) * k) for x in range(n)],
                      [math.exp(-((y - cy) ** 2) * k) for y in range(n)], r.uniform(.6, 1.0)))
    sun = (r.uniform(.3, .7) * n, r.uniform(.3, .6) * n, r.uniform(.16, .26) * n)
    freq = r.uniform(18, 34)
    phase = r.uniform(0, 6.28)
    ocx, ocy = r.uniform(.35, .65) * n, r.uniform(.35, .65) * n
    rows = []
    half = n / 2
    for y in range(n):
        line = bytearray(n * 3)
        dy = (y - half) / half
        for x in range(n):
            cr, cg, cb = bg
            for col, gx, gy, s in blobs:
                w = gx[x] * gy[y] * s
                cr += (col[0] - cr) * w; cg += (col[1] - cg) * w; cb += (col[2] - cb) * w
            if style == 'matahari':
                d = math.hypot(x - sun[0], y - sun[1])
                t = 1 - _smooth(sun[2] - 1.5, sun[2] + 1.5, d)
                if t:
                    sc = _mix(c2, c1, min(1.0, max(0.0, (y - (sun[1] - sun[2])) / (2 * sun[2]))))
                    # garis horizontal pada bagian bawah matahari
                    if y > sun[1] and math.sin(y * 0.35) > 0.55 - (y - sun[1]) / sun[2] * 0.6:
                        t *= 0.15
                    cr += (sc[0] - cr) * t; cg += (sc[1] - cg) * t; cb += (sc[2] - cb) * t
            elif style == 'gelombang':
                v = math.sin(x / n * 6.28 * 2 + phase + math.sin(y / n * 9 + phase) * 1.6) * 0.5 + 0.5
                band = _smooth(.82, .9, v) * 0.35
                cr += (c3[0] - cr) * band; cg += (c3[1] - cg) * band; cb += (c3[2] - cb) * band
            elif style == 'orbit':
                d = math.hypot(x - ocx, y - ocy) / n
                v = math.sin(d * freq * 6.28 + phase) * 0.5 + 0.5
                ring = _smooth(.9, .97, v) * 0.5 * (1 - min(1.0, d * 1.6))
                cr += (255 - cr) * ring; cg += (255 - cg) * ring; cb += (255 - cb) * ring
            # vinyet halus
            dx = (x - half) / half
            vig = 1 - 0.35 * min(1.0, (dx * dx + dy * dy) * 0.5)
            i = x * 3
            line[i] = int(min(255, max(0, cr * vig)))
            line[i + 1] = int(min(255, max(0, cg * vig)))
            line[i + 2] = int(min(255, max(0, cb * vig)))
        rows.append(bytes(line))
    return rows


def _png(rows_low, path):
    def chunk(kind, data):
        return struct.pack('>I', len(data)) + kind + data + struct.pack('>I', zlib.crc32(kind + data) & 0xffffffff)
    comp = zlib.compressobj(6)
    out = []
    for row in rows_low:
        big = b''.join(row[i:i + 3] * SCALE for i in range(0, len(row), 3))
        out.append(comp.compress((b'\x00' + big) * SCALE))
    out.append(comp.flush())
    data = (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', SIZE, SIZE, 8, 2, 0, 0, 0))
            + chunk(b'IDAT', b''.join(out)) + chunk(b'IEND', b''))
    tmp = str(path) + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(data)
    os.replace(tmp, path)


def cover_path(job):
    safe = re.sub(r'[^A-Za-z0-9]+', '_', '%s_%s' % (job.get('artist', ''), job.get('title', ''))).strip('_')[:60] or 'cover'
    tag = hashlib.sha256(seed_of(job).encode('utf-8')).hexdigest()[:8]
    return COVER_DIR / ('%s_%s.png' % (safe, tag))


def seed_of(job):
    return '%s|%s|%s' % (job.get('title', '').strip().casefold(), job.get('artist', '').strip().casefold(),
                         job.get('cover_seed', ''))


def ensure(job):
    """Buat (bila belum ada) cover untuk lagu ini; kembalikan path file PNG."""
    path = cover_path(job)
    if not path.is_file():
        COVER_DIR.mkdir(parents=True, exist_ok=True)
        _png(_render(seed_of(job), job.get('cover_art_style')), path)
    return str(path)


if __name__ == '__main__':
    import sys
    import time
    t = time.time()
    job = {'title': sys.argv[1] if len(sys.argv) > 1 else 'Contoh', 'artist': sys.argv[2] if len(sys.argv) > 2 else 'Artis'}
    print(ensure(job), round(time.time() - t, 1), 's')
