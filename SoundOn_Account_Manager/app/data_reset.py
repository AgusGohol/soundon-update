"""Hapus data dashboard (4.45.0).

Dua pilihan:
- 'angka' : semua akun, nama, kategori, dan data login tetap; angka hasil sinkron (streams, saldo,
            royalti, lagu, notifikasi, transaksi, riwayat sinkron) dikosongkan menjadi 0.
- 'semua' : semua akun dihapus beserta data login, profil Chrome tiap akun, pemilik, inventaris HP,
            antrean unggah, riwayat sinkron, rekaman diagnostik, dan cadangan lama.

Sebelum menghapus, file data kecil (bukan kata sandi, bukan profil Chrome) disalin sekali ke
SoundOnAccounts/arsip_reset_<waktu>/ agar bisa dipulihkan bila terhapus tanpa sengaja. Arsip lama
dari reset sebelumnya dihapus. Pengaturan aplikasi, kata sandi aplikasi, dan profil tampilan baru
(WebUI_Profile) tidak disentuh.
"""
import glob
import json
import os
import shutil
import stat
from datetime import datetime

import disk_cleanup as DC

MARKER = '.reset_marker'
ARCHIVE_GLOB = 'arsip_reset_*'
DATA_FILES = ('accounts.json', 'owners.json', 'phone_inventory.json', 'categories.json', 'upload_queue.json')
# Kolom akun yang dipertahankan pada pilihan 'angka' (identitas & isian manual).
KEEP_FIELDS = ('id', 'name', 'category', 'category_auto', 'distributor', 'phone_count', 'upload_artist', 'enabled', 'count_note')
ARTIST_KEEP = ('id', 'name', 'owner')


def zero_account(a):
    """Akun yang sama dengan semua angka hasil sinkron dikosongkan."""
    out = {k: a[k] for k in KEEP_FIELDS if k in a}
    out.update({'artist_count': 0, 'song_count': 0, 'records': [], 'balance': 0, 'balance_updated': '',
                'currency': a.get('currency') or 'IDR'})
    artists = [{k: x[k] for k in ARTIST_KEEP if k in x} for x in a.get('artists') or [] if isinstance(x, dict)]
    artists = [x for x in artists if x.get('owner')]        # simpan pemilik yang sudah diatur
    if artists:
        out['artists'] = artists
    return out


def _profile_dirs(base):
    return sorted(p for p in glob.glob(os.path.join(base, 'Account_*')) if os.path.isdir(p))


def _junk(base, mode):
    """File/folder yang dihapus (selain data JSON yang ditulis ulang)."""
    items = [os.path.join(base, 'sync_log.txt'), os.path.join(base, 'diagnostics')]
    if mode == 'semua':
        items += [os.path.join(base, 'backups'), os.path.join(base, 'accounts.json.tmp'),
                  os.path.join(base, 'credentials.json'), os.path.join(base, '.login_key')]
        items += glob.glob(os.path.join(base, 'accounts.json.*.bak'))
        items += _profile_dirs(base)
    return [p for p in items if os.path.exists(p)]


def size(path):
    """Ukuran file/folder (os.scandir: jauh lebih cepat dari os.walk + getsize di Windows)."""
    try:
        if not os.path.isdir(path) or os.path.islink(path):
            return os.path.getsize(path)
    except OSError:
        return 0
    total, stack = 0, [path]
    while stack:
        try:
            with os.scandir(stack.pop()) as it:
                for e in it:
                    try:
                        if e.is_dir(follow_symlinks=False):
                            stack.append(e.path)
                        else:
                            total += e.stat(follow_symlinks=False).st_size
                    except OSError:
                        pass
        except OSError:
            pass
    return total


def preview(base, accounts):
    """Ringkasan cepat untuk jendela konfirmasi (tanpa menghitung ukuran folder)."""
    profiles = _profile_dirs(base)
    return {'accounts': len(accounts), 'profiles': len(profiles),
            'chrome_running': sum(1 for p in profiles if DC._chrome_running(p))}


def sizes(base):
    """Ukuran folder dan perkiraan ruang yang dibebaskan tiap pilihan (bisa lama untuk banyak profil)."""
    angka = sum(size(p) for p in _junk(base, 'angka'))
    semua = angka + sum(size(p) for p in _junk(base, 'semua') if p not in _junk(base, 'angka'))
    return {'total': size(base) if os.path.isdir(base) else 0, 'free_angka': angka, 'free_semua': semua}


def _rm(path):
    """Hapus file/folder; file read-only (umum di profil Chrome Windows) dibuka dulu lalu dicoba lagi."""
    def onerror(func, p, _exc):
        try:
            os.chmod(p, stat.S_IWRITE)
            func(p)
        except OSError:
            pass
    if os.path.isdir(path) and not os.path.islink(path):
        import sys
        if sys.version_info >= (3, 12):
            shutil.rmtree(path, onexc=onerror)
        else:
            shutil.rmtree(path, onerror=onerror)
    else:
        try:
            os.remove(path)
        except OSError:
            try:
                os.chmod(path, stat.S_IWRITE)
                os.remove(path)
            except OSError:
                pass


def archive(base):
    """Salin file data kecil ke arsip_reset_<waktu>/; hapus arsip reset yang lebih lama."""
    stamp = datetime.now().strftime('%Y%m%d-%H%M%S')
    target = os.path.join(base, 'arsip_reset_' + stamp)
    os.makedirs(target, exist_ok=True)
    for name in DATA_FILES:
        src = os.path.join(base, name)
        if os.path.isfile(src):
            shutil.copy2(src, os.path.join(target, name))
    for old in glob.glob(os.path.join(base, ARCHIVE_GLOB)):
        if os.path.realpath(old) != os.path.realpath(target) and os.path.isdir(old):
            shutil.rmtree(old, ignore_errors=True)
    return target


def remove_files(base, mode):
    """Hapus file/folder sisa. Mengembalikan (byte dibebaskan, profil Chrome yang dilewati)."""
    freed, skipped = 0, 0
    for p in _junk(base, mode):
        if os.path.basename(p).startswith('Account_') and DC._chrome_running(p):
            skipped += 1
            continue
        n = size(p)
        _rm(p)
        freed += n - (size(p) if os.path.exists(p) else 0)
    return freed, skipped


def set_marker(base):
    try:
        with open(os.path.join(base, MARKER), 'w', encoding='utf-8') as f:
            json.dump({'at': datetime.now().isoformat(timespec='seconds')}, f)
    except OSError:
        pass


def has_marker(base):
    return os.path.isfile(os.path.join(base, MARKER))


def clear_marker(base):
    try:
        os.remove(os.path.join(base, MARKER))
    except OSError:
        pass
