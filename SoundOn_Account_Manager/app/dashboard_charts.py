"""Komponen grafik Dashboard (Tkinter Canvas murni, tanpa library tambahan).

StatCard   kartu angka (ikon, nilai besar, chip persen, grafik kecil)
AddCard    kartu bergaris putus untuk aksi "Tambah akun"
LineChart  grafik garis beberapa seri per bulan, keterangan saat disorot
BarChart   grafik batang (akun teratas), batang tertinggi disorot warna aksen
BarList    daftar nilai dengan batang horizontal (saldo per akun)
Activity   daftar aktivitas sinkron terakhir
StatusGrid kotak status sinkron per akun
DailyChart batang bertumpuk Streams per hari per akun + garis total
Semua komponen menggambar ulang sendiri saat ukurannya berubah.
"""
import math
import tkinter as tk

from ui_theme import (BG, PANEL, CARD, CARD_HI, HOVER, LINE, LINE_SOFT, WHITE, DIM, MUTED, PURPLE, GREEN, RED,
                      AMBER, BLUE, ACCENT_HI, ACCENT_DIM, ON_ACCENT, INK, THEME, FONT, SHADOW, SERIF, mix, rounded_rect,
                      draw_icon, text_width, caps)

ACCENT = PURPLE                     # aksen utama (hijau pada mode gelap)
GLOW = 0.05 if THEME == 'dark' else 0    # kilau atas panel dibuat tipis (4.31.0) — kedalaman dari tangga elevasi, bukan gradien
# Batas peringatan Asal Streams per artis (persen, "lebih dari").
WARN_US = 80
WARN_ID = 30


def region_warnings(id_pct, us_pct):
    """Daftar peringatan untuk satu artis, mis. ['AS > 80%']."""
    out = []
    if us_pct is not None and us_pct > WARN_US:
        out.append('AS > %d%%' % WARN_US)
    if id_pct is not None and id_pct > WARN_ID:
        out.append('ID > %d%%' % WARN_ID)
    return out
SECOND = WHITE if THEME == 'dark' else '#3f3f46'


def _font(size, bold=False):
    return (FONT, size, 'bold' if bold else 'normal')


def chip(canvas, x, y, text, color, bg, anchor='w', size=8):
    """Kapsul kecil berwarna (mis. "+12%"). Mengembalikan lebar."""
    f = _font(size, True)
    w = text_width(f, text) + 14
    h = size * 2 + 6
    x0 = x if anchor == 'w' else x - w
    rounded_rect(canvas, x0, y - h / 2, x0 + w, y + h / 2, h / 2, mix(bg, color, 0.18))
    canvas.create_text(x0 + w / 2, y, text=text, fill=color, font=f)
    return w


def tooltip(canvas, x, y, lines, bg=None):
    """Kotak keterangan kecil di dekat (x, y). lines = [(teks, warna, tebal)]."""
    canvas.delete('tip')
    bg = bg or mix(PANEL, INK, 0.1)
    f = [_font(9, b) for _, _, b in lines]
    w = max(text_width(fo, t) for (t, _, _), fo in zip(lines, f)) + 20
    h = 10 + 17 * len(lines)
    cw, ch = canvas.winfo_width(), canvas.winfo_height()
    x0 = min(max(4, x + 12), cw - w - 4)
    y0 = min(max(4, y - h - 10), ch - h - 4)
    items = [rounded_rect(canvas, x0, y0, x0 + w, y0 + h, 8, bg, mix(bg, INK, 0.12))]
    for i, ((t, col, _), fo) in enumerate(zip(lines, f)):
        items.append(canvas.create_text(x0 + 10, y0 + 13 + 17 * i, text=t, fill=col, font=fo, anchor='w'))
    for it in items:
        canvas.addtag_withtag('tip', it)


class _Surface(tk.Canvas):
    """Kanvas dengan panel bulat sebagai latar; subkelas menggambar di _paint(w, h)."""

    def __init__(self, parent, height, color=PANEL, radius=16, width=160, transparent=False):
        outer = parent.cget('bg')
        if THEME == 'light' and not transparent:
            # Mode terang (gaya contoh): kartu di atas latar halaman = putih berbayang;
            # kartu di dalam panel putih = tint lavender tipis.
            color = PANEL if outer == BG else (CARD if color in (outer, PANEL) else color)
        elif color == outer and not transparent:
            color = CARD                      # di atas panel: pakai warna kartu agar terlihat (dan bergradien)
        # Lebar awal kecil: grid/pack yang menentukan lebar sebenarnya.
        super().__init__(parent, height=height, width=width, bg=outer, highlightthickness=0, bd=0)
        self._color, self._radius = color, max(radius, 18) if THEME == 'light' else radius
        self._base = color
        self._shadow = THEME == 'light' and outer == BG and not transparent
        self.bind('<Configure>', lambda e: self.redraw())

    def hover_color(self, on):
        """Warna kartu saat disorot (dipakai subkelas)."""
        return mix(self._base, PURPLE if THEME == 'light' else INK, 0.05) if on else self._base

    def redraw(self):
        self.delete('all')
        w, h = self.winfo_width(), self.winfo_height()
        if w < 20 or h < 20:
            return
        if self._shadow:
            # Bayangan lembut di bawah kartu (Tk tak punya blur: beberapa lapis tipis).
            outer = self.cget('bg')
            for s, dy, a in ((2.0, 3.5, 0.35), (1.0, 2.2, 0.6), (0.0, 1.2, 0.95)):
                rounded_rect(self, 2 - s, 1 + dy - s * 0.5, w - 2 + s, h - 5 + dy + s * 0.5,
                             self._radius + s, mix(outer, SHADOW, a))
            rounded_rect(self, 2, 1, w - 2, h - 5, self._radius, self._color)
        else:
            rounded_rect(self, 0.5, 0.5, w - 0.5, h - 0.5, self._radius, self._color)
        if GLOW and not getattr(self, '_transparent', False):
            self._glow(w, h)
        self._paint(w, h)

    def _glow(self, w, h):
        """Gradien putih lembut dari atas (memudar ke bawah) + tepi atas yang berkilau."""
        c, r = self._color, self._radius
        stop = max(40.0, h * 0.8)
        for y in range(1, int(stop), 2):
            t = 1 - y / stop
            inset = 0.0
            if y < r:                              # ikuti lengkung sudut atas
                dy = r - y
                inset = r - math.sqrt(max(0.0, r * r - dy * dy))
            self.create_line(inset + 1, y, w - inset - 1, y, fill=mix(c, '#ffffff', GLOW * t * t), width=2)
        rounded_rect(self, 0.5, 0.5, w - 0.5, h - 0.5, r, '', mix(c, '#ffffff', 0.10))

    def _paint(self, w, h):
        pass

    def _title(self, title, value=None, x=20, y=22, sub=None):
        self.create_text(x, y, text=caps(title), fill=DIM, font=_font(9, True), anchor='w')
        if value is not None:
            self.create_text(x, y + 30, text=value, fill=WHITE, font=_font(20, True), anchor='w')
        if sub:
            self.create_text(x, y + 56, text=sub, fill=MUTED, font=_font(9), anchor='w')


# ---------------------------------------------------------------- kartu angka
class StatCard(_Surface):
    def __init__(self, parent, title, icon, accent=ACCENT, height=136):
        super().__init__(parent, height, CARD, 16)
        self.title, self.icon, self.accent = title, icon, accent
        self.value, self.sub, self.chip, self.chip_color, self.series = '—', '', '', GREEN, []
        self.bind('<Enter>', lambda e: self._hover(True))
        self.bind('<Leave>', lambda e: self._hover(False))

    def _hover(self, on):
        self._color = self.hover_color(on)
        self.redraw()

    def set(self, value, sub='', chip_text='', chip_color=GREEN, series=None):
        self.value, self.sub, self.chip, self.chip_color = value, sub, chip_text, chip_color
        self.series = list(series or [])
        self.redraw()

    def _paint(self, w, h):
        c = self._color
        # Kilau lembut di kanan atas (pengganti tekstur pada contoh).
        for i in range(10):
            t = 0.012 * (10 - i)
            r = 40 + i * 9
            self.create_oval(w - 30 - r, -30 - r, w - 30 + r, -30 + r, fill=mix(c, INK, t), outline='')
        if not GLOW:
            rounded_rect(self, 0.5, 0.5, w - 0.5, h - 0.5, 16, '', mix(c, INK, 0.07))
        # ikon dalam lingkaran bergaris + judul
        rounded_rect(self, 16, 14, 44, 42, 8, mix(c, self.accent, 0.20))
        draw_icon(self, self.icon, 22, 20, 16, mix(self.accent, INK, 0.1))
        self.create_text(54, 28, text=caps(self.title), fill=DIM, font=_font(9, True), anchor='w')
        size = 18                         # kecilkan huruf bila angka panjang (mis. saldo Rupiah)
        while size > 11 and text_width(_font(size, True), self.value) > w - 36:
            size -= 1
        self.create_text(18, h - 52, text=self.value, fill=WHITE, font=_font(size, True), anchor='w')
        x = 18
        if self.chip:
            x += chip(self, 18, h - 22, self.chip, self.chip_color, c) + 8
        if self.sub:
            self.create_text(x, h - 22, text=self.sub, fill=MUTED, font=_font(8), anchor='w')
        pts = [(i, v) for i, v in enumerate(self.series) if v is not None]
        if len(pts) >= 2:
            sw, sh = min(110, w * 0.42), 26        # di kanan, di antara judul dan angka
            x0, y0 = w - sw - 16, 50
            lo, hi = min(v for _, v in pts), max(v for _, v in pts)
            span = (hi - lo) or 1
            last = max(len(self.series) - 1, 1)
            xy = [(x0 + sw * i / last, y0 + sh - sh * (v - lo) / span) for i, v in pts]
            col = self.chip_color if self.chip else self.accent
            self.create_line(*[q for p in xy for q in p], fill=col, width=2, smooth=True, capstyle='round')
            ex, ey = xy[-1]
            self.create_oval(ex - 3, ey - 3, ex + 3, ey + 3, fill=col, outline=c)


