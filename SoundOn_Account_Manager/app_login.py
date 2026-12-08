"""Login aplikasi Dashboard Distributor: kunci saat dibuka (Gmail atau nama samaran).

- Nama samaran: nama pengguna + kata sandi; disimpan sebagai hash PBKDF2-SHA256 (bukan teks asli).
- Gmail: OAuth Google untuk aplikasi desktop (browser + alamat 127.0.0.1, PKCE). Perlu Client ID &
  Client Secret milik pengguna sendiri (Google Cloud Console > Credentials > OAuth client ID > Desktop app).
  Hanya email di daftar izin yang boleh masuk. Token Google tidak disimpan.
- Semua di ~/SoundOnAccounts/login.json (folder data; tidak disentuh pembaruan aplikasi).
Catatan jujur: ini kunci tampilan aplikasi. File data di folder SoundOnAccounts tidak dienkripsi.
"""
import base64
import hashlib
import hmac
import http.server
import json
import os
import secrets
import socket
import threading
import time
import tkinter as tk
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from tkinter import messagebox

import ui_theme as UI
from ui_theme import BG, PANEL, CARD, LINE, WHITE, DIM, MUTED, PURPLE, GREEN, RED, FONT

BASE = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts')
LOGIN_FILE = os.path.join(BASE, 'login.json')
ITERATIONS = 200_000
MAX_TRIES, WAIT_SECONDS = 5, 30
AUTH_URL = 'https://accounts.google.com/o/oauth2/v2/auth'
TOKEN_URL = 'https://oauth2.googleapis.com/token'
TOKENINFO_URL = 'https://oauth2.googleapis.com/tokeninfo'
GOOGLE_TIMEOUT = 180


# ---------------------------------------------------------------- penyimpanan
def load():
    try:
        with open(LOGIN_FILE, encoding='utf-8') as f:
            data = json.load(f)
        if isinstance(data, dict):
            data.setdefault('users', [])
            data.setdefault('google', {})
            data['google'].setdefault('allowed', [])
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


def set_user(data, name, password):
    name = ' '.join(str(name).split())
    if len(name) < 3:
        raise ValueError('Nama samaran minimal 3 huruf.')
    if len(password) < 6:
        raise ValueError('Kata sandi minimal 6 karakter.')
    salt = os.urandom(16)
    entry = {'name': name, 'salt': base64.b64encode(salt).decode(), 'hash': base64.b64encode(_hash(password, salt)).decode(),
             'created': time.strftime('%Y-%m-%d %H:%M')}
    data['users'] = [u for u in data['users'] if u.get('name', '').casefold() != name.casefold()] + [entry]
    return name


def check_user(data, name, password):
    name = ' '.join(str(name).split()).casefold()
    for u in data.get('users', []):
        if u.get('name', '').casefold() == name:
            try:
                want = base64.b64decode(u['hash'])
                got = _hash(password, base64.b64decode(u['salt']))
            except (KeyError, ValueError):
                return None
            return u['name'] if hmac.compare_digest(want, got) else None
    _hash(password, b'0' * 16)                 # waktu sama walau nama tidak ada
    return None


def google_ready(data):
    g = data.get('google', {})
    return bool(g.get('client_id') and g.get('client_secret') and g.get('allowed'))


def normalize_emails(text):
    out = []
    for part in str(text).replace(';', ',').replace('\n', ',').split(','):
        e = part.strip().lower()
        if e and '@' in e and e not in out:
            out.append(e)
    return out


# ---------------------------------------------------------------- Google OAuth (desktop, loopback + PKCE)
class _Catch(http.server.BaseHTTPRequestHandler):
    result = None

    def do_GET(self):
        q = urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query)
        if 'code' not in q and 'error' not in q:
            self.send_response(404); self.end_headers(); return
        type(self).result = {k: v[0] for k, v in q.items()}
        ok = 'code' in q
        body = ('<html><body style="font-family:sans-serif;background:#0a0a0b;color:#fff;text-align:center;padding-top:80px">'
                '<h2>%s</h2><p>Kembali ke Dashboard Distributor. Tab ini boleh ditutup.</p></body></html>'
                % ('Login Google diterima' if ok else 'Login Google dibatalkan')).encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *a):
        pass


