"""Data login SoundOn per akun (email + kata sandi) untuk login otomatis.

Kata sandi disimpan terenkripsi di ~/SoundOnAccounts/credentials.json:
- Windows: Windows DPAPI (CryptProtectData, cakupan pengguna Windows ini). Hanya akun Windows
  yang sama di PC yang sama yang bisa membukanya; berkas yang disalin ke PC lain tidak terbaca.
- Sistem lain (hanya untuk uji): kunci acak lokal di ~/SoundOnAccounts/.login_key.
Kata sandi tidak pernah dikirim ke mana pun selain diketik ke formulir login SoundOn di Chrome akun itu,
dan tidak pernah dikirim balik ke tampilan (yang tampil hanya email yang disamarkan).
"""
import base64
import csv
import hashlib
import hmac
import io
import json
import os
import re
import sys
import threading
from datetime import datetime

BASE = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts')
FILE = os.path.join(BASE, 'credentials.json')
KEY_FILE = os.path.join(BASE, '.login_key')
_LOCK = threading.RLock()
_ENTROPY = b'SoundOnAccountManager.login.v1'
EMAIL_RE = re.compile(r'^[^@\s,;|]+@[^@\s,;|]+\.[^@\s,;|]+$')
MAX_FIELD = 254


# ------------------------------------------------------------------ enkripsi
def _dpapi(data, protect):
    import ctypes
    from ctypes import wintypes

    class BLOB(ctypes.Structure):
        _fields_ = [('cbData', wintypes.DWORD), ('pbData', ctypes.POINTER(ctypes.c_char))]

    def mk(b):
        buf = ctypes.create_string_buffer(b, len(b))
        return BLOB(len(b), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), buf

    crypt = ctypes.windll.crypt32
    src, _keep1 = mk(data)
    ent, _keep2 = mk(_ENTROPY)
    out = BLOB()
    fn = crypt.CryptProtectData if protect else crypt.CryptUnprotectData
    # 0x1 = CRYPTPROTECT_UI_FORBIDDEN (jangan pernah memunculkan dialog Windows)
    if not fn(ctypes.byref(src), None, ctypes.byref(ent), None, None, 0x1, ctypes.byref(out)):
        raise OSError('Windows menolak membuka data login (DPAPI).')
    try:
        return ctypes.string_at(out.pbData, out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(out.pbData)


def _local_key():
    if os.path.exists(KEY_FILE):
        with open(KEY_FILE, 'rb') as f:
            key = f.read()
        if len(key) == 32:
            return key
    os.makedirs(BASE, exist_ok=True)
    key = os.urandom(32)
    fd = os.open(KEY_FILE, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, 'wb') as f:
        f.write(key)
    return key


def _stream(key, nonce, n):
    out = b''
    i = 0
    while len(out) < n:
        out += hashlib.sha256(key + nonce + i.to_bytes(4, 'big')).digest()
        i += 1
    return out[:n]


def _scheme():
    return 'dpapi' if sys.platform.startswith('win') else 'local'


def _encrypt(text):
    raw = text.encode('utf-8')
    if _scheme() == 'dpapi':
        return 'dpapi', base64.b64encode(_dpapi(raw, True)).decode('ascii')
    key = _local_key()
    nonce = os.urandom(16)
    ct = bytes(a ^ b for a, b in zip(raw, _stream(key, nonce, len(raw))))
    tag = hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]
    return 'local', base64.b64encode(nonce + tag + ct).decode('ascii')


def _decrypt(scheme, blob):
    data = base64.b64decode(blob)
    if scheme == 'dpapi':
        if not sys.platform.startswith('win'):
            raise OSError('Data login dibuat di Windows; tidak bisa dibuka di sistem ini.')
        return _dpapi(data, False).decode('utf-8')
    if scheme == 'local':
        key = _local_key()
        nonce, tag, ct = data[:16], data[16:32], data[32:]
        if not hmac.compare_digest(tag, hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]):
            raise OSError('Data login rusak atau kuncinya berubah.')
        return bytes(a ^ b for a, b in zip(ct, _stream(key, nonce, len(ct)))).decode('utf-8')
    raise OSError('Jenis enkripsi tidak dikenal.')