class MetricTile(_Surface):
    """Kartu metrik ringkas untuk dashboard baru: lencana ikon, label, nilai besar,
    chip delta, dan grafik mini. Mendukung status 'belum tersedia' yang rapi."""

    def __init__(self, parent, title, icon, accent=ACCENT, height=98):
        super().__init__(parent, height, CARD, 16, width=150)
        self.title, self.icon, self.accent = title, icon, accent
        self.value, self.sub, self.delta, self.delta_color = '—', '', '', GREEN
        self.series, self.available = [], True
        self.hint = 'belum tersedia'
        self.bind('<Enter>', lambda e: self._hover(True))
        self.bind('<Leave>', lambda e: self._hover(False))

    def _hover(self, on):
        self._color = self.hover_color(on)
        self.redraw()

    def set(self, value, sub='', delta='', delta_color=None, series=None, available=True):
        self.value, self.sub, self.delta = value, sub, delta
        self.delta_color = delta_color or GREEN
        self.series = list(series or [])
        self.available = available
        self.redraw()

    def set_unavailable(self, hint='belum tersedia'):
        self.available = False
        self.hint = hint
        self.redraw()

    def _paint(self, w, h):
        # Gaya kartu KPI contoh: ikon dalam lingkaran lembut + label, angka besar,
        # baris perubahan (panah berwarna + keterangan abu), grafik kecil berarea di kanan.
        c = self._color
        hb = h - 5 if self._shadow else h            # tepi bawah kartu (di atas bayangan)
        acc = self.accent if self.available else mix(c, INK, 0.3)
        self.create_oval(18, 16, 48, 46, fill=mix(c, acc, 0.14 if self.available else 0.08), outline='')
        draw_icon(self, self.icon, 25, 23, 16, acc)
        self.create_text(58, 31, text=self.title, fill=DIM if self.available else MUTED,
                         font=_font(10), anchor='w')
        if not self.available:
            self.create_text(20, hb - 42, text='—', fill=mix(WHITE, c, 0.5), font=_font(20, True), anchor='w')
            self.create_text(20, hb - 17, text=self.hint, fill=MUTED, font=_font(8), anchor='w')
            return
        pts = [(i, v) for i, v in enumerate(self.series) if v is not None]
        spark = len(pts) >= 2
        size = 26
        room = w - 40 - (min(110, w * 0.38) if spark else 0)
        while size > 13 and text_width(_font(size, True), self.value) > room:
            size -= 1
        self.create_text(20, hb - 44, text=self.value, fill=WHITE, font=_font(size, True), anchor='w')
        x = 20
        if self.delta:
            up = not self.delta.strip().startswith('-')
            t = ('↗ ' if up else '↘ ') + self.delta.lstrip('+')
            self.create_text(x, hb - 17, text=t, fill=self.delta_color, font=_font(9, True), anchor='w')
            x += text_width(_font(9, True), t) + 8
        if self.sub:
            self.create_text(x, hb - 17, text=self.sub, fill=MUTED, font=_font(8), anchor='w', width=w - x - 12)
        if spark:
            sw, sh = min(110, w * 0.38), 30
            x0, y0 = w - sw - 18, hb - 44 - sh / 2 - 2
            lo, hi = min(v for _, v in pts), max(v for _, v in pts)
            span = (hi - lo) or 1
            last = max(len(self.series) - 1, 1)
            xy = [(x0 + sw * i / last, y0 + sh - sh * (v - lo) / span) for i, v in pts]
            col = self.accent
            area = [xy[0][0], y0 + sh + 4] + [q for p in xy for q in p] + [xy[-1][0], y0 + sh + 4]
            self.create_polygon(area, fill=mix(c, col, 0.12), outline='', smooth=True)
            self.create_line(*[q for p in xy for q in p], fill=col, width=2, smooth=True, capstyle='round')


class InfoPanel(_Surface):
    """Panel 'belum tersedia' yang rapi untuk kelompok metrik yang menunggu data sinkron."""

    def __init__(self, parent, title, icon, lines=None, height=150, accent=ACCENT):
        super().__init__(parent, height, PANEL, 18)
        self.title, self.icon, self.accent = title, icon, accent
        self.lines = lines or ['Belum tersedia.']

    def set_lines(self, lines):
        self.lines = list(lines); self.redraw()

    def _paint(self, w, h):
        c = self._color
        rounded_rect(self, 20, 20, 48, 48, 9, mix(c, self.accent, 0.16))
        draw_icon(self, self.icon, 26, 26, 16, mix(self.accent, INK, 0.1))
        self.create_text(58, 34, text=self.title, fill=WHITE, font=_font(11, True), anchor='w')
        y = 70
        for ln in self.lines:
            self.create_text(22, y, text=ln, fill=MUTED, font=_font(9), anchor='w', width=w - 44)
            y += 20


class AddCard(_Surface):
    def __init__(self, parent, text, command, height=136):
        self._transparent = True
        super().__init__(parent, height, parent.cget('bg'), 16, width=150, transparent=True)
        self.text, self.command = text, command
        self.configure(cursor='hand2')
        self.bind('<ButtonRelease-1>', lambda e: command())
        self._on = False
        self.bind('<Enter>', lambda e: self._set(True))
        self.bind('<Leave>', lambda e: self._set(False))

    def _set(self, on):
        self._on = on
        self.redraw()

    def _paint(self, w, h):
        col = mix(self._color, INK, 0.35 if self._on else 0.2)
        self.create_rectangle(1, 1, w - 1, h - 1, outline=col, dash=(6, 5), width=1.2)
        self.create_oval(18, 16, 46, 44, outline=col, width=1.2)
        self.create_text(32, 30, text='+', fill=DIM, font=_font(14))
        self.create_text(18, h - 34, text=self.text, fill=DIM, font=_font(9), anchor='w', width=w - 36)