def google_login(data, cancelled=lambda: False, open_url=webbrowser.open):
    """Buka browser untuk login Google; kembalikan email yang diizinkan. Melempar ValueError bila gagal."""
    g = data.get('google', {})
    if not google_ready(data):
        raise ValueError('Login Gmail belum diatur (Client ID, Client Secret, dan email yang diizinkan).')
    handler = type('Catch', (_Catch,), {'result': None})
    server = http.server.HTTPServer(('127.0.0.1', 0), handler)
    server.timeout = 0.5
    redirect = 'http://127.0.0.1:%d' % server.server_address[1]
    verifier = secrets.token_urlsafe(64)
    challenge = base64.urlsafe_b64encode(hashlib.sha256(verifier.encode()).digest()).rstrip(b'=').decode()
    state = secrets.token_urlsafe(24)
    url = AUTH_URL + '?' + urllib.parse.urlencode({
        'client_id': g['client_id'], 'redirect_uri': redirect, 'response_type': 'code',
        'scope': 'openid email', 'code_challenge': challenge, 'code_challenge_method': 'S256',
        'state': state, 'prompt': 'select_account'})
    try:
        open_url(url)
        deadline = time.time() + GOOGLE_TIMEOUT
        while handler.result is None:
            if cancelled():
                raise ValueError('Login Google dibatalkan.')
            if time.time() > deadline:
                raise ValueError('Login Google tidak selesai dalam 3 menit.')
            server.handle_request()
    finally:
        server.server_close()
    res = handler.result
    if res.get('state') != state:
        raise ValueError('Jawaban Google tidak cocok (state). Coba lagi.')
    if 'code' not in res:
        raise ValueError('Login Google dibatalkan: ' + res.get('error', 'tanpa keterangan'))
    body = urllib.parse.urlencode({'code': res['code'], 'client_id': g['client_id'], 'client_secret': g['client_secret'],
                                   'redirect_uri': redirect, 'grant_type': 'authorization_code',
                                   'code_verifier': verifier}).encode()
    try:
        with urllib.request.urlopen(urllib.request.Request(TOKEN_URL, data=body), timeout=20) as r:
            token = json.load(r)
        id_token = token['id_token']
        # Google sendiri memeriksa tanda tangan id_token.
        with urllib.request.urlopen(TOKENINFO_URL + '?' + urllib.parse.urlencode({'id_token': id_token}), timeout=20) as r:
            info = json.load(r)
    except urllib.error.HTTPError as ex:
        try:
            detail = json.load(ex).get('error_description') or ex.reason
        except Exception:
            detail = ex.reason
        raise ValueError('Google menolak login: %s' % detail)
    except (OSError, KeyError, ValueError) as ex:
        raise ValueError('Tidak dapat menghubungi Google: %s' % ex)
    if info.get('aud') != g['client_id']:
        raise ValueError('Token Google bukan untuk aplikasi ini.')
    if str(info.get('email_verified')).lower() != 'true':
        raise ValueError('Email Google belum terverifikasi.')
    email = str(info.get('email', '')).lower()
    if email not in [e.lower() for e in g.get('allowed', [])]:
        raise ValueError('%s tidak ada di daftar email yang diizinkan.' % email)
    return email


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
    """Layar login. on_success(nama) dipanggil sekali; on_close() bila jendela ditutup tanpa login."""
    w = _window(master, 'Masuk — Dashboard Distributor')
    state = {'done': False, 'tries': 0, 'wait_until': 0.0, 'google': None}
    card = UI.RoundedPanel(w, outer=BG, color=PANEL, radius=18)
    card.pack(fill='both', expand=True, padx=22, pady=22)
    body = tk.Frame(card, bg=PANEL)
    body.pack(fill='both', expand=True, padx=26, pady=24)
    _brand(body, 'Masuk untuk membuka dashboard')
    msg = tk.StringVar(value='')

    def finish(name):
        if state['done']:
            return
        state['done'] = True
        try:
            w.destroy()
        except tk.TclError:
            pass
        on_success(name)

    def closed():
        if not state['done']:
            state['done'] = True
            if state['google']:
                state['google']['cancel'] = True
            w.destroy()
            on_close()
    w.protocol('WM_DELETE_WINDOW', closed)

    # ---- Gmail
    gbtn = None
    if google_ready(data):
        def start_google():
            if state['google']:
                return
            job = {'cancel': False}
            state['google'] = job
            msg.set('Browser dibuka: pilih akun Google Anda, lalu kembali ke sini…')

            def run():
                try:
                    email = google_login(data, cancelled=lambda: job['cancel'])
                    w.after(0, lambda: finish(email))
                except ValueError as ex:
                    def fail(text=str(ex)):
                        state['google'] = None
                        if not state['done']:
                            msg.set(text)
                    try:
                        w.after(0, fail)
                    except tk.TclError:
                        pass
            threading.Thread(target=run, daemon=True).start()
        gbtn = UI.RoundButton(body, 'Masuk dengan Google (Gmail)', start_google, icon='globe', variant='primary', height=40)
        gbtn.pack(fill='x')
        tk.Label(body, text='Hanya email yang diizinkan di Pengaturan > Login.', font=(FONT, 8), fg=MUTED, bg=PANEL).pack(anchor='w', pady=(4, 0))
        sep = tk.Frame(body, bg=PANEL)
        sep.pack(fill='x', pady=14)
        tk.Frame(sep, bg=LINE, height=1).pack(side='left', fill='x', expand=True, pady=8)
        tk.Label(sep, text='  atau nama samaran  ', font=(FONT, 8), fg=MUTED, bg=PANEL).pack(side='left')
        tk.Frame(sep, bg=LINE, height=1).pack(side='left', fill='x', expand=True, pady=8)

    # ---- Nama samaran
    name_v, pass_v = tk.StringVar(value=data.get('last_user', '')), tk.StringVar()
    tk.Label(body, text='NAMA SAMARAN', font=(FONT, 8, 'bold'), fg=MUTED, bg=PANEL).pack(anchor='w')
    e1 = _entry(body, name_v)
    e1.pack(fill='x', ipady=7, pady=(4, 10))
    tk.Label(body, text='KATA SANDI', font=(FONT, 8, 'bold'), fg=MUTED, bg=PANEL).pack(anchor='w')
    e2 = _entry(body, pass_v, show='•')
    e2.pack(fill='x', ipady=7, pady=(4, 12))

    def try_alias(*_):
        now = time.time()
        if now < state['wait_until']:
            msg.set('Terlalu banyak percobaan. Tunggu %d detik.' % (state['wait_until'] - now + 1))
            return
        if not data.get('users'):
            msg.set('Belum ada nama samaran. Masuk dengan Google atau atur di Pengaturan.')
            return
        name = check_user(data, name_v.get(), pass_v.get())
        if name:
            data['last_user'] = name
            try:
                save(data)
            except OSError:
                pass
            finish(name)
            return
        state['tries'] += 1
        pass_v.set('')
        if state['tries'] >= MAX_TRIES:
            state['tries'] = 0
            state['wait_until'] = time.time() + WAIT_SECONDS
            msg.set('Salah %d kali. Tunggu %d detik.' % (MAX_TRIES, WAIT_SECONDS))
        else:
            msg.set('Nama samaran atau kata sandi salah.')
    UI.RoundButton(body, 'Masuk', try_alias, variant='primary' if gbtn is None else 'secondary', height=38).pack(fill='x')
    tk.Label(body, textvariable=msg, font=(FONT, 9), fg=RED, bg=PANEL, wraplength=360, justify='left').pack(anchor='w', pady=(10, 0))
    e2.bind('<Return>', try_alias)
    e1.bind('<Return>', lambda e: e2.focus_set())
    _center(w, 470, 560 if gbtn is not None else 440)
    w.lift()
    w.attributes('-topmost', True)
    w.after(400, lambda: w.attributes('-topmost', False))
    (e2 if name_v.get() else e1).focus_force()
    return w


