"""Susunan folder aplikasi (4.3.0):

    <folder aplikasi>/
        run_app.bat        <- satu-satunya yang perlu diklik
        app/               <- semua file program, docs, tools, soundon.license, update_config.json

Paket pembaruan (ZIP) tetap datar seperti dulu agar updater versi lama bisa memasangnya. Saat versi ini
pertama kali jalan dari susunan lama (file program langsung di folder aplikasi), file program disalin ke
app/, run_app.bat ditulis ulang, lalu aplikasi dibuka ulang dari app/. Sisa file lama di folder atas
dihapus saat aplikasi berjalan dari app/ (hanya yang salinannya sudah ada di app/).
Folder data ~/SoundOnAccounts tidak pernah disentuh.
"""
import os
import shutil
import subprocess
import sys
import time

APP_SUBDIR = 'app'
LAUNCHER = 'run_app.bat'
# Milik pengguna/perangkat: salinan di folder atas selalu dipindah ke app/ (mis. izin baru dari Master).
USER_FILES = ('soundon.license', 'update_config.json')
# Folder & file lama yang dipindahkan ke app/. Selain ini, semua *.py dan *.bat (kecuali run_app.bat).
KNOWN = {'docs', 'tools', 'README.txt'} | set(USER_FILES)
SKIP = {'__pycache__', 'dist', '.git'}

# Harus lebih pendek dari 534 byte: cmd yang masih menjalankan run_app.bat lama (mode cadangan tanpa
# pythonw) melanjutkan membaca dari posisi itu; file yang lebih pendek berarti cmd langsung selesai.
LAUNCHER_TEXT = (
    '@echo off\r\n'
    'cd /d "%~dp0app"\r\n'
    'where pyw >nul 2>nul\r\n'
    'if %errorlevel%==0 (start "" pyw -3 soundon_dashboard.py & exit /b)\r\n'
    'where pythonw >nul 2>nul\r\n'
    'if %errorlevel%==0 (start "" pythonw soundon_dashboard.py & exit /b)\r\n'
    'where py >nul 2>nul\r\n'
    'if %errorlevel%==0 (py -3 soundon_dashboard.py) else (python soundon_dashboard.py)\r\n'
    'if %errorlevel%==75 exit\r\n'
    'pause\r\n'
)


def _log(text):
    try:
        base = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts')
        os.makedirs(base, exist_ok=True)
        with open(os.path.join(base, 'update_log.txt'), 'a', encoding='utf-8') as f:
            f.write(time.strftime('%Y-%m-%d %H:%M:%S') + '  [folder] ' + text + '\n')
    except OSError:
        pass


def _legacy_entries(top):
    """Isi folder lama yang termasuk program (bukan file pribadi lain yang kebetulan ada di sana)."""
    out = []
    for name in sorted(os.listdir(top)):
        p = os.path.join(top, name)
        if name in SKIP or name == APP_SUBDIR or name.lower() == LAUNCHER:
            continue
        low = name.lower()
        if name in KNOWN or (os.path.isfile(p) and (low.endswith('.py') or low.endswith('.bat'))):
            out.append(name)
    return out


def launcher_path(app_dir):
    """run_app.bat di folder atas (susunan baru) atau di folder program (susunan lama)."""
    up = os.path.join(os.path.dirname(os.path.abspath(app_dir)), LAUNCHER)
    return up if is_app_dir(app_dir) else os.path.join(app_dir, LAUNCHER)


def is_app_dir(app_dir):
    return os.path.basename(os.path.abspath(app_dir)).lower() == APP_SUBDIR


def _write_launcher(path):
    try:
        with open(path, 'rb') as f:
            if f.read() == LAUNCHER_TEXT.encode('ascii'):
                return
    except OSError:
        pass
    tmp = path + '.tmp'
    with open(tmp, 'wb') as f:
        f.write(LAUNCHER_TEXT.encode('ascii'))
    os.replace(tmp, path)


def _relaunch(app_dir):
    script = os.path.join(app_dir, 'soundon_dashboard.py')
    exe = sys.executable
    pyw = os.path.join(os.path.dirname(exe), 'pythonw.exe')
    flags = 0
    if os.name == 'nt':
        if os.path.exists(pyw):
            exe = pyw
        flags = getattr(subprocess, 'DETACHED_PROCESS', 0) | getattr(subprocess, 'CREATE_NEW_PROCESS_GROUP', 0)
    subprocess.Popen([exe, script], cwd=app_dir, creationflags=flags, close_fds=True)


def migrate(top):
    """Susunan lama -> app/. True bila aplikasi sudah dibuka ulang dari app/ (proses ini harus keluar)."""
    dest = os.path.join(top, APP_SUBDIR)
    names = _legacy_entries(top)
    try:
        os.makedirs(dest, exist_ok=True)
        for name in names:
            src, dst = os.path.join(top, name), os.path.join(dest, name)
            if os.path.isdir(src):
                shutil.copytree(src, dst, dirs_exist_ok=True,
                                ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            else:
                shutil.copy2(src, dst)
        if not os.path.isfile(os.path.join(dest, 'soundon_dashboard.py')):
            raise OSError('soundon_dashboard.py tidak tersalin')
        if os.name == 'nt' or os.path.exists(os.path.join(top, LAUNCHER)):
            _write_launcher(os.path.join(top, LAUNCHER))
        _relaunch(dest)
    except Exception as exc:  # gagal = tetap jalan dari susunan lama, coba lagi lain kali
        _log('Pindah ke folder app gagal, aplikasi tetap dibuka dari folder lama: %s' % exc)
        return False
    _log('Program dipindah ke %s (%d item).' % (dest, len(names)))
    return True


def tidy(app_dir):
    """Dipanggil saat berjalan dari app/: rapikan folder atas."""
    top = os.path.dirname(os.path.abspath(app_dir))
    if not os.path.isfile(os.path.join(top, LAUNCHER)):
        return  # bukan susunan aplikasi ini (mis. folder pengembangan lain): jangan sentuh
    try:
        _write_launcher(os.path.join(top, LAUNCHER))
    except OSError:
        pass
    for name in USER_FILES:  # izin/konfigurasi yang ditaruh di folder atas -> app/
        src = os.path.join(top, name)
        if os.path.isfile(src):
            try:
                os.replace(src, os.path.join(app_dir, name))
            except OSError:
                pass
    for name in _legacy_entries(top) + ['__pycache__']:
        src = os.path.join(top, name)
        if not os.path.exists(src) or (name != '__pycache__' and not os.path.exists(os.path.join(app_dir, name))):
            continue
        try:
            if os.path.isdir(src):
                shutil.rmtree(src)
            else:
                os.remove(src)
        except OSError:
            pass  # masih dipakai; dicoba lagi saat dibuka berikutnya


def ensure(app_dir):
    """Panggil paling awal. True = proses ini harus keluar (aplikasi sudah dibuka ulang dari app/)."""
    if os.environ.get('SOUNDON_NO_FOLDER_MOVE'):
        return False
    if is_app_dir(app_dir):
        tidy(app_dir)
        return False
    return migrate(os.path.abspath(app_dir))