# ---------------------------------------------------------------- grafik garis
class LineChart(_Surface):
    def __init__(self, parent, title, height=280):
        super().__init__(parent, height, PANEL, 18)
        self.title, self.value, self.labels, self.series = title, '', [], []
        self.empty = 'Belum cukup data untuk grafik\nPerlu minimal 2 bulan data tersinkron'
        self.bind('<Motion>', self._motion)
        self.bind('<Leave>', lambda e: self.delete('tip') or self.delete('cursor'))
        self._pts = []

    def set(self, value, labels, series, empty=None):
        """series = [(nama, warna, [nilai/None per label])]."""
        self.value, self.labels, self.series = value, list(labels), list(series)
        if empty is not None:
            self.empty = empty
        self.redraw()

    def _area(self, w, h):
        return 24, 96, w - 24, h - 44

    def _empty_state(self, w, h, lines):
        """Keadaan kosong yang rapi: lingkaran ikon + pesan di tengah (tanpa grid/label
        bulan yang membuat kartu tampak rusak-kosong)."""
        cx, cy = w / 2, (h + 72) / 2
        r = 22
        self.create_oval(cx - r, cy - r - 16, cx + r, cy + r - 16, fill=mix(PANEL, INK, 0.06), outline='')
        draw_icon(self, 'chart', cx - 11, cy - 27, 22, mix(MUTED, WHITE, 0.15))
        yy = cy + 18
        for i, ln in enumerate(lines):
            self.create_text(cx, yy, text=ln, fill=(DIM if i == 0 else MUTED), font=_font(9 if i == 0 else 8))
            yy += 17

    def _paint(self, w, h):
        self._title(self.title, self.value)
        vals = [v for _, _, s in self.series for v in s if v is not None]
        if len(vals) < 2:
            # Kosong / hanya satu titik: tampilkan keadaan kosong yang rapi.
            self._pts = []
            self._empty_state(w, h, str(self.empty).split('\n'))
            return
        # keterangan seri (kanan atas) — berhenti sebelum menimpa judul di kiri.
        x = w - 20
        min_x = 24 + text_width(_font(10), str(self.title or '')) + 24
        for name, col, _ in reversed(self.series):
            tw = text_width(_font(9), name)
            if x - tw - 16 < min_x:
                self.create_text(x, 24, text='…', fill=MUTED, font=_font(9), anchor='e')
                break
            self.create_text(x, 24, text=name, fill=DIM, font=_font(9), anchor='e')
            self.create_oval(x - tw - 16, 20, x - tw - 8, 28, fill=col, outline='')
            x -= tw + 34
        x0, y0, x1, y1 = self._area(w, h)
        for i in range(4):
            y = y0 + (y1 - y0) * i / 3
            self.create_line(x0, y, x1, y, fill=mix(PANEL, INK, 0.07), dash=(2, 4))
        n = len(self.labels)
        if n == 0:
            return
        step = (x1 - x0) / max(n - 1, 1)
        for i, lab in enumerate(self.labels):
            bx = x0 + step * i
            rounded_rect(self, bx - 20, y1 + 14, bx + 20, y1 + 34, 10, mix(PANEL, INK, 0.06))
            self.create_text(bx, y1 + 24, text=lab, fill=MUTED, font=_font(8))
        hi = max(vals) or 1
        self._pts = []
        for name, col, s in self.series:
            pts = [(x0 + step * i, y1 - (y1 - y0) * v / hi, v) for i, v in enumerate(s) if v is not None]
            self._pts.append((name, col, {round(p[0]): p for p in pts}))
            if len(pts) >= 2:
                self.create_line(*[q for p in pts for q in p[:2]], fill=col, width=2.5, smooth=True, capstyle='round')
            for px, py, _ in pts[-1:]:
                self.create_oval(px - 5, py - 5, px + 5, py + 5, fill=col, outline=PANEL, width=2)

    def _motion(self, e):
        w, h = self.winfo_width(), self.winfo_height()
        x0, y0, x1, y1 = self._area(w, h)
        n = len(self.labels)
        if not n or not self._pts or not (x0 - 10 <= e.x <= x1 + 10):
            self.delete('tip', 'cursor')
            return
        step = (x1 - x0) / max(n - 1, 1)
        i = min(n - 1, max(0, round((e.x - x0) / step)))
        bx = x0 + step * i
        self.delete('cursor')
        self.create_line(bx, y0, bx, y1, fill=mix(PANEL, INK, 0.25), dash=(3, 3), tags='cursor')
        lines = [(self.labels[i], WHITE, True)]
        for name, col, pts in self._pts:
            p = pts.get(round(bx))
            lines.append(('%s: %s' % (name, _num(p[2]) if p else '—'), col, False))
            if p:
                self.create_oval(p[0] - 4, p[1] - 4, p[0] + 4, p[1] + 4, fill=col, outline=PANEL, width=2, tags='cursor')
        tooltip(self, bx, min(e.y, y1), lines)


# ---------------------------------------------------------------- grafik batang
class BarChart(_Surface):
    def __init__(self, parent, title, height=280):
        super().__init__(parent, height, PANEL, 18)
        self.title, self.value, self.items = title, '', []
        self._bars = []
        self.bind('<Motion>', self._motion)
        self.bind('<Leave>', lambda e: self.delete('tip'))

    def set(self, value, items):
        """items = [(label pendek, nama lengkap, nilai)]."""
        self.value, self.items = value, list(items)
        self.redraw()

    def _paint(self, w, h):
        self._title(self.title, self.value)
        self._bars = []
        if not self.items:
            self.create_text(w / 2, h / 2 + 20, text='Belum ada data periode ini', fill=MUTED, font=_font(9))
            return
        x0, y0, x1, y1 = 20, 96, w - 20, h - 40
        n = len(self.items)
        slot = (x1 - x0) / n
        bw = max(10, min(34, slot * 0.55))
        hi = max(v for _, _, v in self.items) or 1
        top = max(range(n), key=lambda i: self.items[i][2])
        for i, (lab, name, v) in enumerate(self.items):
            cx = x0 + slot * (i + 0.5)
            rounded_rect(self, cx - bw / 2, y0, cx + bw / 2, y1, 6, mix(PANEL, INK, 0.05))
            bh = max(6, (y1 - y0) * v / hi)
            col = ACCENT if i == top else mix(PANEL, INK, 0.26)
            rounded_rect(self, cx - bw / 2, y1 - bh, cx + bw / 2, y1, 6, col)
            if i == top:
                for k in range(int(y1 - bh) + 6, int(y1) - 4, 7):    # garis tipis pada batang tertinggi
                    self.create_line(cx - bw / 2 + 3, k, cx + bw / 2 - 3, k, fill=mix(ACCENT, INK, 0.2))
            self.create_text(cx, y1 + 18, text=lab, fill=WHITE if i == top else MUTED, font=_font(8, i == top))
            self._bars.append((cx - slot / 2, cx + slot / 2, name, v))

    def _motion(self, e):
        for a, b, name, v in self._bars:
            if a <= e.x <= b:
                tooltip(self, e.x, e.y, [(name, WHITE, True), (_num(v) + ' streams', DIM, False)])
                return
        self.delete('tip')


class BarList(_Surface):
    """Judul + nilai besar + daftar (nama, teks nilai, porsi 0..1, warna)."""

    def __init__(self, parent, title, height=250):
        super().__init__(parent, height, PANEL, 18)
        self.title, self.value, self.sub, self.rows = title, '', '', []
        self.empty = 'Belum ada saldo tersinkron'

    def set(self, value, rows, sub='', empty=None):
        self.value, self.rows, self.sub = value, list(rows), sub
        if empty is not None:
            self.empty = empty
        self.redraw()

    def _paint(self, w, h):
        self._title(self.title, self.value, sub=self.sub)
        y = 104
        if not self.rows:
            self.create_text(20, y + 10, text=self.empty, fill=MUTED, font=_font(9), anchor='w', width=w - 40)
            return
        for name, text, part, col in self.rows:
            if y > h - 26:
                break
            self.create_text(20, y, text=name, fill=WHITE, font=_font(10), anchor='w', width=w * 0.55)
            self.create_text(w - 20, y, text=text, fill=WHITE, font=_font(10, True), anchor='e')
            rounded_rect(self, 20, y + 13, w - 20, y + 19, 3, CARD_HI)
            rounded_rect(self, 20, y + 13, 20 + max(6, (w - 40) * min(1, part)), y + 19, 3, col)
            y += 36