# ------------------------------------------------------------------ berkas
def _load():
    try:
        with open(FILE, encoding='utf-8') as f:
            data = json.load(f)
    except FileNotFoundError:
        return {'version': 1, 'items': {}}
    except (OSError, ValueError):
        raise OSError('Berkas data login tidak bisa dibaca.')
    if not isinstance(data, dict) or not isinstance(data.get('items'), dict):
        return {'version': 1, 'items': {}}
    return data


def _save(data):
    os.makedirs(BASE, exist_ok=True)
    tmp = FILE + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    for i in range(5):
        try:
            os.replace(tmp, FILE)
            return
        except PermissionError:          # Windows: berkas sedang dibaca proses lain
            if i == 4:
                raise
            threading.Event().wait(0.2)


def _now():
    return datetime.now().strftime('%Y-%m-%d %H:%M')


def mask_email(email):
    email = str(email or '')
    if '@' not in email:
        return ''
    name, dom = email.split('@', 1)
    keep = name[:2] if len(name) > 3 else name[:1]
    return keep + '•' * max(2, min(6, len(name) - len(keep))) + '@' + dom


def has(account_id):
    with _LOCK:
        try:
            return str(account_id) in _load()['items']
        except OSError:
            return False


def get(account_id):
    """(email, kata sandi) atau None. Hanya dipakai saat mengisi formulir login."""
    with _LOCK:
        try:
            item = _load()['items'].get(str(account_id))
        except OSError:
            return None
        if not isinstance(item, dict) or not item.get('email') or not item.get('secret'):
            return None
        try:
            return item['email'], _decrypt(item.get('scheme', ''), item['secret'])
        except (OSError, ValueError, UnicodeDecodeError):
            return None


def check_fields(email, password):
    email = (email or '').strip()
    if not EMAIL_RE.match(email) or len(email) > MAX_FIELD:
        raise ValueError('Email tidak valid: %s' % (email[:60] or '(kosong)'))
    if not password or len(password) > MAX_FIELD or '\n' in password or '\r' in password:
        raise ValueError('Kata sandi kosong atau tidak valid.')
    return email


def set_login(account_id, email, password):
    email = check_fields(email, password)
    scheme, blob = _encrypt(password)
    with _LOCK:
        data = _load()
        old = data['items'].get(str(account_id)) or {}
        data['items'][str(account_id)] = {'email': email, 'scheme': scheme, 'secret': blob, 'updated': _now(),
                                          'last': old.get('last') if old.get('email') == email else None}
        _save(data)


def set_many(rows):
    """rows: [(account_id, email, password)] — disimpan sekaligus."""
    prepared = []
    for aid, email, pw in rows:
        email = check_fields(email, pw)
        scheme, blob = _encrypt(pw)
        prepared.append((str(aid), email, scheme, blob))
    with _LOCK:
        data = _load()
        for aid, email, scheme, blob in prepared:
            old = data['items'].get(aid) or {}
            data['items'][aid] = {'email': email, 'scheme': scheme, 'secret': blob, 'updated': _now(),
                                  'last': old.get('last') if old.get('email') == email else None}
        _save(data)
    return len(prepared)


def remove(account_id):
    with _LOCK:
        data = _load()
        if data['items'].pop(str(account_id), None) is None:
            return False
        _save(data)
        return True


def record_result(account_id, ok, message):
    with _LOCK:
        try:
            data = _load()
        except OSError:
            return
        item = data['items'].get(str(account_id))
        if not isinstance(item, dict):
            return
        item['last'] = {'ok': bool(ok), 'msg': str(message or '')[:200], 'at': _now()}
        try:
            _save(data)
        except OSError:
            pass


