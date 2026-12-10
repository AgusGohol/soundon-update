"""Penyimpanan accounts.json yang aman (4.38.1).

Masalah lama: bila accounts.json gagal dibaca saat aplikasi dibuka (dikunci sesaat oleh Windows,
antivirus, atau proses lain), aplikasi menganggap daftarnya kosong; simpanan berikutnya lalu
menimpa file asli dengan daftar kosong.

Sekarang:
- load() mencoba ulang beberapa kali dan MELAPORKAN kegagalan (tidak diam-diam menjadi kosong);
- write() mencadangkan file lama sekali sehari ke SoundOnAccounts/backups (simpan 30 terakhir),
  menyalin file lama ke *.before-empty-*.bak sebelum menimpa data berisi dengan daftar kosong,
  dan mencoba ulang os.replace bila file sedang dibuka proses lain (Windows);
- find_backups() mencari cadangan yang bisa dipulihkan bila daftar akun kosong.
"""
import glob
import json
import os
import re
import shutil
import time
from datetime import datetime

KEEP_DAILY = 30


def _parse(path):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    if isinstance(data, dict) and isinstance(data.get('accounts'), list):   # file "Cadangkan data akun"
        data = data['accounts']
    if not isinstance(data, list):
        raise ValueError('isi file bukan daftar akun')
    return [a for a in data if isinstance(a, dict)]


def load(path, tries=12, wait=0.4):
    """(daftar_akun, pesan_galat). File tidak ada = ([], None). Gagal dibaca = ([], 'alasan')."""
    if not os.path.exists(path):
        return [], None
    last = None
    for i in range(tries):
        try:
            return _parse(path), None
        except (OSError, ValueError) as exc:
            last = exc
            time.sleep(wait)
    return [], '%s: %s' % (type(last).__name__, last)


def count_in(path):
    try:
        return len(_parse(path))
    except (OSError, ValueError):
        return 0


def _daily_backup(path, base):
    if not os.path.isfile(path) or os.path.getsize(path) < 3:
        return
    folder = os.path.join(base, 'backups')
    target = os.path.join(folder, 'accounts_%s.json' % datetime.now().strftime('%Y%m%d'))
    if os.path.exists(target):
        return
    try:
        os.makedirs(folder, exist_ok=True)
        if count_in(path) == 0:
            return                      # jangan simpan cadangan kosong
        shutil.copy2(path, target)
        old = sorted(glob.glob(os.path.join(folder, 'accounts_*.json')))
        for p in old[:-KEEP_DAILY]:
            try:
                os.remove(p)
            except OSError:
                pass
    except OSError:
        pass


def write(path, accounts, base):
    """Tulis daftar akun secara atomik. Tidak pernah membuang data lama tanpa salinan."""
    _daily_backup(path, base)
    if os.path.isfile(path):
        stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        try:
            if not accounts and count_in(path) > 0:
                shutil.copy2(path, path + '.before-empty-' + stamp + '.bak')
            elif os.path.getsize(path) > 2:
                try:
                    _parse(path)
                except ValueError:          # isi lama tidak terbaca: simpan apa adanya sebelum ditimpa
                    shutil.copy2(path, path + '.unreadable-' + stamp + '.bak')
        except OSError:
            pass
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(accounts, f, indent=2, ensure_ascii=False)
    for i in range(25):                 # Windows: tujuan sedang dibaca proses lain -> coba lagi
        try:
            os.replace(tmp, path)
            return
        except PermissionError:
            if i == 24:
                raise
            time.sleep(0.2)


def find_backups(base, min_accounts=1):
    """[(path, waktu_ubah, jumlah_akun)] terbaru dulu, hanya yang berisi akun."""
    pats = [os.path.join(base, 'accounts.json.tmp'), os.path.join(base, 'accounts.json.*.bak'),
            os.path.join(base, 'backups', 'accounts_*.json')]
    home = os.path.expanduser('~')
    for sub in ('Desktop', 'Documents', 'Downloads', os.path.join('OneDrive', 'Desktop'),
                os.path.join('OneDrive', 'Documents')):
        pats.append(os.path.join(home, sub, 'soundon_accounts_backup_*.json'))
    seen, out = set(), []
    for pat in pats:
        for p in glob.glob(pat):
            rp = os.path.realpath(p)
            if rp in seen:
                continue
            seen.add(rp)
            n = count_in(p)
            if n >= min_accounts:
                try:
                    out.append((p, os.path.getmtime(p), n))
                except OSError:
                    pass
    out.sort(key=lambda x: x[1], reverse=True)
    return out


_SYNC_LINE = re.compile(r'^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}\s+\[(?:OK|LOGIN|LEWATI|GAGAL)\] (.*) \(#([^)]+)\): ')


def rebuild_from_traces(base):
    """Bangun ulang daftar akun minimal bila accounts.json rusak dan tidak ada cadangan.
    ID diambil dari folder profil Chrome Account_<id> (login SoundOn tetap ada di sana),
    nama dari sync_log.txt ("[OK] nama (#id): ..."). Statistik terisi lagi saat Sinkron."""
    ids = set()
    for p in glob.glob(os.path.join(base, 'Account_*')):
        m = re.match(r'^Account_(\d+)$', os.path.basename(p))
        if m and os.path.isdir(p):
            ids.add(int(m.group(1)))
    names = {}
    try:
        with open(os.path.join(base, 'sync_log.txt'), encoding='utf-8', errors='replace') as f:
            for line in f:
                m = _SYNC_LINE.match(line)
                if m:
                    names[m.group(2).strip()] = m.group(1).strip()      # baris terakhir = nama terbaru
    except OSError:
        pass
    for k in names:
        if k.isdigit():
            ids.add(int(k))
    out = []
    for i in sorted(ids):
        out.append({'id': i, 'name': names.get(str(i)) or 'Akun %d' % i, 'category': 'Belum dikategorikan',
                    'phone_count': 0, 'artist_count': 0, 'song_count': 0, 'records': [], 'balance': 0,
                    'balance_updated': '', 'currency': 'IDR', 'distributor': 'SoundOn'})
    return out, sum(1 for i in ids if str(i) in names)


def restore(path, backup_path, base):
    """Pulihkan accounts.json dari cadangan; file saat ini disimpan dulu sebagai *.before-restore-*.bak."""
    data = _parse(backup_path)
    if os.path.isfile(path):
        stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        shutil.copy2(path, path + '.before-restore-' + stamp + '.bak')
    write(path, data, base)
    return data