class AccountCard(_Surface):
    """Kartu akun gaya "Departments at a glance": ikon + nama + sub, ring donat (porsi),
    tiga baris statistik, pil status, garis pemisah, dan kaki (keterangan + sparkline)."""

    def __init__(self, parent, height=246):
        super().__init__(parent, height, PANEL, 20, width=300)
        self.d = None
        self.on_click = None
        self.bind('<Enter>', lambda e: self._hov(True))
        self.bind('<Leave>', lambda e: self._hov(False))
        self.bind('<ButtonRelease-1>', lambda e: self.on_click and self.on_click())

    def _hov(self, on):
        if self.on_click:
            self.configure(cursor='hand2' if on else '')
            self._color = self.hover_color(on)
            self.redraw()

    def set(self, initial, name, sub, pct, ring_color, stats, status, status_color,
            foot_label, foot_value, series=None, on_click=None):
        """stats = [(ikon, label, nilai)] maks 3; pct = 0..100."""
        self.d = dict(initial=initial, name=name, sub=sub, pct=max(0.0, min(100.0, pct or 0)),
                      ring=ring_color, stats=list(stats)[:3], status=status, scol=status_color,
                      flabel=foot_label, fvalue=foot_value, series=list(series or []))
        self.on_click = on_click
        self.redraw()

    def _fit(self, text, font, width):
        text = str(text)
        if text_width(font, text) <= width:
            return text
        while text and text_width(font, text + '…') > width:
            text = text[:-1]
        return text.rstrip() + '…'

    def _paint(self, w, h):
        d = self.d
        if not d:
            return
        c = self._color
        hb = h - 5 if self._shadow else h
        # ---- kepala: ikon kotak aksen + nama + sub + ⋮
        rounded_rect(self, 20, 18, 56, 54, 11, PURPLE)
        self.create_text(38, 36, text=(d['initial'] or '?')[:1].upper(), fill=ON_ACCENT, font=_font(14, True))
        nf = (FONT, 12, 'bold')
        self.create_text(68, 28, text=self._fit(d['name'], nf, w - 68 - 40), fill=WHITE, font=_font(12, True), anchor='w')
        self.create_text(68, 46, text=self._fit(d['sub'], (FONT, 9, 'normal'), w - 68 - 40), fill=MUTED,
                         font=_font(9), anchor='w')
        for k in (-5, 0, 5):
            self.create_oval(w - 27, 36 + k - 1.6, w - 23.8, 36 + k + 1.6, fill=MUTED, outline='')
        # ---- ring donat
        dia, top = 104, 70
        rx, ry = 20, top
        track = mix(c, INK if THEME == 'dark' else '#2a3270', 0.10)
        self.create_oval(rx + 6, ry + 6, rx + dia - 6, ry + dia - 6, outline=track, width=11)
        ext = d['pct'] / 100.0 * 359.999
        if ext > 0.5:
            self.create_arc(rx + 6, ry + 6, rx + dia - 6, ry + dia - 6, start=90, extent=-ext,
                            style='arc', outline=d['ring'], width=11)
        pct_txt = ('%.0f%%' % d['pct']) if d['pct'] >= 1 or d['pct'] == 0 else '<1%'
        self.create_text(rx + dia / 2, ry + dia / 2 - 6, text=pct_txt, fill=WHITE, font=_font(17, True))
        self.create_text(rx + dia / 2, ry + dia / 2 + 15, text='porsi', fill=MUTED, font=_font(8))
        # ---- baris statistik di kanan ring
        x0 = rx + dia + 18
        y = top + 16
        for ic, lab, val in d['stats']:
            draw_icon(self, ic, x0, y - 7, 14, MUTED)
            self.create_text(x0 + 21, y, text=lab, fill=DIM, font=_font(9), anchor='w')
            vf = (FONT, 10, 'bold')
            self.create_text(w - 22, y, text=self._fit(val, vf, w - 22 - x0 - 90), fill=WHITE,
                             font=_font(10, True), anchor='e')
            y += 25
        # pil status
        if d['status']:
            sf = (FONT, 8, 'bold')
            tw = text_width(sf, d['status'])
            py = top + 16 + 3 * 25 + 2
            rounded_rect(self, x0, py - 11, x0 + tw + 30, py + 11, 11, mix(c, d['scol'], 0.14))
            self.create_oval(x0 + 10, py - 3, x0 + 16, py + 3, fill=d['scol'], outline='')
            self.create_text(x0 + 21, py, text=d['status'], fill=mix(d['scol'], '#000000' if THEME == 'light' else '#ffffff', 0.25),
                             font=_font(8, True), anchor='w')
        # ---- pemisah + kaki
        ly = hb - 48
        self.create_line(20, ly, w - 20, ly, fill=LINE_SOFT if THEME == 'dark' else mix(c, '#2a3270', 0.08))
        fy = hb - 24
        self.create_oval(20, fy - 13, 46, fy + 13, fill=mix(c, d['ring'], 0.16), outline='')
        draw_icon(self, 'sync', 26, fy - 7, 14, d['ring'])
        self.create_text(56, fy - 7, text=d['flabel'], fill=MUTED, font=_font(8), anchor='w')
        self.create_text(56, fy + 8, text=d['fvalue'], fill=WHITE, font=_font(9, True), anchor='w')
        pts = [(i, v) for i, v in enumerate(d['series']) if v is not None]
        if len(pts) >= 2:
            sw, sh = min(110, w * 0.34), 18
            sx, sy = w - 22 - sw, fy - sh / 2
            lo, hi = min(v for _, v in pts), max(v for _, v in pts)
            span = (hi - lo) or 1
            last = max(len(d['series']) - 1, 1)
            xy = [(sx + sw * i / last, sy + sh - sh * (v - lo) / span) for i, v in pts]
            self.create_line(*[q for p in xy for q in p], fill=d['ring'], width=2.2, smooth=True, capstyle='round')