def summary():
    """{account_id: {email (disamarkan), updated, last}} — tanpa kata sandi."""
    with _LOCK:
        try:
            items = _load()['items']
        except OSError:
            return {}
    out = {}
    for aid, item in items.items():
        if isinstance(item, dict) and item.get('email'):
            out[aid] = {'email': mask_email(item['email']), 'updated': item.get('updated', ''),
                        'last': item.get('last') if isinstance(item.get('last'), dict) else None}
    return out


def email_of(account_id):
    with _LOCK:
        try:
            item = _load()['items'].get(str(account_id)) or {}
        except OSError:
            return ''
    return item.get('email', '') if isinstance(item, dict) else ''


# ------------------------------------------------------------------ impor daftar
_HEADER_WORDS = ('email', 'e-mail', 'sandi', 'password', 'pass', 'akun', 'account', 'nama', 'name', 'id')


def _norm(text):
    return re.sub(r'[^0-9a-z]+', '', str(text or '').lower())


def _split_line(line):
    for delim in ('\t', ';', '|', ','):
        if delim in line:
            try:
                cells = next(csv.reader(io.StringIO(line), delimiter=delim, skipinitialspace=True))
            except (csv.Error, StopIteration):
                cells = line.split(delim)
            return [c.strip() for c in cells]
    tokens = line.split()
    # email:sandi dalam satu potongan
    if len(tokens) == 1 and '@' in tokens[0] and ':' in tokens[0].split('@', 1)[1]:
        dom_and_pw = tokens[0].split('@', 1)
        dom, pw = dom_and_pw[1].split(':', 1)
        return [dom_and_pw[0] + '@' + dom, pw]
    for i, tok in enumerate(tokens):
        if EMAIL_RE.match(tok):
            before = ' '.join(tokens[:i])
            after = tokens[i + 1:]
            if len(after) >= 1:
                return ([before] if before else []) + [tok, after[0]] + ([' '.join(after[1:])] if after[1:] else [])
            return ([before] if before else []) + [tok]
    return tokens


def match_account(key, accounts, strict=False):
    """Cocokkan nama/ID/Account_N ke akun. Mengembalikan (akun, catatan) atau (None, alasan).
    strict=True: hanya nama persis (huruf besar/kecil & spasi diabaikan) atau ID; tanpa cocok sebagian."""
    key = (key or '').strip()
    if not key:
        return None, 'nama akun kosong'
    m = re.fullmatch(r'(?:account[_\s-]*)?#?(\d+)', key, re.I)
    if m:
        hit = [a for a in accounts if str(a.get('id')) == m.group(1)]
        if hit:
            return hit[0], ''
    low = key.lower()
    hit = [a for a in accounts if str(a.get('name', '')).strip().lower() == low]
    if len(hit) == 1:
        return hit[0], ''
    if len(hit) > 1:
        return None, 'nama "%s" dipakai %d akun; pakai ID akun' % (key, len(hit))
    nk = _norm(key)
    hit = [a for a in accounts if _norm(a.get('name')) == nk] if nk else []
    if len(hit) == 1:
        return hit[0], ''
    if len(nk) >= 4 and not strict:
        hit = [a for a in accounts if nk in _norm(a.get('name'))]
        if len(hit) == 1:
            return hit[0], 'cocok sebagian'
        if len(hit) > 1:
            return None, '"%s" cocok dengan %d akun; tulis nama lengkap' % (key, len(hit))
    return None, 'akun "%s" tidak ditemukan' % key[:60]