def setup_window(master, on_done):
    """Pertama kali: buat nama samaran (atau Lewati). on_done(nama_atau_None)."""
    w = _window(master, 'Atur login — Dashboard Distributor')
    card = UI.RoundedPanel(w, outer=BG, color=PANEL, radius=18)
    card.pack(fill='both', expand=True, padx=22, pady=22)
    body = tk.Frame(card, bg=PANEL)
    body.pack(fill='both', expand=True, padx=26, pady=24)
    _brand(body, 'Kunci aplikasi dengan login')
    tk.Label(body, text='Buat nama samaran dan kata sandi. Setiap kali aplikasi dibuka, login diperlukan. '
             'Login Gmail bisa ditambahkan nanti di Pengaturan > Login.', font=(FONT, 9), fg=DIM, bg=PANEL,
             wraplength=380, justify='left').pack(anchor='w', pady=(0, 14))
    vs = [tk.StringVar() for _ in range(3)]
    entries = []
    for cap, v, show in (('NAMA SAMARAN', vs[0], None), ('KATA SANDI (min. 6)', vs[1], '•'), ('ULANGI KATA SANDI', vs[2], '•')):
        tk.Label(body, text=cap, font=(FONT, 8, 'bold'), fg=MUTED, bg=PANEL).pack(anchor='w')
        e = _entry(body, v, show)
        e.pack(fill='x', ipady=7, pady=(4, 10))
        entries.append(e)
    msg = tk.StringVar()
    done = {'v': False}

    def finish(value):
        if done['v']:
            return
        done['v'] = True
        w.destroy()
        on_done(value)

    def create(*_):
        if vs[1].get() != vs[2].get():
            msg.set('Kata sandi tidak sama.')
            return
        data = load() or {'users': [], 'google': {'allowed': []}}
        try:
            name = set_user(data, vs[0].get(), vs[1].get())
        except ValueError as ex:
            msg.set(str(ex))
            return
        data['enabled'] = True
        data['last_user'] = name
        try:
            save(data)
        except OSError as ex:
            msg.set('Gagal menyimpan: %s' % ex)
            return
        finish(name)

    def skip():
        if not messagebox.askyesno('Tanpa login', 'Aplikasi dibuka tanpa login.\nLogin bisa diaktifkan kapan saja di Pengaturan > Login.\n\nLanjut tanpa login?', parent=w):
            return
        try:
            save({'enabled': False, 'users': [], 'google': {'allowed': []}})
        except OSError:
            pass
        finish(None)
    acts = tk.Frame(body, bg=PANEL)
    acts.pack(fill='x', pady=(6, 0))
    UI.RoundButton(acts, 'Simpan & masuk', create, variant='primary', height=38).pack(side='right')
    UI.RoundButton(acts, 'Lewati', skip, variant='ghost', height=38).pack(side='right', padx=8)
    tk.Label(body, textvariable=msg, font=(FONT, 9), fg=RED, bg=PANEL, wraplength=380, justify='left').pack(anchor='w', pady=(10, 0))
    entries[2].bind('<Return>', create)
    w.protocol('WM_DELETE_WINDOW', skip)
    _center(w, 470, 540)
    w.lift()
    entries[0].focus_force()
    return w


def gate(root):
    """Dipanggil saat aplikasi dibuka (root tersembunyi). True = boleh masuk."""
    data = load()
    result = {'ok': None}
    if data is None:
        setup_window(root, lambda name: result.update(ok=True))
    elif not data.get('enabled') or not (data.get('users') or google_ready(data)):
        return True
    else:
        login_window(root, data, lambda name: result.update(ok=True), lambda: result.update(ok=False))
    while result['ok'] is None:
        root.update()
        time.sleep(0.02)
    return result['ok']


def lock(root, on_unlocked=None):
    """Kunci aplikasi yang sedang terbuka: sembunyikan jendela utama sampai login lagi."""
    data = load()
    if not data or not data.get('enabled') or not (data.get('users') or google_ready(data)):
        messagebox.showinfo('Login belum aktif', 'Atur login dulu di Pengaturan > Login.', parent=root)
        return
    root.withdraw()

    def unlocked(name):
        root.deiconify()
        root.lift()
        if on_unlocked:
            on_unlocked(name)
    login_window(root, data, unlocked, lambda: root.after(50, root.destroy))
