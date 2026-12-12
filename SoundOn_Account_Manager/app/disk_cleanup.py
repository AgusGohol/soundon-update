"""Bersihkan ruang disk di folder SoundOnAccounts (4.38.2).

HANYA menghapus hal yang aman dan dibuat ulang otomatis:
- cache Chrome di profil akun (Account_*) dan WebUI_Profile: Cache, Code Cache, GPUCache, dsb.
  Login/cookie SoundOn TIDAK disentuh (ada di Cookies, Local Storage, Login Data);
- rekaman diagnostik lama (diagnostics/endpoints_*): disisakan 1 terbaru per akun;
- cadangan pembaruan aplikasi lama (update_backups): disisakan 3 terbaru.
File data (accounts.json, *.bak, backups/, kategori, pemilik, inventaris) tidak pernah disentuh.
"""
import glob
import os
import re
import shutil

PROFILE_CACHE_DIRS = ('Cache', 'Code Cache', 'GPUCache', 'DawnCache', 'DawnGraphiteCache', 'DawnWebGPUCache',
                      os.path.join('Service Worker', 'CacheStorage'), os.path.join('Service Worker', 'ScriptCache'))
ROOT_CACHE_DIRS = ('GrShaderCache', 'ShaderCache', 'GraphiteDawnCache', 'component_crx_cache',
                   # Data komponen Chrome (model, daftar keamanan, kamus, dll.). Tidak berisi login;
                   # dengan LEAN_CHROME_FLAGS Chrome tidak mengunduhnya lagi.
                   'optimization_guide_model_store', 'OptimizationHints', 'OnDeviceHeadSuggestModel',
                   'Safe Browsing', 'Crowd Deny', 'MEIPreload', 'hyphen-data', 'ZxcvbnData', 'SSLErrorAssistant',
                   'FileTypePolicies', 'OriginTrials', 'Subresource Filter', 'TrustTokenKeyCommitments',
                   'WidevineCdm', 'segmentation_platform', 'screen_ai', 'BrowserMetrics', 'Crashpad',
                   'ClientSidePhishing', 'CertificateRevocation', 'PKIMetadata', 'FirstPartySetsPreloaded',
                   'AutofillStates', 'CookieReadinessList', 'extensions_crx_cache', 'RecoveryImproved',
                   'TpcdMetadata', 'PrivacySandboxAttestationsPreloaded', 'ProbabilisticRevealTokenRegistry',
                   'commerce_heuristics', 'AmountExtractionHeuristicRegexes', 'Webstore Downloads')
# Isi profil yang aman dihapus (bukan cookie / Local Storage / IndexedDB tempat login disimpan).
PROFILE_EXTRA_DIRS = ('optimization_guide_hint_cache_store', 'optimization_guide_model_metadata_store',
                      'Download Service', 'Feature Engagement Tracker', 'shared_proto_db', 'Safe Browsing Network',
                      'BudgetDatabase', 'Site Characteristics Database', 'heavy_ad_intervention_opt_out.db')
PROFILE_EXTRA_FILES = ('History', 'History-journal', 'Favicons', 'Favicons-journal', 'Top Sites',
                       'Top Sites-journal', 'Visited Links', 'Shortcuts', 'Shortcuts-journal',
                       'Network Action Predictor', 'Network Action Predictor-journal')
# Opsi Chrome agar profil akun tetap kecil: cache dibatasi, tanpa unduhan komponen/model latar.
LEAN_CHROME_FLAGS = ['--disk-cache-size=20971520', '--media-cache-size=10485760', '--disable-component-update',
                     '--disable-background-networking', '--disable-sync', '--no-pings', '--disable-breakpad',
                     '--disable-features=OptimizationGuideModelDownloading,OptimizationHintsFetching,'
                     'OptimizationTargetPrediction,OptimizationHints,Translate,MediaRouter']
KEEP_BAK = 5
KEEP_UPDATE_BACKUPS = 2
ENDPOINT_RE = re.compile(r'^endpoints_(.+)_(\d{8}-\d{6})\.json$')


def _size(path):
    if os.path.isfile(path):
        try:
            return os.path.getsize(path)
        except OSError:
            return 0
    total = 0
    for root, _dirs, files in os.walk(path):
        for f in files:
            try:
                total += os.path.getsize(os.path.join(root, f))
            except OSError:
                pass
    return total