class DonutRow(_Surface):
    """Judul + nilai + kisi kartu 'donat' (ring persen) per item.

    Drop-in untuk BarList: set(value, rows, sub, empty). `part` dipakai sebagai
    porsi 0..1 yang ditampilkan sebagai ring + persen di tengah (gaya kartu referensi)."""

    def __init__(self, parent, title, height=250):
        super().__init__(parent, height, PANEL, 18)
        self.title, self.value, self.sub, self.rows = title, '', '', []
        self.empty = 'Belum ada data'

    def set(self, value, rows, sub='', empty=None):
        self.value, self.rows, self.sub = value, list(rows), sub
        if empty is not None:
            self.empty = empty
        self.redraw()

    def _paint(self, w, h):
        self._title(self.title, self.value, sub=self.sub)
        top = 100
        if not self.rows:
            self.create_text(20, top + 10, text=self.empty, fill=MUTED, font=_font(9), anchor='w', width=w - 40)
            return
        pad = 16
        avail = w - pad * 2
        cols = max(1, min(len(self.rows), int(avail // 196) or 1))
        cw = (avail - (cols - 1) * 12) / cols
        ch = 90
        rows_fit = max(1, int((h - top + 4) // (ch + 12)))
        n = min(len(self.rows), cols * rows_fit)
        d = 58                                   # diameter ring
        for i in range(n):
            name, text, part, col = self.rows[i]
            part = max(0.0, min(1.0, part))
            r, cc = i // cols, i % cols
            x0 = pad + cc * (cw + 12)
            y0 = top + r * (ch + 12)
            rounded_rect(self, x0, y0, x0 + cw, y0 + ch, 14, CARD)
            rx, ry = x0 + 16, y0 + (ch - d) / 2
            self.create_oval(rx, ry, rx + d, ry + d, outline=CARD_HI, width=7)
            ext = part * 359.999
            if ext > 0.4:
                self.create_arc(rx, ry, rx + d, ry + d, start=90, extent=-ext,
                                style='arc', outline=col, width=7)
            self.create_text(rx + d / 2, ry + d / 2, text='%d%%' % round(part * 100),
                             fill=WHITE, font=_font(12, True))
            tx = rx + d + 14
            avail_t = int(cw - d - 40)
            nm, nf = str(name), (FONT, 10, 'bold')
            if text_width(nf, nm) > avail_t:       # potong jadi satu baris + elipsis
                while nm and text_width(nf, nm + '…') > avail_t:
                    nm = nm[:-1]
                nm = nm.rstrip() + '…'
            self.create_text(tx, y0 + ch / 2 - 10, text=nm, fill=WHITE, font=_font(10, True), anchor='w')
            self.create_text(tx, y0 + ch / 2 + 11, text=text, fill=DIM, font=_font(9), anchor='w')


# ---------------------------------------------------------------- aktivitas & status
STATUS_STYLE = {
    'OK': ('Berhasil', GREEN, 'check'),
    'LOGIN': ('Perlu login', AMBER, 'key'),
    'GAGAL': ('Gagal', RED, 'alert'),
    'LEWATI': ('Dilewati', MUTED, 'circle'),
}


class Activity(_Surface):
    def __init__(self, parent, title, on_link=None, height=250):
        super().__init__(parent, height, PANEL, 18)
        self.title, self.rows, self.on_link = title, [], on_link
        self.bind('<ButtonRelease-1>', self._click)

    def set(self, rows):
        """rows = [(status, nama akun, keterangan, waktu 'dd/mm HH:MM')] terbaru dulu."""
        self.rows = list(rows)
        self.redraw()

    def _paint(self, w, h):
        self.create_text(20, 24, text=self.title, fill=DIM, font=_font(10), anchor='w')
        if self.on_link:
            rounded_rect(self, w - 108, 12, w - 16, 36, 12, mix(PANEL, INK, 0.08))
            self.create_text(w - 62, 24, text='Lihat laporan', fill=WHITE, font=_font(8))
        if not self.rows:
            self.create_text(20, 70, text='Belum ada sinkron.', fill=MUTED, font=_font(9), anchor='w')
            return
        y = 64
        for status, name, note, when in self.rows:
            if y > h - 24:
                break
            label, col, icon = STATUS_STYLE.get(status, ('', DIM, 'circle'))
            self.create_oval(20, y - 15, 50, y + 15, outline=mix(PANEL, INK, 0.2), width=1.2)
            draw_icon(self, icon, 28, y - 7, 14, col)
            self.create_text(62, y - 7, text=name, fill=WHITE, font=_font(9, True), anchor='w', width=w * 0.5)
            self.create_text(62, y + 9, text=label + ('  ·  ' + when if when else ''), fill=MUTED, font=_font(8), anchor='w')
            note = note if len(note) <= 26 else note[:25] + '…'
            self.create_text(w - 20, y, text=note, fill=col if status != 'OK' else WHITE, font=_font(9, True), anchor='e')
            y += 44

    def _click(self, e):
        if self.on_link and e.x > self.winfo_width() - 110 and e.y < 40:
            self.on_link()


class StatusGrid(_Surface):
    def __init__(self, parent, title, height=250):
        super().__init__(parent, height, PANEL, 18)
        self.title, self.value, self.cells = title, '', []
        self._boxes = []
        self.bind('<Motion>', self._motion)
        self.bind('<Leave>', lambda e: self.delete('tip'))

    def set(self, value, cells):
        """cells = [(nama akun, status 'OK'/'LOGIN'/'GAGAL'/'LEWATI'/None)]."""
        self.value, self.cells = value, list(cells)
        self.redraw()

    def _paint(self, w, h):
        self._title(self.title, self.value)
        x = 20
        for key in ('OK', 'LOGIN', 'GAGAL'):
            label, col, _ = STATUS_STYLE[key]
            self.create_rectangle(x, h - 22, x + 8, h - 14, fill=self._color_of(key), outline='')
            self.create_text(x + 13, h - 18, text=label, fill=MUTED, font=_font(8), anchor='w')
            x += text_width(_font(8), label) + 30
        self._boxes = []
        n = len(self.cells)
        if not n:
            return
        x0, y0, x1, y1 = 20, 92, w - 20, h - 34
        size = 28
        gap = 6
        while size > 6:
            cols = max(1, int((x1 - x0 + gap) // (size + gap)))
            if ((n + cols - 1) // cols) * (size + gap) <= y1 - y0:
                break
            size -= 1
        cols = max(1, int((x1 - x0 + gap) // (size + gap)))
        for i, (name, status) in enumerate(self.cells):
            cx = x0 + (i % cols) * (size + gap)
            cy = y0 + (i // cols) * (size + gap)
            self.create_rectangle(cx, cy, cx + size, cy + size, fill=self._color_of(status), outline='')
            self._boxes.append((cx, cy, cx + size, cy + size, name, status))

    @staticmethod
    def _color_of(status):
        return {'OK': mix(PANEL, WHITE, 0.85), 'LOGIN': ACCENT, 'GAGAL': RED,
                'LEWATI': mix(PANEL, INK, 0.3)}.get(status, mix(PANEL, INK, 0.1))

    def _motion(self, e):
        for a, b, c, d, name, status in self._boxes:
            if a <= e.x <= c and b <= e.y <= d:
                label = STATUS_STYLE.get(status, ('Belum disinkron',))[0]
                tooltip(self, e.x, e.y, [(name, WHITE, True), (label, DIM, False)])
                return
        self.delete('tip')


class RegionTable(tk.Canvas):
    """Tabel Asal Streams: satu baris per artis (atau per akun yang belum dibaca).

    rows = [dict(account, name, sub, artist, id_pct, us_pct, streams, updated, accent, first)]
    first=False: baris artis berikutnya dari akun yang sama (nama akun tidak diulang)."""
    HEAD, ROW = 38, 54

    def __init__(self, parent, on_open, on_read):
        self._bg = parent.cget('bg')
        super().__init__(parent, height=self.HEAD + self.ROW, bg=self._bg, highlightthickness=0, bd=0)
        self.on_open, self.on_read = on_open, on_read
        self.rows, self._hits, self._hover, self._base = [], [], None, {}
        self.bind('<Configure>', lambda e: self.redraw())
        self.bind('<Motion>', self._motion)
        self.bind('<Leave>', lambda e: self._set_hover(None))
        self.bind('<ButtonRelease-1>', self._click)

    def set(self, rows):
        self.rows = list(rows)
        self.configure(height=self.HEAD + max(1, len(self.rows)) * self.ROW + 8)
        self.redraw()

    def _cols(self, w):
        act = 176
        rest = max(400, w - act)
        spec = [('akun', 'AKUN', 0.24), ('artis', 'ARTIS', 0.17), ('id', 'INDONESIA', 0.2), ('us', 'AMERIKA SERIKAT', 0.2),
                ('streams', 'STREAMS AKUN', 0.1), ('dibaca', 'DIBACA', 0.09)]
        x, cols = 0, {}
        for key, title, part in spec:
            cols[key] = (x, rest * part, title)
            x += rest * part
        cols['aksi'] = (x, act, '')
        return cols

    def redraw(self):
        self.delete('all')
        w = self.winfo_width()
        if w < 50:
            return
        cols = self._cols(w)
        self.create_line(8, self.HEAD - 1, w - 8, self.HEAD - 1, fill=LINE_SOFT)
        for key, (x, cw, title) in cols.items():
            if title:
                self.create_text(x + 14, self.HEAD / 2, text=caps(title), fill=MUTED, font=_font(8, True), anchor='w')
        self._hits = []
        if not self.rows:
            self.create_text(w / 2, self.HEAD + 26, text='Tidak ada data yang cocok dengan filter.', fill=MUTED, font=_font(10))
            return
        for i, r in enumerate(self.rows):
            self._row(i, r, cols, w)

    def _row(self, i, r, cols, w):
        y0 = self.HEAD + i * self.ROW
        cy = y0 + self.ROW / 2
        warn = region_warnings(r.get('id_pct'), r.get('us_pct')) if r.get('artist') else []
        self._base[i] = mix(self._bg, RED, 0.07) if warn else self._bg
        bg = mix(self._base[i], INK, 0.05) if i == self._hover else self._base[i]
        self.create_rectangle(0, y0, w, y0 + self.ROW, fill=bg, outline='', tags=('rowbg', 'rowbg%d' % i))
        if r.get('first', True):
            self.create_line(8, y0, w - 8, y0, fill=mix(self._bg, INK, 0.08))
            x = cols['akun'][0] + 14
            acc = r.get('accent', ACCENT)
            self.create_oval(x, cy - 15, x + 30, cy + 15, fill=mix(self._bg, acc, 0.22), outline='')
            self.create_text(x + 15, cy, text=(r['name'][:1] or '?').upper(), fill=mix(acc, INK, 0.3), font=_font(10, True))
            avail = cols['akun'][1] - 60
            self.create_text(x + 40, cy - 8, text=_fit(r['name'], _font(10, True), avail), fill=WHITE, font=_font(10, True), anchor='w')
            self.create_text(x + 40, cy + 10, text=_fit(r.get('sub', ''), _font(8), avail), fill=MUTED, font=_font(8), anchor='w')
            sx, sw, _ = cols['streams']
            self.create_text(sx + 14, cy, text=r.get('streams', '—'), fill=DIM, font=_font(9), anchor='w')
        ax, aw, _ = cols['artis']
        if r.get('artist'):
            self.create_text(ax + 14, cy - (8 if warn else 0), text=_fit(r['artist'], _font(10), aw - 20), fill=WHITE,
                             font=_font(10), anchor='w')
            if warn:
                self.create_text(ax + 14, cy + 10, text='⚠ ' + ' · '.join(warn), fill=RED, font=_font(8, True), anchor='w')
            for key, col in (('id', GREEN), ('us', ACCENT)):
                x, cw, _ = cols[key]
                v = r.get(key + '_pct')
                if v is not None and v > (WARN_ID if key == 'id' else WARN_US):
                    col = RED
                bx0, bx1 = x + 14, x + cw - 70
                rounded_rect(self, bx0, cy - 3, bx1, cy + 3, 3, mix(self._bg, INK, 0.09))
                if v is not None and bx1 > bx0:
                    rounded_rect(self, bx0, cy - 3, bx0 + max(6, (bx1 - bx0) * min(100, max(0, v)) / 100), cy + 3, 3, col)
                txt = '—' if v is None else ('%.1f%%' % v).replace('.', ',')
                self.create_text(x + cw - 14, cy, text=txt, fill=col if v is not None else MUTED, font=_font(10, True), anchor='e')
            dx, dw, _ = cols['dibaca']
            self.create_text(dx + 14, cy, text=r.get('updated', '—'), fill=MUTED, font=_font(8), anchor='w')
        else:
            self.create_text(ax + 14, cy, text='Belum dibaca untuk periode ini', fill=MUTED, font=_font(9), anchor='w')
        if r.get('first', True):
            x, aw, _ = cols['aksi']
            right = x + aw - 10
            for key, text, primary in (('read', 'Baca', True), ('open', 'Buka', False)):
                bw = text_width(_font(9, True), text) + 26
                fill = ACCENT if primary else mix(self._bg, INK, 0.1)
                rounded_rect(self, right - bw, cy - 14, right, cy + 14, 14, fill)
                self.create_text(right - bw / 2, cy, text=text, fill=ON_ACCENT if primary else WHITE, font=_font(9, True))
                self._hits.append((right - bw, cy - 14, right, cy + 14, key, r['account']))
                right -= bw + 8

    def _index(self, y):
        i = int((y - self.HEAD) // self.ROW)
        return i if y >= self.HEAD and 0 <= i < len(self.rows) else None

    def _set_hover(self, i):
        if i != self._hover:
            for j in (self._hover, i):
                if j is not None:
                    base = self._base.get(j, self._bg)
                    self.itemconfigure('rowbg%d' % j, fill=mix(base, INK, 0.05) if j == i else base)
            self._hover = i

    def _motion(self, e):
        self._set_hover(self._index(e.y))
        over = any(a <= e.x <= c and b <= e.y <= d for a, b, c, d, _, _ in self._hits)
        self.configure(cursor='hand2' if over else '')

    def _click(self, e):
        for a, b, c, d, key, account in self._hits:
            if a <= e.x <= c and b <= e.y <= d:
                (self.on_read if key == 'read' else self.on_open)(account)
                return


class BalanceTable(tk.Canvas):
    """Tabel saldo: baris kelompok mata uang + baris akun.

    rows = [dict(kind='group', title, total, count)] atau
           [dict(kind='account', account, name, sub, value, part 0..1, known, updated, accent)]"""
    HEAD, ROW, GROUP = 38, 50, 40

    def __init__(self, parent, on_open, on_read, value_title='SALDO TERSEDIA', extra_title='DIPERBARUI',
                 read_text='Baca Saldo', empty_text='Belum dibaca'):
        self._bg = parent.cget('bg')
        super().__init__(parent, height=self.HEAD + self.ROW, bg=self._bg, highlightthickness=0, bd=0)
        self.on_open, self.on_read = on_open, on_read
        self.value_title, self.extra_title, self.read_text, self.empty_text = value_title, extra_title, read_text, empty_text
        self.rows, self._hits, self._ys, self._hover = [], [], [], None
        self.bind('<Configure>', lambda e: self.redraw())
        self.bind('<Motion>', self._motion)
        self.bind('<Leave>', lambda e: self._set_hover(None))
        self.bind('<ButtonRelease-1>', self._click)

    def set(self, rows):
        self.rows = list(rows)
        h = self.HEAD + sum(self.GROUP if r['kind'] == 'group' else self.ROW for r in self.rows) + 8
        self.configure(height=max(h, self.HEAD + self.ROW))
        self.redraw()

    def _cols(self, w):
        act = 176
        rest = max(400, w - act)
        spec = [('no', '#', 0.05), ('akun', 'AKUN', 0.33), ('saldo', self.value_title, 0.42), ('upd', self.extra_title, 0.2)]
        x, cols = 0, {}
        for key, title, part in spec:
            cols[key] = (x, rest * part, title)
            x += rest * part
        cols['aksi'] = (x, act, '')
        return cols

    def redraw(self):
        self.delete('all')
        w = self.winfo_width()
        if w < 50:
            return
        cols = self._cols(w)
        self.create_line(8, self.HEAD - 1, w - 8, self.HEAD - 1, fill=LINE_SOFT)
        for key, (x, cw, title) in cols.items():
            if title:
                self.create_text(x + 14, self.HEAD / 2, text=caps(title), fill=MUTED, font=_font(8, True), anchor='w')
        self._hits, self._ys = [], []
        if not self.rows:
            self.create_text(w / 2, self.HEAD + 26, text='Tidak ada akun yang cocok dengan filter.', fill=MUTED, font=_font(10))
            return
        y, n = self.HEAD, 0
        for i, r in enumerate(self.rows):
            if r['kind'] == 'group':
                self.create_text(14, y + self.GROUP / 2 + 4, text=r['title'], fill=WHITE, font=_font(10, True), anchor='w')
                self.create_text(14 + text_width(_font(10, True), r['title']) + 12, y + self.GROUP / 2 + 4,
                                 text='%d akun' % r['count'], fill=MUTED, font=_font(9), anchor='w')
                self.create_text(w - 14, y + self.GROUP / 2 + 4, text=r['total'], fill=WHITE, font=_font(11, True), anchor='e')
                self._ys.append((y, y + self.GROUP, None))
                y += self.GROUP
                n = 0
                continue
            n += 1
            self._row(i, r, n, y, cols, w)
            self._ys.append((y, y + self.ROW, i))
            y += self.ROW

    def _row(self, i, r, n, y0, cols, w):
        cy = y0 + self.ROW / 2
        bg = HOVER if i == self._hover else self._bg
        self.create_rectangle(6, y0 + 3, w - 6, y0 + self.ROW - 3, fill=bg, outline='', tags=('rowbg%d' % i,))
        self.create_line(14, y0, w - 14, y0, fill=LINE_SOFT)
        x, cw, _ = cols['no']
        self.create_text(x + 14, cy, text=str(n), fill=MUTED, font=_font(9), anchor='w')
        x, cw, _ = cols['akun']
        acc = r.get('accent', ACCENT)
        self.create_oval(x + 10, cy - 14, x + 38, cy + 14, fill=mix(self._bg, acc, 0.22), outline='')
        self.create_text(x + 24, cy, text=(r['name'][:1] or '?').upper(), fill=mix(acc, INK, 0.3), font=_font(10, True))
        avail = cw - 60
        self.create_text(x + 48, cy - 8, text=_fit(r['name'], _font(10, True), avail), fill=WHITE, font=_font(10, True), anchor='w')
        self.create_text(x + 48, cy + 10, text=_fit(r.get('sub', ''), _font(8), avail), fill=MUTED, font=_font(8), anchor='w')
        x, cw, _ = cols['saldo']
        known = r.get('known')
        val_w = 130
        bx0, bx1 = x + 14, x + cw - val_w - 10
        if bx1 > bx0 + 20:
            rounded_rect(self, bx0, cy - 3, bx1, cy + 3, 3, CARD_HI)
            if known and r.get('part', 0) > 0:
                rounded_rect(self, bx0, cy - 3, bx0 + max(6, (bx1 - bx0) * min(1, r['part'])), cy + 3, 3,
                             GREEN if r.get('top') else mix(GREEN, self._bg, 0.45))
        zero = known and not r.get('part')
        self.create_text(x + cw - 10, cy, text=r['value'] if known else self.empty_text,
                         fill=(MUTED if (not known or zero) else GREEN), font=_font(10, bool(known and not zero)), anchor='e')
        x, cw, _ = cols['upd']
        self.create_text(x + 14, cy, text=r.get('updated') or '—', fill=MUTED, font=_font(8), anchor='w')
        x, aw, _ = cols['aksi']
        right = x + aw - 10
        for key, text, primary in (('read', self.read_text, True), ('open', 'Buka', False)):
            bw = text_width(_font(9, True), text) + 24
            rounded_rect(self, right - bw, cy - 14, right, cy + 14, 14, ACCENT if primary else mix(self._bg, INK, 0.1))
            self.create_text(right - bw / 2, cy, text=text, fill=ON_ACCENT if primary else WHITE, font=_font(9, True))
            self._hits.append((right - bw, cy - 14, right, cy + 14, key, r['account']))
            right -= bw + 8

    def _index(self, y):
        for a, b, i in self._ys:
            if a <= y < b:
                return i
        return None

    def _set_hover(self, i):
        if i != self._hover:
            for j in (self._hover, i):
                if j is not None:
                    self.itemconfigure('rowbg%d' % j, fill=HOVER if j == i else self._bg)
            self._hover = i

    def _motion(self, e):
        self._set_hover(self._index(e.y))
        over = any(a <= e.x <= c and b <= e.y <= d for a, b, c, d, _, _ in self._hits)
        self.configure(cursor='hand2' if over else '')

    def _click(self, e):
        for a, b, c, d, key, account in self._hits:
            if a <= e.x <= c and b <= e.y <= d:
                (self.on_read if key == 'read' else self.on_open)(account)
                return


class GroupTable(tk.Canvas):
    """Tabel umum berkelompok (dipakai Penghasilan & Daftar Akun).

    columns = [(key, judul, bobot, 'w'/'e')]; kolom aksi di kanan selebar actions_width.
    rows: {'kind': 'group', 'title', 'sub', 'right', 'actions': [(label, fungsi, utama?)]}
          {'kind': 'item', 'name', 'accent', 'cells': {key: teks | (teks, warna, tebal)},
           'subs': {key: teks kecil}, 'bars': {key: 0..1}, 'actions': [...]}
    Kolom pertama menampilkan avatar inisial `name`."""
    HEAD, ROW, GROUP = 36, 52, 50

    def __init__(self, parent, columns, actions_width=170, empty_text='Tidak ada data.'):
        self._bg = parent.cget('bg')
        super().__init__(parent, height=self.HEAD + self.ROW, bg=self._bg, highlightthickness=0, bd=0)
        self.columns, self.actions_width, self.empty_text = list(columns), actions_width, empty_text
        self.rows, self._hits, self._ys, self._hover = [], [], [], None
        self.bind('<Configure>', lambda e: self.redraw())
        self.bind('<Motion>', self._motion)
        self.bind('<Leave>', lambda e: self._set_hover(None))
        self.bind('<ButtonRelease-1>', self._click)

    def set(self, rows):
        self.rows = list(rows)
        h = self.HEAD + sum(self.GROUP if r['kind'] == 'group' else self.ROW for r in self.rows) + 8
        self.configure(height=max(h, self.HEAD + self.ROW))
        self.redraw()

    def _cols(self, w):
        rest = max(200, w - self.actions_width)
        total = sum(c[2] for c in self.columns) or 1
        x, cols = 0, {}
        for key, title, weight, align in self.columns:
            cw = rest * weight / total
            cols[key] = (x, cw, title, align)
            x += cw
        return cols, x

    def redraw(self):
        self.delete('all')
        w = self.winfo_width()
        if w < 50:
            return
        cols, ax = self._cols(w)
        self.create_line(8, self.HEAD - 1, w - 8, self.HEAD - 1, fill=LINE_SOFT)
        for key, (x, cw, title, align) in cols.items():
            if title:
                tx = x + cw - 12 if align == 'e' else x + 14
                self.create_text(tx, self.HEAD / 2, text=caps(title), fill=MUTED, font=_font(8, True), anchor=align)
        self._hits, self._ys = [], []
        if not self.rows:
            self.create_text(w / 2, self.HEAD + 26, text=self.empty_text, fill=MUTED, font=_font(10))
            return
        y = self.HEAD
        for i, r in enumerate(self.rows):
            if r['kind'] == 'group':
                self._group(r, y, w)
                self._ys.append((y, y + self.GROUP, None))
                y += self.GROUP
            else:
                self._item(i, r, y, cols, ax, w)
                self._ys.append((y, y + self.ROW, i))
                y += self.ROW

    def _actions(self, actions, right, cy):
        for label, fn, primary in reversed(actions or []):
            bw = text_width(_font(9, True), label) + 22
            rounded_rect(self, right - bw, cy - 13, right, cy + 13, 13, ACCENT if primary else mix(self._bg, INK, 0.1))
            self.create_text(right - bw / 2, cy, text=label, fill=ON_ACCENT if primary else WHITE, font=_font(9, True))
            self._hits.append((right - bw, cy - 13, right, cy + 13, fn))
            right -= bw + 6
        return right

    def _group(self, r, y0, w):
        cy = y0 + self.GROUP / 2 + 4
        self.create_line(0, y0 + 6, w, y0 + 6, fill=mix(self._bg, INK, 0.05))
        self.create_text(14, cy - 7, text=r.get('title', ''), fill=WHITE, font=_font(11, True), anchor='w')
        if r.get('sub'):
            self.create_text(14, cy + 10, text=r['sub'], fill=MUTED, font=_font(8), anchor='w')
        right = self._actions(r.get('actions'), w - 10, cy)
        if r.get('right'):
            self.create_text(right - 10, cy, text=r['right'], fill=GREEN, font=_font(10, True), anchor='e')

    def _item(self, i, r, y0, cols, ax, w):
        cy = y0 + self.ROW / 2
        bg = HOVER if i == self._hover else self._bg
        self.create_rectangle(6, y0 + 3, w - 6, y0 + self.ROW - 3, fill=bg, outline='', tags=('rowbg%d' % i,))
        self.create_line(14, y0, w - 14, y0, fill=LINE_SOFT)
        cells, subs, bars = r.get('cells', {}), r.get('subs', {}), r.get('bars', {})
        for n, (key, (x, cw, title, align)) in enumerate(cols.items()):
            val = cells.get(key, '')
            text, color, bold = (val + (None, None))[:3] if isinstance(val, tuple) else (val, None, None)
            color = color or (WHITE if n == 0 else DIM)
            bold = (n == 0) if bold is None else bold
            x0 = x + 14
            if n == 0 and r.get('name'):
                acc = r.get('accent', ACCENT)
                self.create_oval(x0 - 4, cy - 14, x0 + 24, cy + 14, fill=mix(self._bg, acc, 0.22), outline='')
                self.create_text(x0 + 10, cy, text=(r['name'][:1] or '?').upper(), fill=mix(acc, INK, 0.3), font=_font(10, True))
                x0 += 36
            avail = cw - (x0 - x) - 12
            sub = subs.get(key)
            tx = x + cw - 12 if align == 'e' else x0
            dy = -8 if (sub or key in bars) else 0
            size = 10
            if align == 'e':                      # angka: kecilkan huruf dulu sebelum dipotong
                while size > 8 and text_width(_font(size, bold), str(text)) > avail:
                    size -= 1
            self.create_text(tx, cy + dy, text=_fit(text, _font(size, bold), avail), fill=color, font=_font(size, bold), anchor=align)
            if key in bars:
                bx1 = x + cw - 12
                bx0 = max(x0, bx1 - avail)
                rounded_rect(self, bx0, cy + 8, bx1, cy + 14, 3, CARD_HI)
                if bars[key] > 0:
                    rounded_rect(self, bx1 - max(4, (bx1 - bx0) * min(1, bars[key])), cy + 8, bx1, cy + 14, 3, ACCENT)
            elif sub:
                self.create_text(tx, cy + 10, text=_fit(sub, _font(8), avail), fill=MUTED, font=_font(8), anchor=align)
        self._actions(r.get('actions'), w - 10, cy)

    def _index(self, y):
        for a, b, i in self._ys:
            if a <= y < b:
                return i
        return None

    def _set_hover(self, i):
        if i != self._hover:
            for j in (self._hover, i):
                if j is not None:
                    self.itemconfigure('rowbg%d' % j, fill=HOVER if j == i else self._bg)
            self._hover = i

    def _motion(self, e):
        self._set_hover(self._index(e.y))
        over = any(a <= e.x <= c and b <= e.y <= d for a, b, c, d, _ in self._hits)
        self.configure(cursor='hand2' if over else '')

    def _click(self, e):
        for a, b, c, d, fn in self._hits:
            if a <= e.x <= c and b <= e.y <= d:
                fn()
                return


def _fit(text, font, width):
    text = str(text)
    if width <= 10 or text_width(font, text) <= width:
        return text
    while text and text_width(font, text + '…') > width:
        text = text[:-1]
    return text + '…'


class StackedBar(_Surface):
    """Satu batang bertumpuk + keterangan (mis. komposisi HP per status). items=[(label, nilai, warna)]."""

    def __init__(self, parent, height=96):
        super().__init__(parent, height, CARD, 14)
        self.items = []

    def set(self, items):
        self.items = list(items)
        self.redraw()

    def _paint(self, w, h):
        total = sum(v for _, v, _ in self.items) or 0
        x0, x1, y0, y1 = 18, w - 18, 18, 34
        rounded_rect(self, x0, y0, x1, y1, 8, mix(CARD, INK, 0.08))
        if total:
            x = x0
            shown = [(lab, v, col) for lab, v, col in self.items if v > 0]
            for i, (lab, v, col) in enumerate(shown):
                seg = (x1 - x0) * v / total
                end = x1 if i == len(shown) - 1 else x + seg
                self.create_rectangle(x, y0, end, y1, fill=col, outline='')
                x = end
        lx = x0
        for lab, v, col in self.items:
            pct = (v / total * 100) if total else 0
            text = '%s  %s  (%.0f%%)' % (lab, _num(v), pct)
            self.create_oval(lx, 56, lx + 10, 66, fill=col, outline='')
            self.create_text(lx + 16, 61, text=text, fill=DIM, font=_font(9), anchor='w')
            lx += text_width(_font(9), text) + 40




# ---------------------------------------------------------------- kartu ringkasan per akun ("level kanal")
class ChannelCard(_Surface):
    """Kartu satu akun: nama, streams periode, % perubahan, dan batang mini (streams harian terakhir)."""

    def __init__(self, parent, height=118, on_click=None):
        super().__init__(parent, height, CARD, 14, width=150)
        self.name, self.color = '', ACCENT
        self.value, self.pct, self.pct_color, self.sub = '—', '', GREEN, ''
        self.bars, self.bars_max = [], 1
        self.on_click = on_click
        self.configure(cursor='hand2' if on_click else 'arrow')
        self.bind('<Enter>', lambda e: self._hover(True))
        self.bind('<Leave>', lambda e: self._hover(False))
        self.bind('<ButtonRelease-1>', lambda e: self.on_click() if self.on_click else None)

    def set_click(self, cb):
        """Pasang / lepas aksi klik (kartu dipakai ulang antar render)."""
        self.on_click = cb
        self.configure(cursor='hand2' if cb else 'arrow')

    def _hover(self, on):
        self._color = self.hover_color(on and bool(self.on_click))
        self.redraw()

    def set(self, name, color, value, pct='', pct_color=GREEN, sub='', bars=None, bars_max=1):
        self.name, self.color, self.value = name, color, value
        self.pct, self.pct_color, self.sub = pct, pct_color, sub
        self.bars, self.bars_max = list(bars or []), bars_max or 1
        self.redraw()

    def _paint(self, w, h):
        c = self._color
        self.create_rectangle(0, 0, 4, h, fill=self.color, outline='', width=0)
        self.create_oval(14, 16, 24, 26, fill=self.color, outline='')
        self.create_text(32, 21, text=_fit(self.name, _font(9, True), w - 44), fill=WHITE, font=_font(9, True), anchor='w')
        size = 16
        while size > 10 and text_width(_font(size, True), self.value) > w - 28:
            size -= 1
        self.create_text(14, 44, text=self.value, fill=WHITE, font=_font(size, True), anchor='w')
        x = 14
        if self.pct:
            x += chip(self, 14, 64, self.pct, self.pct_color, c) + 6
        if self.sub:
            self.create_text(x, 64, text=self.sub, fill=MUTED, font=_font(8), anchor='w')
        # batang mini: streams harian (dibandingkan akun tertinggi)
        bars = self.bars[-10:]
        if bars:
            y0, y1, x0, x1 = 80, h - 10, 14, w - 12
            gap = 2
            bw = max(2, (x1 - x0 - gap * (len(bars) - 1)) / len(bars))
            for i, v in enumerate(bars):
                bx = x0 + i * (bw + gap)
                rounded_rect(self, bx, y0, bx + bw, y1, 2, mix(c, INK, 0.06))
                if v:
                    bh = max(2, (y1 - y0) * min(1.0, v / self.bars_max))
                    rounded_rect(self, bx, y1 - bh, bx + bw, y1, 2, self.color)

# ---------------------------------------------------------------- Stream harian per akun
DAILY_COLORS = ['#f2672a', '#12a889', '#d99a0b', '#1faa45', '#e2508b', '#9f8cf2', '#3b82f6', '#e5484d',
                '#14b8c4', '#c084fc', '#f59e0b', '#06b6d4', '#8b5cf6', '#ec4899', '#22c55e', '#ef4444',
                '#0ea5e9', '#a3e635', '#fb7185', '#2dd4bf', '#eab308', '#6366f1', '#f97316', '#10b981',
                '#d946ef', '#64748b', '#84cc16', '#e11d48', '#0891b2', '#7c3aed']
OTHER_COLOR = '#71717a'


def daily_color(i):
    return DAILY_COLORS[i % len(DAILY_COLORS)]


def short_num(v):
    """75500 -> '75,5 rb', 1250000 -> '1,3 jt', 4953 -> '4.953'."""
    v = float(v or 0)
    for div, unit in ((1e9, 'M'), (1e6, 'jt'), (1e4, 'rb')):
        if abs(v) >= div:
            d = div if unit != 'rb' else 1e3
            t = ('%.1f' % (v / d)).replace('.', ',')
            return (t[:-2] if t.endswith(',0') else t) + ' ' + unit
    return _num(v)


def _nice_max(hi, ticks=4):
    if hi <= 0:
        return 1, 1
    raw = hi / ticks
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if m * mag >= raw:
            step = m * mag
            break
    return step * math.ceil(hi / step), step


class DailyChart(_Surface):
    """Streams per hari: batang bertumpuk per akun + garis total. Pilihan 7/14/30 hari di kanan atas."""
    RANGES = (7, 14, 30)

    def __init__(self, parent, title, height=420, days=7, on_range=None):
        super().__init__(parent, height, PANEL, 18)
        self.title, self.note, self.days, self.on_range = title, '', days, on_range
        self.labels, self.full, self.series = [], [], []
        self._chips, self._slots, self._area = [], [], None
        self.bind('<Motion>', self._motion)
        self.bind('<Leave>', lambda e: self.delete('tip', 'cursor'))
        self.bind('<ButtonRelease-1>', self._click)

    def set(self, labels, full_labels, series, note='', empty=''):
        """series = [(nama, warna, [nilai/None per hari])]."""
        self.labels, self.full, self.series, self.note = list(labels), list(full_labels), list(series), note
        self.empty = empty
        self.redraw()

    def totals(self):
        out = []
        for i in range(len(self.labels)):
            vals = [s[i] for _, _, s in self.series if s[i] is not None]
            out.append(sum(vals) if vals else None)
        return out

    def _legend(self, w):
        """Baris keterangan (dibungkus) -> [(x, y, nama, warna)], tinggi."""
        items = [('Total', INK)] + [(n, c) for n, c, _ in self.series]
        rows, x, y = [], 0, 0
        line = []
        for name, col in items:
            tw = text_width(_font(9), name) + 30
            if line and x + tw > w - 40:
                rows.append((x, line))
                line, x = [], 0
            line.append((x, name, col))
            x += tw
        if line:
            rows.append((x, line))
        out = []
        for r, (width, line) in enumerate(rows):
            left = (w - width) / 2
            for x, name, col in line:
                out.append((left + x, r * 20, name, col))
        return out, len(rows) * 20

    def _paint(self, w, h):
        self.create_text(20, 26, text=self.title, fill=WHITE, font=_font(12, True), anchor='w')
        if self.note:
            self.create_text(20, 48, text=self.note, fill=MUTED, font=_font(8), anchor='w')
        # pilihan rentang
        self._chips = []
        x = w - 18
        for n in reversed(self.RANGES):
            text = '%d hari' % n
            cw = text_width(_font(9, n == self.days), text) + 22
            sel = n == self.days
            rounded_rect(self, x - cw, 12, x, 40, 14, (WHITE if THEME == 'dark' else PURPLE) if sel else mix(PANEL, INK, 0.07))
            self.create_text(x - cw / 2, 26, text=text, font=_font(9, sel),
                             fill=(('#111113' if THEME == 'dark' else '#ffffff') if sel else DIM))
            self._chips.append((x - cw, x, n))
            x -= cw + 6
        legend, lh = self._legend(w)
        x0, y0, x1, y1 = 64, 84, w - 22, h - 46 - lh
        self._area = (x0, y0, x1, y1)
        totals = self.totals()
        known = [t for t in totals if t is not None]
        n = len(self.labels)
        if not known or n == 0:
            self.create_text(w / 2, (y0 + y1) / 2, text=getattr(self, 'empty', '') or 'Belum ada data harian',
                             fill=MUTED, font=_font(10), justify='center', width=w - 120)
            return
        top, step = _nice_max(max(known))
        k = 0
        while k * step <= top + 1e-9:
            y = y1 - (y1 - y0) * (k * step) / top
            self.create_line(x0, y, x1, y, fill=mix(PANEL, INK, 0.07))
            self.create_text(x0 - 10, y, text=short_num(k * step) if k else '0', fill=MUTED, font=_font(8), anchor='e')
            k += 1
        slot = (x1 - x0) / n
        bw = max(6, min(slot * 0.84, 150))
        self._slots = []
        pts = []
        for i in range(n):
            cx = x0 + slot * (i + 0.5)
            self.create_text(cx, y1 + 16, text=self.labels[i], fill=MUTED, font=_font(8))
            self._slots.append((x0 + slot * i, x0 + slot * (i + 1), i))
            if totals[i] is None:
                continue
            yb = y1
            for name, col, s in self.series:
                v = s[i] or 0
                if v <= 0:
                    continue
                yt = yb - (y1 - y0) * v / top
                self.create_rectangle(cx - bw / 2, yt, cx + bw / 2, yb, fill=col, outline=PANEL)
                yb = yt
            pts.append((cx, y1 - (y1 - y0) * totals[i] / top, totals[i]))
        if len(pts) >= 2:
            self.create_line(*[q for p in pts for q in p[:2]], fill=INK, width=1.6, smooth=True)
        for px, py, v in pts:
            self.create_oval(px - 3.5, py - 3.5, px + 3.5, py + 3.5, fill=INK, outline=PANEL)
            self.create_text(px, py - 11, text=short_num(v), fill=DIM, font=_font(8, True))
        for lx, ly, name, col in legend:
            y = y1 + 36 + ly
            self.create_oval(lx, y - 6, lx + 12, y + 6, fill=col, outline='')
            self.create_text(lx + 18, y, text=name, fill=DIM, font=_font(9), anchor='w')

    def _click(self, e):
        for a, b, n in self._chips:
            if a <= e.x <= b and 12 <= e.y <= 40 and n != self.days:
                self.days = n
                if self.on_range:
                    self.on_range(n)
                return

    def _motion(self, e):
        if not self._area or not self._slots:
            return
        x0, y0, x1, y1 = self._area
        if not (y0 - 10 <= e.y <= y1 + 4):
            self.delete('tip', 'cursor')
            return
        totals = self.totals()
        for a, b, i in self._slots:
            if a <= e.x < b:
                if totals[i] is None:
                    break
                self.delete('cursor')
                self.create_rectangle(a + 1, y0, b - 1, y1, outline=mix(PANEL, INK, 0.25), dash=(3, 3), tags='cursor')
                rows = sorted(((s[i] or 0, n, c) for n, c, s in self.series if s[i]), reverse=True)
                lines = [(self.full[i] if i < len(self.full) else self.labels[i], WHITE, True),
                         ('Total: ' + _num(totals[i]), INK, True)]
                lines += [('%s: %s' % (n, _num(v)), c, False) for v, n, c in rows[:12]]
                tooltip(self, (a + b) / 2, min(e.y, y1 - 10), lines)
                return
        self.delete('tip', 'cursor')


class Segmented(tk.Canvas):
    """Tombol tab berbentuk kapsul (mis. Ringkasan | Daftar Akun)."""

    def __init__(self, parent, options, value, command):
        self._outer = parent.cget('bg')
        super().__init__(parent, height=38, bg=self._outer, highlightthickness=0, bd=0, cursor='hand2')
        self.options, self.value, self.command = list(options), value, command
        self._spans = []
        widths = [text_width(_font(10, True), o) + 36 for o in self.options]
        self.configure(width=sum(widths) + 8)
        self.bind('<Configure>', lambda e: self.redraw())
        self.bind('<ButtonRelease-1>', self._click)

    def set(self, value):
        self.value = value
        self.redraw()

    def redraw(self):
        self.delete('all')
        w, h = self.winfo_width(), self.winfo_height()
        if w < 10:
            return
        rounded_rect(self, 0.5, 0.5, w - 0.5, h - 0.5, 10, CARD, LINE)
        x = 4
        self._spans = []
        for o in self.options:
            ow = text_width(_font(10, True), o) + 36
            if o == self.value:
                rounded_rect(self, x, 4, x + ow, h - 4, 8, CARD_HI)
            self.create_text(x + ow / 2, h / 2, text=o, font=_font(10, o == self.value),
                             fill=WHITE if o == self.value else DIM)
            self._spans.append((x, x + ow, o))
            x += ow

    def _click(self, e):
        for a, b, o in self._spans:
            if a <= e.x <= b and o != self.value:
                self.set(o)
                self.command(o)


def _num(x):
    try:
        return f'{int(round(x)):,}'.replace(',', '.')
    except (TypeError, ValueError):
        return '—'
