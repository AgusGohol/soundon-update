"""Kunci aplikasi Dashboard Distributor dengan kata sandi saja (tanpa email / nama pengguna).

- Kata sandi disimpan sebagai hash PBKDF2-SHA256 + salt (bukan teks asli) di ~/SoundOnAccounts/login.json
  (folder data; tidak disentuh pembaruan aplikasi).
- File login.json lama (4.2.0, nama samaran) tetap diterima: sandi nama samaran mana pun membuka aplikasi
  sampai sandi diganti. Data Gmail lama diabaikan.
Catatan jujur: ini kunci tampilan aplikasi. File data di folder SoundOnAccounts tidak dienkripsi.
"""
import base64
import hashlib
import hmac
import json
import os
import time
import tkinter as tk
from tkinter import messagebox

import ui_theme as UI
from ui_theme import BG, PANEL, CARD, LINE, WHITE, DIM, MUTED, PURPLE, GREEN, RED, FONT

BASE = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts')
LOGIN_FILE = os.path.join(BASE, 'login.json')
ITERATIONS = 200_000
MIN_LENGTH = 4
MAX_TRIES, WAIT_SECONDS = 5, 30


# ---------------------------------------------------------------- penyimpanan
def load():
    try:
        with open(LOGIN_FILE, encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (OSError, ValueError):
        pass
    return None


def save(data):
    os.makedirs(BASE, exist_ok=True)
    tmp = LOGIN_FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    os.replace(tmp, LOGIN_FILE)


def _hash(password, salt):
    return hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt, ITERATIONS)


def _records(data):
    rec = []
    if isinstance(data.get('password'), dict):
        rec.append(data['password'])
    rec += [u for u in data.get('users', []) if isinstance(u, dict)]   # 4.2.0
    return rec


def has_password(data):
    return bool(data and _records(data))


def set_password(data, password):
    if len(password) < MIN_LENGTH:
        raise ValueError('Kata sandi minimal %d karakter.' % MIN_LENGTH)
    salt = os.urandom(16)
    data['password'] = {'salt': base64.b64encode(salt).decode(), 'hash': base64.b64encode(_hash(password, salt)).decode(),
                        'created': time.strftime('%Y-%m-%d %H:%M')}
    for old in ('users', 'google', 'last_user'):
        data.pop(old, None)
    return data


def check_password(data, password):
    ok = False
    for r in _records(data):
        try:
            want = base64.b64decode(r['hash'])
            got = _hash(password, base64.b64decode(r['salt']))
        except (KeyError, ValueError, TypeError):
            continue
        ok = hmac.compare_digest(want, got) or ok
    return ok


def active(data):
    return bool(data and data.get('enabled') and has_password(data))


# ---------------------------------------------------------------- tampilan
def _entry(parent, var, show=None):
    e = tk.Entry(parent, textvariable=var, show=show or '', bg=CARD, fg=WHITE, insertbackground=WHITE, relief='flat',
                 font=(FONT, 11), highlightthickness=1, highlightbackground=LINE, highlightcolor=PURPLE)
    return e


def _window(master, title):
    w = tk.Toplevel(master)
    w.title(title)
    w.configure(bg=BG)
    w.resizable(False, False)
    w.protocol('WM_DELETE_WINDOW', lambda: w.destroy())
    return w