def parse_import(text, accounts):
    """Baca daftar tempel (Excel/CSV/teks). Setiap baris: nama akun (atau ID / Account_N), email, kata sandi.
    Juga menerima "email, sandi" (akun dicocokkan dari email yang sudah tersimpan, atau dipilih manual).
    Mengembalikan [{line, key, email, password, account_id, account_name, note, problem}]."""
    rows = []
    known = {}
    try:
        with _LOCK:
            for aid, item in _load()['items'].items():
                if isinstance(item, dict) and item.get('email'):
                    known.setdefault(item['email'].lower(), []).append(aid)
    except OSError:
        pass
    by_id = {str(a.get('id')): a for a in accounts}
    lines = str(text or '').replace('\r\n', '\n').replace('\r', '\n').split('\n')
    if len(lines) > 2000:
        raise ValueError('Daftar terlalu panjang (maksimal 2000 baris).')
    first = True
    for n, line in enumerate(lines, 1):
        if not line.strip():
            continue
        cells = [c for c in _split_line(line.strip())]
        idx = next((i for i, c in enumerate(cells) if EMAIL_RE.match(c)), None)
        was_first, first = first, False
        if idx is None:
            words = set(re.findall(r'[a-z-]+', line.lower()))
            if was_first and '@' not in line and words & set(_HEADER_WORDS):
                continue                       # baris judul kolom
            rows.append({'line': n, 'key': line.strip()[:60], 'email': '', 'password': '', 'account_id': None,
                         'account_name': '', 'note': '', 'problem': 'email tidak ditemukan di baris ini'})
            continue
        email = cells[idx]
        pw = cells[idx + 1] if idx + 1 < len(cells) else ''
        key = ' '.join(c for c in cells[:idx] if c) or ' '.join(c for c in cells[idx + 2:] if c)
        row = {'line': n, 'key': key[:80], 'email': email, 'password': pw, 'account_id': None,
               'account_name': '', 'note': '', 'problem': ''}
        if not pw:
            row['problem'] = 'kata sandi kosong'
        elif len(pw) > MAX_FIELD:
            row['problem'] = 'kata sandi terlalu panjang'
        if key:
            acc, why = match_account(key, accounts)
        else:
            ids = [i for i in known.get(email.lower(), []) if i in by_id]
            acc, why = (by_id[ids[0]], 'dari email tersimpan') if len(ids) == 1 else (None, 'pilih akunnya')
        if acc is not None:
            row['account_id'] = str(acc.get('id'))
            row['account_name'] = acc.get('name', '')
            row['note'] = why
        elif not row['problem']:
            row['problem'] = why
        rows.append(row)
    seen = {}
    for r in rows:
        if r['account_id'] and not r['problem']:
            seen.setdefault(r['account_id'], []).append(r)
    for aid, group in seen.items():
        if len(group) > 1:
            for r in group[:-1]:
                r['problem'] = r['problem'] or 'akun ini muncul lagi di baris %d (yang terakhir dipakai)' % group[-1]['line']
    return rows


def plan_import(text, accounts):
    """Rencana "tambah & login": setiap baris (nama akun, email, kata sandi) menjadi satu akun.
    Nama yang sudah ada (persis) -> data loginnya diganti; nama baru -> akun baru dibuat.
    Mengembalikan [{line, name, email, password, account_id (None = akun baru), problem}];
    bila nama yang sama muncul lagi, baris terakhir yang dipakai (baris sebelumnya diberi problem)."""
    rows = []
    for r in parse_import(text, []):          # baca kolom saja; pencocokan dilakukan di bawah
        name = ' '.join((r['key'] or '').split())
        if not name and r['email']:
            name = r['email'].split('@', 1)[0]
        row = {'line': r['line'], 'name': name[:80], 'email': r['email'], 'password': r['password'],
               'account_id': None, 'problem': r['problem'] if r['problem'] in (
                   'kata sandi kosong', 'kata sandi terlalu panjang', 'email tidak ditemukan di baris ini') else ''}
        if not row['problem'] and len(name) > 80:
            row['problem'] = 'nama akun terlalu panjang (maks. 80 huruf)'
        if not row['problem']:
            acc, why = match_account(name, accounts, strict=True)
            if acc is not None:
                row['account_id'] = str(acc.get('id'))
                row['name'] = acc.get('name', name)
            elif 'dipakai' in why:
                row['problem'] = why
        rows.append(row)
    last = {}
    for r in rows:
        if not r['problem']:
            last[r['account_id'] or 'new:' + r['name'].lower()] = r['line']
    for r in rows:
        k = r['account_id'] or 'new:' + r['name'].lower()
        if not r['problem'] and last.get(k) != r['line']:
            r['problem'] = 'nama ini muncul lagi di baris %d (yang terakhir dipakai)' % last[k]
    return rows
