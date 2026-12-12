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
from datetime import datetime

import disk_cleanup as DC

MARKER = '.reset_marker'
ARCHIVE_GLOB = 'arsip_reset_*'
DATA_FILES = ('accounts.json', 'owners.json', 'phone_inventory.json', 'categories.json', 'upload_queue.json')
# Kolom akun yang dipertahankan pada pilihan 'angka' (identitas & isian manual).
KEEP_FIELDS = ('id', 'name', 'category', 'distributor', 'phone_count', 'upload_artist', 'enabled', 'count_note')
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


def preview(base, accounts):
    """Ringkasan untuk jendela konfirmasi (tanpa menghapus apa pun)."""
    profiles = _profile_dirs(base)
    running = sum(1 for p in profiles if DC._chrome_running(p))
    return {
        'accounts': len(accounts),
        'total': DC._size(base) if os.path.isdir(base) else 0,
        'free_angka': sum(DC._size(p) for p in _junk(base, 'angka')),
        'free_semua': sum(DC._size(p) for p in _junk(base, 'semua')),
        'profiles': len(profiles),
        'chrome_running': running,
    }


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
        freed += DC._remove(p)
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