def _center(w, width, height):
    w.update_idletasks()
    x = max(0, (w.winfo_screenwidth() - width) // 2)
    y = max(0, (w.winfo_screenheight() - height) // 3)
    w.geometry('%dx%d+%d+%d' % (width, height, x, y))


def _brand(parent, subtitle):
    head = tk.Frame(parent, bg=PANEL)
    head.pack(fill='x', pady=(0, 18))
    logo = tk.Canvas(head, width=44, height=44, bg=PANEL, highlightthickness=0)
    UI.rounded_rect(logo, 0, 0, 44, 44, 12, PURPLE)
    UI.draw_icon(logo, 'music', 10, 10, 24, '#ffffff')
    logo.pack(side='left')
    t = tk.Frame(head, bg=PANEL)
    t.pack(side='left', padx=12)
    tk.Label(t, text='Dashboard Distributor', font=(FONT, 15, 'bold'), fg=WHITE, bg=PANEL).pack(anchor='w')
    tk.Label(t, text=subtitle, font=(FONT, 9), fg=DIM, bg=PANEL).pack(anchor='w')


def login_window(master, data, on_success, on_close):
    """Layar kunci: hanya kata sandi. on_success() sekali; on_close() bila ditutup tanpa masuk."""
    w = _window(master, 'Masuk — Dashboard Distributor')
    state = {'done': False, 'tries': 0, 'wait_until': 0.0}
    card = UI.RoundedPanel(w, outer=BG, color=PANEL, radius=18)
    card.pack(fill='both', expand=True, padx=22, pady=22)
    body = tk.Frame(card, bg=PANEL)
    body.pack(fill='both', expand=True, padx=26, pady=24)
    _brand(body, 'Masukkan kata sandi untuk membuka')
    msg = tk.StringVar(value='')

    def closed():
        if not state['done']:
            state['done'] = True
            w.destroy()
            on_close()
    w.protocol('WM_DELETE_WINDOW', closed)

    pass_v = tk.StringVar()
    tk.Label(body, text='KATA SANDI', font=(FONT, 8, 'bold'), fg=MUTED, bg=PANEL).pack(anchor='w')
    e = _entry(body, pass_v, show='•')
    e.pack(fill='x', ipady=7, pady=(4, 12))

    def try_open(*_):
        if state['done']:
            return
        now = time.time()
        if now < state['wait_until']:
            msg.set('Terlalu banyak percobaan. Tunggu %d detik.' % (state['wait_until'] - now + 1))
            return
        if check_password(data, pass_v.get()):
            state['done'] = True
            w.destroy()
            on_success()
            return
        state['tries'] += 1
        pass_v.set('')
        if state['tries'] >= MAX_TRIES:
            state['tries'] = 0
            state['wait_until'] = time.time() + WAIT_SECONDS
            msg.set('Salah %d kali. Tunggu %d detik.' % (MAX_TRIES, WAIT_SECONDS))
        else:
            msg.set('Kata sandi salah.')
    UI.RoundButton(body, 'Buka', try_open, icon='key', variant='primary', height=38).pack(fill='x')
    tk.Label(body, textvariable=msg, font=(FONT, 9), fg=RED, bg=PANEL, wraplength=340, justify='left').pack(anchor='w', pady=(10, 0))
    e.bind('<Return>', try_open)
    _center(w, 450, 330)
    w.lift()
    w.attributes('-topmost', True)
    w.after(400, lambda: w.attributes('-topmost', False))
    e.focus_force()
    return w


def setup_window(master, on_done):
    """Pertama kali: buat kata sandi (atau Lewati). on_done(True)."""
    w = _window(master, 'Atur kata sandi — Dashboard Distributor')
    card = UI.RoundedPanel(w, outer=BG, color=PANEL, radius=18)
    card.pack(fill='both', expand=True, padx=22, pady=22)
    body = tk.Frame(card, bg=PANEL)
    body.pack(fill='both', expand=True, padx=26, pady=24)
    _brand(body, 'Kunci aplikasi dengan kata sandi')
    tk.Label(body, text='Buat kata sandi. Setiap kali aplikasi dibuka, kata sandi ini diminta. '
             'Bisa diganti atau dimatikan di Pengaturan > Kata sandi.', font=(FONT, 9), fg=DIM, bg=PANEL,
             wraplength=340, justify='left').pack(anchor='w', pady=(0, 14))
    vs = [tk.StringVar() for _ in range(2)]
    entries = []
    for cap, v in (('KATA SANDI (min. %d)' % MIN_LENGTH, vs[0]), ('ULANGI KATA SANDI', vs[1])):
        tk.Label(body, text=cap, font=(FONT, 8, 'bold'), fg=MUTED, bg=PANEL).pack(anchor='w')
        e = _entry(body, v, '•')
        e.pack(fill='x', ipady=7, pady=(4, 10))
        entries.append(e)
    msg = tk.StringVar()
    done = {'v': False}

    def finish():
        if done['v']:
            return
        done['v'] = True
        w.destroy()
        on_done(True)

    def create(*_):
        if vs[0].get() != vs[1].get():
            msg.set('Kata sandi tidak sama.')
            return
        data = load() or {}
        try:
            set_password(data, vs[0].get())
        except ValueError as ex:
            msg.set(str(ex))
            return
        data['enabled'] = True
        try:
            save(data)
        except OSError as ex:
            msg.set('Gagal menyimpan: %s' % ex)
            return
        finish()

    def skip():
        if not messagebox.askyesno('Tanpa kata sandi', 'Aplikasi dibuka tanpa kata sandi.\nKata sandi bisa diaktifkan kapan saja di Pengaturan.\n\nLanjut tanpa kata sandi?', parent=w):
            return
        try:
            save({'enabled': False})
        except OSError:
            pass
        finish()
    acts = tk.Frame(body, bg=PANEL)
    acts.pack(fill='x', pady=(6, 0))
    UI.RoundButton(acts, 'Simpan & buka', create, variant='primary', height=38).pack(side='right')
    UI.RoundButton(acts, 'Lewati', skip, variant='ghost', height=38).pack(side='right', padx=8)
    tk.Label(body, textvariable=msg, font=(FONT, 9), fg=RED, bg=PANEL, wraplength=340, justify='left').pack(anchor='w', pady=(10, 0))
    entries[0].bind('<Return>', lambda e: entries[1].focus_set())
    entries[1].bind('<Return>', create)
    w.protocol('WM_DELETE_WINDOW', skip)
    _center(w, 450, 430)
    w.lift()
    entries[0].focus_force()
    return w


def gate(root):
    """Dipanggil saat aplikasi dibuka (root tersembunyi). True = boleh masuk."""
    data = load()
    result = {'ok': None}
    if data is None:
        setup_window(root, lambda _ok: result.update(ok=True))
    elif not active(data):
        return True
    else:
        login_window(root, data, lambda: result.update(ok=True), lambda: result.update(ok=False))
    while result['ok'] is None:
        root.update()
        time.sleep(0.02)
    return result['ok']


def lock(root, on_unlocked=None):
    """Kunci aplikasi yang sedang terbuka: sembunyikan jendela utama sampai kata sandi dimasukkan."""
    data = load()
    if not active(data):
        messagebox.showinfo('Kata sandi belum aktif', 'Atur kata sandi dulu di Pengaturan.', parent=root)
        return
    root.withdraw()

    def unlocked():
        root.deiconify()
        root.lift()
        if on_unlocked:
            on_unlocked()
    login_window(root, data, unlocked, lambda: root.after(50, root.destroy))