def _chrome_running(user_data_dir):
    """Chrome di Windows mengunci 'lockfile' selama berjalan."""
    lock = os.path.join(user_data_dir, 'lockfile')
    if not os.path.exists(lock):
        return False
    try:
        with open(lock, 'a'):
            return False
    except OSError:
        return True


def _profiles(base):
    out = [p for p in glob.glob(os.path.join(base, 'Account_*')) if os.path.isdir(p)]
    web = os.path.join(base, 'WebUI_Profile')
    if os.path.isdir(web):
        out.append(web)
    return out


def _cache_targets(user_data_dir):
    targets = [os.path.join(user_data_dir, d) for d in ROOT_CACHE_DIRS]
    for sub in os.listdir(user_data_dir) if os.path.isdir(user_data_dir) else []:
        sp = os.path.join(user_data_dir, sub)
        if os.path.isdir(sp) and (sub == 'Default' or sub.startswith('Profile ')):
            targets += [os.path.join(sp, d) for d in PROFILE_CACHE_DIRS + PROFILE_EXTRA_DIRS]
            targets += [os.path.join(sp, f) for f in PROFILE_EXTRA_FILES]
    return [t for t in targets if os.path.exists(t)]


def _old_endpoints(base):
    ddir = os.path.join(base, 'diagnostics')
    groups = {}
    for p in glob.glob(os.path.join(ddir, 'endpoints_*.json')):
        m = ENDPOINT_RE.match(os.path.basename(p))
        if m:
            groups.setdefault(m.group(1), []).append((m.group(2), p))
    old = []
    for items in groups.values():
        items.sort()
        old += [p for _, p in items[:-1]]
    return old


def _old_baks(base):
    """Salinan pengaman accounts.json.*.bak: simpan KEEP_BAK terbaru."""
    baks = sorted(glob.glob(os.path.join(base, 'accounts.json.*.bak')), key=lambda p: os.path.getmtime(p))
    return baks[:-KEEP_BAK]


def _old_update_backups(base):
    root = os.path.join(base, 'update_backups')
    dirs = sorted(d for d in glob.glob(os.path.join(root, '*')) if os.path.isdir(d))
    return dirs[:-KEEP_UPDATE_BACKUPS]


def scan(base):
    """Ringkasan ukuran: {'total', 'chrome', 'chrome_running', 'diagnostics', 'updates', 'profiles'}."""
    res = {'total': _size(base) if os.path.isdir(base) else 0, 'chrome': 0, 'chrome_running': 0,
           'diagnostics': 0, 'updates': 0, 'profiles': 0}
    for prof in _profiles(base):
        res['profiles'] += 1
        n = sum(_size(t) for t in _cache_targets(prof))
        if _chrome_running(prof):
            res['chrome_running'] += 1
        else:
            res['chrome'] += n
    res['diagnostics'] = sum(_size(p) for p in _old_endpoints(base)) + sum(_size(p) for p in _old_baks(base))
    res['updates'] = sum(_size(p) for p in _old_update_backups(base))
    return res


def _remove(path):
    n = _size(path)
    if os.path.isdir(path):
        shutil.rmtree(path, ignore_errors=True)
    else:
        try:
            os.remove(path)
        except OSError:
            pass
    return n - (_size(path) if os.path.exists(path) else 0)


def clean(base, chrome=True, diagnostics=True, updates=True):
    """Hapus yang aman. Mengembalikan jumlah byte yang dibebaskan dan profil yang dilewati (Chrome terbuka)."""
    freed, skipped = 0, 0
    if chrome:
        for prof in _profiles(base):
            if _chrome_running(prof):
                skipped += 1
                continue
            for t in _cache_targets(prof):
                freed += _remove(t)
    if diagnostics:
        for p in _old_endpoints(base) + _old_baks(base):
            freed += _remove(p)
    if updates:
        for p in _old_update_backups(base):
            freed += _remove(p)
    return freed, skipped


def prune_endpoints(base):
    """Dipanggil otomatis: sisakan 1 rekaman endpoint terbaru per akun."""
    freed = 0
    for p in _old_endpoints(base):
        freed += _remove(p)
    return freed


def human(n):
    for unit in ('B', 'KB', 'MB', 'GB'):
        if n < 1024 or unit == 'GB':
            return ('%.1f %s' % (n, unit)).replace('.0 ', ' ') if unit != 'B' else '%d B' % n
        n /= 1024.0
