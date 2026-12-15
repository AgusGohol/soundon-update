"""Tampilan web baru (4.35.0, tahap 1: Ringkasan).

Tampilan dibuat dengan HTML/CSS/JS (lihat webui_page.py) dan dibuka di jendela aplikasi Chrome
(--app, tanpa bilah alamat). Bagian Python tetap sama: sinkron, unggah, dan data di ~/SoundOnAccounts.

Keamanan: server hanya mendengar di 127.0.0.1, memeriksa header Host, dan setiap permintaan
wajib membawa token acak yang dibuat saat aplikasi dibuka. Data tidak dikirim ke mana pun.

Semua file berada di folder app/ (bukan subfolder) karena updater hanya memasang *.py di sana.
"""
import json
import os
import re
import secrets
import subprocess
import threading
import time
import webbrowser
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

import artist_names
import transactions as TX
from disk_cleanup import LEAN_CHROME_FLAGS

BASE = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts')
FILE = os.path.join(BASE, 'accounts.json')
SETTINGS = os.path.join(BASE, 'ui_settings.json')
SYNC_LOG = os.path.join(BASE, 'sync_log.txt')
DEFAULT_DIST = 'SoundOn'
SYNC_LINE = re.compile(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}):\d{2}\s+\[(OK|LOGIN|LEWATI|GAGAL)\] (.*) \(#([^)]+)\): (.*)$')
BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September',
         'Oktober', 'November', 'Desember']
BULAN_PENDEK = ['Jan', 'Feb', 'Mar', 'Apr', 'Mei', 'Jun', 'Jul', 'Agu', 'Sep', 'Okt', 'Nov', 'Des']
US_NAMES = ('amerika serikat', 'united states', 'usa', 'us')
COUNTRY_NAMES = {
    'ID': 'Indonesia', 'IDN': 'Indonesia', 'US': 'Amerika Serikat', 'USA': 'Amerika Serikat', 'GB': 'Inggris',
    'UK': 'Inggris', 'MY': 'Malaysia', 'SG': 'Singapura', 'PH': 'Filipina', 'TH': 'Thailand', 'VN': 'Vietnam',
    'IN': 'India', 'BR': 'Brasil', 'MX': 'Meksiko', 'JP': 'Jepang', 'KR': 'Korea Selatan', 'DE': 'Jerman',
    'FR': 'Prancis', 'NL': 'Belanda', 'AU': 'Australia', 'CA': 'Kanada', 'SA': 'Arab Saudi',
    'AE': 'Uni Emirat Arab', 'TR': 'Turki', 'RU': 'Rusia', 'IT': 'Italia', 'ES': 'Spanyol', 'TW': 'Taiwan',
    'HK': 'Hong Kong', 'PT': 'Portugal', 'PL': 'Polandia', 'SE': 'Swedia', 'NO': 'Norwegia', 'EG': 'Mesir',
    'NG': 'Nigeria', 'ZA': 'Afrika Selatan', 'CL': 'Cile', 'CO': 'Kolombia', 'AR': 'Argentina'}


# ---------------------------------------------------------------- data (hanya baca)
def _read_json(path, default):
    try:
        with open(path, encoding='utf-8') as f:
            return json.load(f)
    except (OSError, ValueError):
        return default


def active_distributor():
    s = _read_json(SETTINGS, {})
    return (s.get('active_distributor') if isinstance(s, dict) else None) or DEFAULT_DIST


def load_accounts(dist):
    data = _read_json(FILE, [])
    if not isinstance(data, list):
        return []
    return [a for a in data if isinstance(a, dict) and (a.get('distributor') or DEFAULT_DIST) == dist]


def data_stamp():
    """Berubah setiap data disimpan (dipakai halaman untuk memuat ulang otomatis)."""
    out = []
    for p in (FILE, SETTINGS, SYNC_LOG):
        try:
            out.append(int(os.stat(p).st_mtime))
        except OSError:
            out.append(0)
    return '-'.join(map(str, out))


def sync_results():
    """[(waktu, STATUS, id, nama, catatan)] dari 4 MB terakhir sync_log.txt."""
    try:
        with open(SYNC_LOG, 'rb') as f:
            f.seek(0, 2)
            f.seek(max(0, f.tell() - 4_000_000))
            lines = f.read().decode('utf-8', 'replace').splitlines()
    except OSError:
        return []
    out = []
    for line in lines:
        m = SYNC_LINE.match(line)
        if m:
            out.append((m.group(1), m.group(2), m.group(4), m.group(3), m.group(5)))
    return out


def category(a):
    return a.get('category') or 'Belum dikategorikan'


def in_country(a, country):
    cat = category(a).casefold()
    return cat in US_NAMES if country == 'Amerika Serikat' else cat == country.casefold()


def month_keys(n=6, end=None):
    """n bulan terakhir (YYYY-MM), terlama dulu."""
    t = end or date.today()
    y, m = t.year, t.month
    seq = []
    for _ in range(n):
        seq.append('%04d-%02d' % (y, m))
        m -= 1
        if m == 0:
            y, m = y - 1, 12
    return seq[::-1]


def month_record(a, month, platform):
    """Catatan bulanan terlengkap (tanggal akhir terbaru) untuk bulan YYYY-MM."""
    best = None
    for r in a.get('records', []) or []:
        if (r.get('start') == month + '-01' and str(r.get('end', ''))[:7] == month
                and r.get('platform', 'Semua Platform') == platform):
            if best is None or (r.get('end', ''), r.get('updated', '')) > (best.get('end', ''), best.get('updated', '')):
                best = r
    return best


def monthly_series(members, key, platform, months):
    out = []
    for m in months:
        total = None
        for a in members:
            r = month_record(a, m, platform)
            if r:
                total = (total or 0) + (r.get(key, 0) or 0)
        out.append(total)
    return out


def change_pct(series):
    """Perubahan bulan lalu vs bulan sebelumnya (sama dengan aplikasi lama), atau None."""
    if len(series) >= 3 and series[-2] and series[-3]:
        return round((series[-2] - series[-3]) / series[-3] * 100, 1)
    return None


def store_name(sid):
    try:
        import auto_sync
        return auto_sync.store_name(sid)
    except Exception:
        return 'Toko %s' % sid


def country_rows(members, recs, platform, last_month):
    """Perkiraan Streams per negara (Asal Streams per artis × Streams akun)."""
    cstreams, crev = {}, {}
    for a in members:
        rec = recs.get(str(a['id']))
        if not rec:
            continue
        a_streams = rec.get('streams', 0) or 0
        uniq = {}
        for r in sorted(a.get('region_records', []) or [], key=lambda x: x.get('updated', '')):
            if r.get('platform') == platform and r.get('start') == rec.get('start') and r.get('end') == rec.get('end'):
                uniq[r.get('artist_id') or r.get('artist_name')] = r
        if not uniq or not a_streams:
            continue
        per_artist = a_streams / len(uniq)
        inc = sum(v.get('income', 0) for c, v in TX.month_summary(a.get('transactions'), last_month).items() if c == 'IDR')
        rate = inc / a_streams if a_streams else 0
        for r in uniq.values():
            for v in r.get('regions', []) or []:
                code = str(v.get('code', '')).upper()
                try:
                    pct = float(v.get('percent'))
                except (TypeError, ValueError):
                    continue
                st = per_artist * pct / 100.0
                cstreams[code] = cstreams.get(code, 0) + st
                crev[code] = crev.get(code, 0) + st * rate
    rows = [{'code': c, 'name': COUNTRY_NAMES.get(c, c or 'Lainnya'), 'streams': int(v), 'revenue': crev.get(c, 0)}
            for c, v in cstreams.items()]
    rows.sort(key=lambda x: x['streams'], reverse=True)
    return rows


def overview(month=None, platform='Semua Platform'):
    """Semua angka halaman Ringkasan untuk satu bulan. Hanya data yang benar-benar tersimpan;
    angka yang belum pernah disinkron dikirim sebagai null (halaman menampilkan 'menunggu sinkron')."""
    dist = active_distributor()
    accts = load_accounts(dist)
    today = date.today()
    month = month if (month and re.fullmatch(r'\d{4}-\d{2}', month)) else today.strftime('%Y-%m')
    y, m = int(month[:4]), int(month[5:])
    months = month_keys(6, date(y, m, 1))
    recs = {str(a['id']): month_record(a, month, platform) for a in accts}

    def total(members, key):
        return sum((recs[str(a['id'])] or {}).get(key, 0) or 0 for a in members)

    def have(key):
        return any((recs[str(a['id'])] or {}).get(key) is not None for a in accts)

    ind = [a for a in accts if in_country(a, 'Indonesia')]
    usa = [a for a in accts if in_country(a, 'Amerika Serikat')]
    all_streams = total(accts, 'streams')
    s_series = monthly_series(accts, 'streams', platform, months)
    l_series = monthly_series(accts, 'listeners', platform, months)
    ends = [r.get('end') for r in recs.values() if r and r.get('end')]

    # Saldo (per mata uang, tidak dijumlahkan antar mata uang)
    bal = {}
    bal_n = {}
    synced = []
    for a in accts:
        if a.get('balance_updated'):
            c = str(a.get('currency') or 'IDR').upper()
            bal[c] = bal.get(c, 0) + float(a.get('balance', 0) or 0)
            bal_n[c] = bal_n.get(c, 0) + 1
            synced.append(a['balance_updated'])

    # Penghasilan bulan lalu (riwayat transaksi)
    lm = (date(y, m, 1) - timedelta(days=1)).strftime('%Y-%m')
    income, withdraw = {}, {}
    has_tx = any(a.get('transactions') for a in accts)
    for a in accts:
        for c, v in TX.month_summary(a.get('transactions'), lm).items():
            income[c] = income.get(c, 0) + v['income']
            withdraw[c] = withdraw.get(c, 0) + v['out']

    # Status sinkron terbaru tiap akun
    status = {}
    for when, st, aid, _name, _note in sync_results():
        status[aid] = (st, when)

    days = [today - timedelta(days=13 - i) for i in range(14)]
    try:
        import login_store
        logins = login_store.summary() if dist == DEFAULT_DIST else {}
    except Exception:
        logins = {}
    cards = []
    for a in sorted(accts, key=lambda a: (recs[str(a['id'])] or {}).get('streams', 0) or 0, reverse=True):
        r = recs[str(a['id'])] or {}
        st = r.get('streams', 0) or 0
        ds = a.get('daily_streams') or {}
        s_state, s_when = status.get(str(a['id']), (None, None))
        when = a.get('balance_updated') or r.get('updated') or (s_when + ':00' if s_when else '')
        cards.append({
            'id': a['id'], 'name': a.get('name', ''), 'category': category(a),
            'streams': st if r else None, 'listeners': r.get('listeners') if r else None,
            'share': (st / all_streams * 100) if all_streams else 0,
            'balance': float(a.get('balance', 0) or 0) if a.get('balance_updated') else None,
            'currency': str(a.get('currency') or 'IDR').upper(),
            'status': s_state if dist == DEFAULT_DIST else ('OK' if r else None),
            'last_sync': when or None,
            'login': logins.get(str(a['id'])),
            'spark': [ds.get(d.isoformat()) for d in days],
        })

    # Per toko
    store_tot = {}
    for a in accts:
        ps = (recs[str(a['id'])] or {}).get('per_store') or {}
        if isinstance(ps, dict):
            for sid, v in ps.items():
                try:
                    store_tot[str(sid)] = store_tot.get(str(sid), 0) + int(v)
                except (TypeError, ValueError):
                    pass
    store_sum = sum(store_tot.values())
    stores = [{'name': store_name(sid), 'streams': v, 'share': (v / store_sum * 100) if store_sum else 0}
              for sid, v in sorted(store_tot.items(), key=lambda x: x[1], reverse=True)]

    # Lagu teratas
    songs = [(a, s) for a in accts for s in (a.get('songs') or []) if isinstance(s, dict)]
    songs.sort(key=lambda x: x[1].get('stream', 0) or 0, reverse=True)
    top_songs = [{'title': s.get('title') or '(tanpa judul)', 'artist': s.get('artist') or '',
                  'account': a.get('name', ''), 'streams': s.get('stream', 0) or 0,
                  'tiktok': s.get('tiktok_views')} for a, s in songs[:8]]

    countries = country_rows(accts, recs, platform, lm) if dist == DEFAULT_DIST else []
    c_total = sum(r['streams'] for r in countries)
    for r in countries:
        r['share'] = (r['streams'] / c_total * 100) if c_total else 0

    return {
        'distributor': dist, 'auto': dist == DEFAULT_DIST,
        'month': month, 'month_label': BULAN[m - 1] + ' ' + str(y),
        'months': [BULAN_PENDEK[int(k[5:]) - 1] for k in months], 'month_keys': months,
        'data_until': max(ends) if ends else None,
        'account_count': len(accts), 'synced_count': sum(1 for r in recs.values() if r),
        'kpi': {
            'streams': {'value': all_streams, 'id': total(ind, 'streams'), 'us': total(usa, 'streams'),
                        'series': s_series, 'change': change_pct(s_series)},
            'listeners': {'value': total(accts, 'listeners'), 'series': l_series, 'change': change_pct(l_series)},
            'saves': total(accts, 'saves') if have('saves') else None,
            'balance': bal, 'balance_n': bal_n, 'balance_synced': max(synced) if synced else None,
        },
        'tiktok': {k: (total(accts, k) if have(k) else None) for k in ('tiktok_videos', 'tiktok_views', 'tiktok_likes')},
        'earnings': {'month': BULAN[int(lm[5:]) - 1] + ' ' + lm[:4], 'income': income if has_tx else None,
                     'withdraw': withdraw if has_tx else None},
        'trend': {'id': monthly_series(ind, 'streams', platform, months),
                  'us': monthly_series(usa, 'streams', platform, months), 'all': s_series},
        'accounts': cards,
        'stores': stores[:8], 'store_count': len(stores), 'store_total': store_sum,
        'songs': top_songs, 'song_count': len(songs),
        'countries': countries[:8], 'country_count': len(countries),
        'generated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
    }


def _spark14(a):
    today = date.today()
    ds = a.get('daily_streams') or {}
    return [ds.get((today - timedelta(days=13 - i)).isoformat()) for i in range(14)]


def accounts_page(month=None, platform='Semua Platform'):
    """Baris halaman Akun: semua akun distributor aktif dengan angka bulan yang dipilih."""
    dist = active_distributor()
    accts = load_accounts(dist)
    today = date.today()
    month = month if (month and re.fullmatch(r'\d{4}-\d{2}', month)) else today.strftime('%Y-%m')
    status = {}
    for when, st, aid, _name, _note in sync_results():
        status[aid] = (st, when)
    try:
        import login_store
        logins = login_store.summary()
    except Exception:
        logins = {}
    rows = []
    for a in accts:
        r = month_record(a, month, platform) or {}
        s_state, s_when = status.get(str(a['id']), (None, None))
        songs = a.get('songs') or []
        rows.append({
            'id': a['id'], 'name': a.get('name', ''), 'category': category(a),
            'streams': r.get('streams') if r else None, 'approx': bool(r.get('streams_approx')),
            'listeners': r.get('listeners') if r else None, 'saves': r.get('saves') if r else None,
            'balance': float(a.get('balance', 0) or 0) if a.get('balance_updated') else None,
            'currency': str(a.get('currency') or 'IDR').upper(),
            'phones': int(a.get('phone_count', 0) or 0), 'artists': int(a.get('artist_count', 0) or 0),
            'songs': int(a.get('song_count', 0) or 0) or len(songs),
            'status': s_state if dist == DEFAULT_DIST else ('OK' if r else None),
            'last_sync': a.get('balance_updated') or r.get('updated') or (s_when + ':00' if s_when else None),
            'updated': r.get('updated') if r else None,
            'notices': sum(1 for n in (a.get('notices') or {}).get('items', []) if isinstance(n, dict) and not n.get('read'))
            if isinstance(a.get('notices'), dict) else 0,
            'spark': _spark14(a),
            'owners': account_owners(a),
            'login': logins.get(str(a['id'])) if dist == DEFAULT_DIST else None,
        })
    cats = sorted({r['category'] for r in rows}, key=str.casefold)
    y, m = int(month[:4]), int(month[5:])
    owners = sorted({o for r in rows for o in r['owners']}, key=str.casefold)
    return {'distributor': dist, 'auto': dist == DEFAULT_DIST, 'month': month,
            'month_label': BULAN[m - 1] + ' ' + str(y), 'rows': rows, 'categories': cats, 'owners': owners}


OWNERS_FILE = os.path.join(BASE, 'owners.json')
INVENTORY_FILE = os.path.join(BASE, 'phone_inventory.json')
CATEGORY_FILE = os.path.join(BASE, 'categories.json')
DEFAULT_CATEGORIES = ['Indonesia', 'Negara Lain', 'Belum dikategorikan']
NO_OWNER = 'Belum ditentukan'
WARN_US, WARN_ID = 80, 30            # sama dengan dashboard_charts.WARN_US / WARN_ID


def _clean(x):
    return ' '.join(str(x or '').split())


def account_owners(a):
    return sorted({_clean(x.get('owner')) for x in a.get('artists') or [] if isinstance(x, dict) and _clean(x.get('owner'))},
                  key=str.casefold)


def all_categories(accts=()):
    saved = _read_json(CATEGORY_FILE, [])
    cats = list(dict.fromkeys(DEFAULT_CATEGORIES + [x.strip() for x in saved if isinstance(x, str) and x.strip()]))
    return cats + sorted({category(a) for a in accts} - set(cats), key=str.casefold)


def region_warnings(id_pct, us_pct):
    out = []
    if us_pct is not None and us_pct > WARN_US:
        out.append('AS > %d%%' % WARN_US)
    if id_pct is not None and id_pct > WARN_ID:
        out.append('ID > %d%%' % WARN_ID)
    return out


_REGION_NOTE = re.compile(r'asal Streams[^·]*')


def region_reason(status, note):
    """Kenapa Asal Streams akun ini belum terbaca, menurut catatan sinkron terakhirnya.
    Mengembalikan (kelompok singkat, teks catatan)."""
    if status == 'LOGIN':
        return 'perlu login', 'Sinkron terakhir: perlu login'
    if status in ('GAGAL', 'LEWATI'):
        return 'sinkron gagal', 'Sinkron terakhir: ' + (note or status.lower())[:160]
    hits = _REGION_NOTE.findall(note or '')
    if not hits:
        return 'opsi mati', 'Asal Streams tidak dibaca saat sinkron (opsi "Baca juga Asal Streams" mati)'
    txt = hits[-1].strip().rstrip(',;')
    low = txt.lower()
    if 'berbayar' in low:
        group = 'butuh paket berbayar'
    elif 'tidak ada artis' in low:
        group = 'tidak ada artis'
    elif '0 streams' in low or (' kosong' in low and ' 0 artis' in low):
        group = '0 streams'
    elif 'gagal' in low:
        group = 'gagal dibaca'
    elif re.search(r'asal Streams [1-9]\d* artis', txt):
        group = 'periode lain'
    else:
        group = 'lainnya'
    return group, txt[:200]


def analytics_page(month=None, platform='Semua Platform'):
    """Asal Streams per artis (persentase Indonesia & Amerika Serikat) untuk bulan yang dipilih,
    sama dengan halaman Analytics aplikasi lama, plus peringatan ambang AS > 80% / ID > 30%."""
    dist = active_distributor()
    accts = load_accounts(dist)
    month = month if (month and re.fullmatch(r'\d{4}-\d{2}', month)) else date.today().strftime('%Y-%m')
    rows, all_id, all_us, n_art, n_warn = [], [], [], 0, 0
    last = {}
    for when, status, aid, _name, note in sync_results():
        last[str(aid)] = (when, status, note)
    reasons = {}
    for a in accts:
        recs = [r for r in a.get('region_records', []) or []
                if r.get('platform') == platform and str(r.get('start', '')) == month + '-01']
        end = max((str(r.get('end', '')) for r in recs), default=None)
        uniq = {}
        for r in sorted((r for r in recs if str(r.get('end', '')) == end), key=lambda x: x.get('updated', '')):
            uniq[r.get('artist_id') or r.get('artist_name')] = r
        arts = []
        real = [r.get('artist_name') for r in uniq.values() if not artist_names.looks_like_avatar(r.get('artist_name'))]
        for r in uniq.values():
            regions = {str(v.get('code', '')).upper(): v.get('percent') for v in r.get('regions', []) or []}
            shown_name = artist_names.resolve(a, r.get('artist_name'), real) or ('Artis #%s' % r.get('artist_id') if r.get('artist_id') else 'Artis')

            def pick(codes):
                for c in codes:
                    try:
                        if regions.get(c) is not None:
                            return float(regions[c])
                    except (TypeError, ValueError):
                        pass
                return None
            idp, usp = pick(('ID', 'IDN')), pick(('US', 'USA'))
            top = sorted(((k, float(v)) for k, v in regions.items() if v is not None and str(v).replace('.', '', 1).isdigit()),
                         key=lambda x: -x[1])[:4]
            warn = region_warnings(idp, usp)
            arts.append({'artist': shown_name, 'id_pct': idp, 'us_pct': usp, 'warn': warn,
                         'top': [{'code': k, 'name': COUNTRY_NAMES.get(k, k), 'pct': v} for k, v in top],
                         'updated': r.get('updated') or ''})
            n_art += 1
            n_warn += 1 if warn else 0
            if idp is not None:
                all_id.append(idp)
            if usp is not None:
                all_us.append(usp)
        arts.sort(key=lambda x: (not x['warn'], x['artist'].casefold()))
        rec = month_record(a, month, platform) or {}
        reason = None
        if not arts:
            ls = last.get(str(a['id']))
            if ls:
                group, text = region_reason(ls[1], ls[2])
                reason = {'group': group, 'text': text, 'time': ls[0]}
            else:
                reason = {'group': 'belum sinkron', 'text': 'Akun ini belum pernah disinkron', 'time': ''}
            reasons[reason['group']] = reasons.get(reason['group'], 0) + 1
        rows.append({'id': a['id'], 'name': a.get('name', ''), 'category': category(a), 'owners': account_owners(a),
                     'artists': arts, 'read': bool(arts), 'warn': sum(1 for x in arts if x['warn']),
                     'streams': rec.get('streams'), 'period_end': end or '', 'reason': reason})
    y, m = int(month[:4]), int(month[5:])
    avg = lambda v: (sum(v) / len(v)) if v else None
    return {'distributor': dist, 'auto': dist == DEFAULT_DIST, 'month': month, 'month_label': BULAN[m - 1] + ' ' + str(y),
            'rows': rows, 'read': sum(1 for r in rows if r['read']), 'account_count': len(rows),
            'reasons': sorted(({'group': k, 'count': v} for k, v in reasons.items()), key=lambda x: -x['count']),
            'avg_id': avg(all_id), 'avg_us': avg(all_us), 'artists': n_art, 'warnings': n_warn,
            'warn_us': WARN_US, 'warn_id': WARN_ID,
            'categories': sorted({r['category'] for r in rows}, key=str.casefold),
            'owners': sorted({o for r in rows for o in r['owners']}, key=str.casefold)}


def inventory_page():
    """Inventaris HP: jumlah di luar akun (phone_inventory.json) + HP yang dipakai tiap akun (semua distributor)."""
    raw = _read_json(INVENTORY_FILE, {})
    raw = raw if isinstance(raw, dict) else {}
    inv = {}
    for k in ('tersedia', 'service', 'rusak', 'tidak_terpakai'):
        try:
            inv[k] = max(0, int(raw.get(k, 0) or 0))
        except (TypeError, ValueError):
            inv[k] = 0
    data = _read_json(FILE, [])
    accts = [a for a in data if isinstance(a, dict)] if isinstance(data, list) else []
    groups = []
    for cat in all_categories(accts):
        members = sorted((a for a in accts if category(a) == cat), key=lambda a: -int(a.get('phone_count', 0) or 0))
        if not members:
            continue
        groups.append({'category': cat, 'phones': sum(int(a.get('phone_count', 0) or 0) for a in members),
                       'accounts': [{'id': a['id'], 'name': a.get('name', ''), 'distributor': a.get('distributor') or DEFAULT_DIST,
                                     'phones': int(a.get('phone_count', 0) or 0), 'artists': int(a.get('artist_count', 0) or 0),
                                     'songs': int(a.get('song_count', 0) or 0), 'note': str(a.get('count_note') or '')[:80]}
                                    for a in members]})
    used = sum(int(a.get('phone_count', 0) or 0) for a in accts)
    return {'inventory': inv, 'note': str(raw.get('catatan', '') or ''), 'used': used,
            'with_phone': sum(1 for a in accts if int(a.get('phone_count', 0) or 0) > 0), 'account_count': len(accts),
            'total': used + sum(inv.values()), 'groups': groups}


def owners_page(month=None):
    """Akun & artis dikelompokkan per pemilik (artists[].owner), dengan Streams bulan ini, saldo, dan royalti per artis."""
    dist = active_distributor()
    accts = load_accounts(dist)
    month = month if (month and re.fullmatch(r'\d{4}-\d{2}', month)) else date.today().strftime('%Y-%m')
    saved = [_clean(x) for x in _read_json(OWNERS_FILE, []) if isinstance(x, str) and _clean(x)]
    groups = {}
    for nm in saved:
        groups.setdefault(nm.casefold(), {'owner': nm, 'artists': [], 'accounts': {}})
    for a in accts:
        roy = {}
        r = a.get('royalty') if isinstance(a.get('royalty'), dict) else {}
        for row in (r.get('breakdowns') or {}).get('Artis', []) or []:
            roy[_clean(row.get('value')).casefold()] = row.get('royalty', 0) or 0
        rec = month_record(a, month, 'Semua Platform') or {}
        arts = [x for x in a.get('artists') or [] if isinstance(x, dict)] or [None]
        for x in arts:
            own = _clean(x.get('owner')) if x else ''
            g = groups.setdefault(own.casefold() if own else None, {'owner': own or NO_OWNER, 'artists': [], 'accounts': {}})
            if x:
                g['artists'].append({'account_id': a['id'], 'artist_id': x.get('id'), 'name': x.get('name', ''),
                                     'account': a.get('name', ''), 'royalty': roy.get(_clean(x.get('name')).casefold()),
                                     'royalty_cur': str(r.get('currency') or 'USD').upper() if r else None})
            if str(a['id']) not in g['accounts']:
                g['accounts'][str(a['id'])] = {'id': a['id'], 'name': a.get('name', ''), 'category': category(a),
                                                'streams': rec.get('streams'),
                                                'balance': float(a.get('balance', 0) or 0) if a.get('balance_updated') else None,
                                                'currency': str(a.get('currency') or 'IDR').upper()}
    out = []
    for g in groups.values():
        accs = list(g['accounts'].values())
        bal = {}
        for x in accs:
            if x['balance'] is not None:
                bal[x['currency']] = bal.get(x['currency'], 0) + x['balance']
        roy = {}
        for x in g['artists']:
            if x['royalty']:
                roy[x['royalty_cur']] = roy.get(x['royalty_cur'], 0) + x['royalty']
        out.append({'owner': g['owner'], 'none': g['owner'] == NO_OWNER, 'accounts': accs, 'artists': g['artists'],
                    'streams': sum(x['streams'] or 0 for x in accs), 'balance': bal, 'royalty': roy})
    out.sort(key=lambda g: (g['none'], -g['streams'], g['owner'].casefold()))
    assigned = {_clean(x.get('name')).casefold() for a in accts for x in a.get('artists') or []
                if isinstance(x, dict) and _clean(x.get('owner'))}
    avail, seen = [], set()
    for a in accts:
        for x in [x for x in a.get('artists') or [] if isinstance(x, dict)] or [None]:
            name = x['name'] if x else a.get('name', '')
            key = _clean(name).casefold()
            if key in assigned or key in seen or (x and _clean(x.get('owner'))):
                continue
            seen.add(key)
            avail.append({'account_id': a['id'], 'artist_id': x['id'] if x else None, 'name': name,
                          'account': a.get('name', ''), 'from_account': x is None})
    y, m = int(month[:4]), int(month[5:])
    return {'distributor': dist, 'month': month, 'month_label': BULAN[m - 1] + ' ' + str(y), 'groups': out,
            'available': sorted(avail, key=lambda x: x['name'].casefold()),
            'owner_names': sorted({g['owner'] for g in out if not g['none']}, key=str.casefold)}


def countries_page(month=None, platform='Semua Platform'):
    """Negara/kategori yang dipakai akun + perkiraan Streams per negara pendengar (Asal Streams)."""
    dist = active_distributor()
    accts = load_accounts(dist)
    month = month if (month and re.fullmatch(r'\d{4}-\d{2}', month)) else date.today().strftime('%Y-%m')
    recs = {str(a['id']): month_record(a, month, platform) for a in accts}
    cats = []
    for cat in all_categories(accts):
        members = [a for a in accts if category(a) == cat]
        bal = {}
        for a in members:
            if a.get('balance_updated'):
                c = str(a.get('currency') or 'IDR').upper()
                bal[c] = bal.get(c, 0) + float(a.get('balance', 0) or 0)
        streams = [(recs[str(a['id'])] or {}).get('streams') for a in members]
        cats.append({'name': cat, 'default': cat in DEFAULT_CATEGORIES, 'accounts': len(members),
                     'streams': sum(v or 0 for v in streams), 'synced': sum(1 for v in streams if v is not None),
                     'phones': sum(int(a.get('phone_count', 0) or 0) for a in members), 'balance': bal,
                     'members': [{'id': a['id'], 'name': a.get('name', ''),
                                  'streams': (recs[str(a['id'])] or {}).get('streams')} for a in members][:200]})
    lm = month_keys(2)[0]
    listen = country_rows(accts, recs, platform, lm) if dist == DEFAULT_DIST else []
    y, m = int(month[:4]), int(month[5:])
    return {'distributor': dist, 'month': month, 'month_label': BULAN[m - 1] + ' ' + str(y), 'categories': cats,
            'listeners': listen[:40], 'listen_total': sum(r['streams'] for r in listen)}


def distributors_page():
    st = _read_json(SETTINGS, {})
    st = st if isinstance(st, dict) else {}
    data = _read_json(FILE, [])
    accts = [a for a in data if isinstance(a, dict)] if isinstance(data, list) else []
    names, url_for, default = _distributor_names(st, accts)
    active = active_distributor()
    extra = {n for n in st.get('distributors_extra', []) if isinstance(n, str)}
    rows = []
    for nm in names:
        members = [a for a in accts if (a.get('distributor') or DEFAULT_DIST) == nm]
        rows.append({'name': nm, 'url': url_for(nm) or '', 'auto': nm == default, 'active': nm == active,
                     'custom': nm in extra, 'accounts': len(members),
                     'phones': sum(int(a.get('phone_count', 0) or 0) for a in members)})
    rows.sort(key=lambda r: (not r['active'], -r['accounts'], r['name'].casefold()))
    return {'active': active, 'rows': rows, 'used': sum(1 for r in rows if r['accounts'])}


def _release_iso(rel):
    """releaseTime SoundOn ({formatted, timestamp} atau teks) -> 'YYYY-MM-DD' atau ''."""
    try:
        if isinstance(rel, dict):
            f = str(rel.get('formatted') or '')
            if len(f) >= 10 and f[4] == '-':
                return f[:10]
            ts = rel.get('timestamp')
            if ts:
                ts = int(ts)
                return datetime.fromtimestamp(ts / 1000 if ts > 10 ** 11 else ts).strftime('%Y-%m-%d')
        s = str(rel or '')
        return s[:10] if re.match(r'\d{4}-\d{2}-\d{2}', s) else ''
    except (TypeError, ValueError, OSError, OverflowError):
        return ''


def songs_page():
    """Katalog lagu semua akun (dari daftar lagu yang ditangkap saat Sinkron)."""
    dist = active_distributor()
    accts = load_accounts(dist)
    out = []
    for a in accts:
        for s in a.get('songs') or []:
            if not isinstance(s, dict):
                continue
            cover = str(s.get('cover') or '')
            out.append({
                'id': s.get('songId') or '', 'album': s.get('albumId') or '',
                'title': s.get('title') or '(tanpa judul)', 'version': s.get('version') or '',
                'artist': s.get('artist') or '', 'account': a.get('name', ''), 'account_id': a['id'],
                'release': _release_iso(s.get('release')),
                'cover': cover if cover.startswith('https://') else '',
                'streams': int(s.get('stream', 0) or 0), 'listeners': int(s.get('listeners', 0) or 0),
                'saves': int(s.get('saves', 0) or 0), 'tiktok_videos': int(s.get('tiktok_videos', 0) or 0),
                'tiktok_views': int(s.get('tiktok_views', 0) or 0), 'tiktok_likes': int(s.get('tiktok_likes', 0) or 0),
            })
    updated = [a.get('songs_updated') for a in accts if a.get('songs') and a.get('songs_updated')]
    return {'distributor': dist, 'auto': dist == DEFAULT_DIST, 'songs': out,
            'accounts': [{'id': a['id'], 'name': a.get('name', '')} for a in accts if a.get('songs')],
            'account_count': len(accts), 'updated': max(updated) if updated else None}


def _cur_order(c):
    return (0 if c == 'IDR' else 1 if c == 'USD' else 2, c)


def royalty_page(cur=None):
    """Rincian Royalti resmi SoundOn (a['royalty']) semua akun, DIPISAH per mata uang (IDR dan USD
    tidak pernah dijumlahkan). `cur` memilih mata uang yang dirinci; daftar `currencies` berisi
    ringkasan semua mata uang. Ditambah riwayat pendapatan masuk dari Riwayat Transaksi (semua bulan)."""
    dist = active_distributor()
    accts = load_accounts(dist)
    by_cur = {}
    for a in accts:
        r = a.get('royalty')
        if isinstance(r, dict):
            by_cur.setdefault(str(r.get('currency') or 'USD').upper(), []).append(a)
    currencies = []
    for c, members in sorted(by_cur.items(), key=lambda x: _cur_order(x[0])):
        currencies.append({'code': c, 'accounts': len(members),
                           'total': sum((a['royalty'].get('total') or 0) for a in members),
                           'balance': sum((a['royalty'].get('balance') or 0) for a in members)})
    if cur not in by_cur:
        cur = max(by_cur, key=lambda c: (len(by_cur[c]), -_cur_order(c)[0])) if by_cur else 'USD'
    stores, trend, tstores, taccts, bd, per_account, art_accts = {}, {}, {}, {}, {}, [], {}
    total = balance = 0.0
    n = withdraw_ok = full = 0
    for a in by_cur.get(cur, []):
        r = a['royalty']
        n += 1
        if r.get('range') == 'all':
            full += 1
        total += r.get('total', 0) or 0
        balance += r.get('balance', 0) or 0
        if r.get('withdrawable'):
            withdraw_ok += 1
        for st in r.get('stores') or []:
            sid = str(st.get('id') or st.get('name'))
            g = stores.setdefault(sid, {'value': st.get('name') or store_name(sid), 'royalty': 0, 'streams': 0, 'downloads': 0})
            g['royalty'] += st.get('royalty', 0) or 0
            g['streams'] += st.get('streams', 0) or 0
            g['downloads'] += st.get('downloads', 0) or 0
        acct_year, year_now = 0.0, str(date.today().year)
        for item in r.get('trend') or []:
            try:
                m, amt = item[0], item[1] or 0
            except (TypeError, IndexError, KeyError):
                continue
            trend[m] = trend.get(m, 0) + amt
            taccts.setdefault(m, {})
            taccts[m][a.get('name', '')] = taccts[m].get(a.get('name', ''), 0) + amt
            if m[:4] == year_now:
                acct_year += amt
        for m, sm in (r.get('trend_stores') or {}).items():
            d = tstores.setdefault(m, {})
            for sn, amt in (sm or {}).items():
                d[sn] = d.get(sn, 0) + (amt or 0)
        for label, rows in (r.get('breakdowns') or {}).items():
            agg = bd.setdefault(label, {})
            for row in rows or []:
                key = str(row.get('value'))
                g = agg.setdefault(key, {'value': row.get('value'), 'royalty': 0, 'streams': 0, 'downloads': 0})
                g['royalty'] += row.get('royalty', 0) or 0
                g['streams'] += row.get('streams', 0) or 0
                g['downloads'] += row.get('downloads', 0) or 0
                if label == 'Artis' and (row.get('royalty') or row.get('streams')):
                    lst = art_accts.setdefault(key, [])
                    if a.get('name', '') not in lst:
                        lst.append(a.get('name', ''))
        per_account.append({'id': a['id'], 'name': a.get('name', ''), 'balance': r.get('balance', 0) or 0,
                            'withdrawable': bool(r.get('withdrawable')), 'currency': cur,
                            'year': acct_year, 'total': r.get('total', 0) or 0, 'all': r.get('range') == 'all'})
    trend_sorted = sorted(trend.items())
    year = str(date.today().year)
    year_total = sum(amt for m, amt in trend_sorted if m[:4] == year)
    try:
        import auto_sync
        order = list(auto_sync.GROUPFIELD_LABELS.values())
    except Exception:
        order = ['Toko', 'Trek', 'Album', 'Artis', 'Wilayah']
    order = ['Artis'] + [o for o in order if o != 'Artis']
    breakdowns = {lbl: sorted(d.values(), key=lambda x: x['royalty'], reverse=True) for lbl, d in bd.items()}
    if 'Toko' not in breakdowns and stores:
        breakdowns['Toko'] = sorted(stores.values(), key=lambda x: x['royalty'], reverse=True)
    for row in breakdowns.get('Artis', []):
        row['accounts'] = art_accts.get(str(row['value']), [])
    tabs = [t for t in order if t in breakdowns] + sorted(t for t in breakdowns if t not in order)
    months = [m for m, _ in trend_sorted]
    return {
        'distributor': dist, 'auto': dist == DEFAULT_DIST, 'currency': cur, 'currencies': currencies,
        'mixed': len(currencies) > 1, 'accounts': n, 'account_count': len(accts), 'full_accounts': full,
        'total': total, 'balance': balance, 'year': year, 'year_total': year_total, 'withdraw_ok': withdraw_ok,
        'last_month': list(trend_sorted[-1]) if trend_sorted else None,
        'months': months, 'trend': [amt for _, amt in trend_sorted],
        'trend_accounts': {m: taccts.get(m, {}) for m in months},
        'trend_stores': {m: tstores.get(m, {}) for m in months},
        'stores': [x['value'] for x in sorted(stores.values(), key=lambda x: x['royalty'], reverse=True)],
        'per_account': sorted(per_account, key=lambda x: x['balance'], reverse=True),
        'tabs': tabs, 'breakdowns': {t: breakdowns[t][:500] for t in tabs},
        'income': income_history(accts),
        'per_stream': per_stream(by_cur.get(cur, [])),
    }


def _ps_rows(rows, name_of=None):
    """Baris rincian royalti → [{name, royalty, streams}] hanya yang punya streams (royalti tanpa
    streams, mis. kreasi video TikTok, tidak ikut dihitung per stream)."""
    out = []
    for r in rows or []:
        st = int(r.get('streams') or 0)
        if st > 0:
            nm = r.get('value', r.get('name'))
            out.append({'name': name_of(nm) if name_of else str(nm), 'royalty': float(r.get('royalty') or 0), 'streams': st})
    return out


def per_stream(members, platform='Semua Platform'):
    """Pendapatan per stream dari laporan Royalti SoundOn: royalti dibagi streams dari LAPORAN YANG SAMA
    (per akun / toko / negara / artis). Per bulan: royalti bulan penjualan dibagi streams Analytics bulan
    itu (sumber berbeda → perkiraan), hanya untuk akun yang punya keduanya di bulan tersebut."""
    accts, agg = [], {}
    for a in members:
        r = a.get('royalty') or {}
        bd = r.get('breakdowns') or {}
        toko = _ps_rows(bd.get('Toko') or r.get('stores'))
        if toko:
            accts.append({'id': a['id'], 'name': a.get('name', ''), 'royalty': sum(x['royalty'] for x in toko),
                          'streams': sum(x['streams'] for x in toko), 'all': r.get('range') == 'all'})
        for label, key, conv in (('Toko', 'stores', None), ('Wilayah', 'countries', lambda c: COUNTRY_NAMES.get(str(c).upper(), str(c))),
                                 ('Artis', 'artists', None)):
            src = bd.get(label) or (r.get('stores') if label == 'Toko' else None)
            for x in _ps_rows(src, conv):
                g = agg.setdefault(key, {}).setdefault(x['name'], {'name': x['name'], 'royalty': 0.0, 'streams': 0})
                g['royalty'] += x['royalty']
                g['streams'] += x['streams']
    months = {}
    for a in members:
        for item in (a.get('royalty') or {}).get('trend') or []:
            try:
                m, amt = str(item[0]), float(item[1] or 0)
            except (TypeError, IndexError, ValueError):
                continue
            rec = month_record(a, m, platform)
            st = int((rec or {}).get('streams') or 0)
            if amt <= 0 or st <= 0:
                continue
            g = months.setdefault(m, {'month': m, 'royalty': 0.0, 'streams': 0, 'accounts': {}})
            g['royalty'] += amt
            g['streams'] += st
            g['accounts'][str(a['id'])] = [amt, st]
    recent = set(month_keys(2))
    order = lambda d: sorted(d.values(), key=lambda x: x['streams'], reverse=True)
    # Rincian satu bulan (bulan streams diputar) dari laporan royalti per bulan — sumber yang sama.
    conv = {'Toko': None, 'Artis': None, 'Wilayah': lambda c: COUNTRY_NAMES.get(str(c).upper(), str(c))}
    keys = {'Toko': 'stores', 'Artis': 'artists', 'Wilayah': 'countries'}
    by_month = {}
    for a in members:
        for m, dims in ((a.get('royalty') or {}).get('monthly') or {}).items():
            bm = by_month.setdefault(m, {'accounts': [], 'stores': {}, 'artists': {}, 'countries': {}})
            for label, key in keys.items():
                for x in _ps_rows((dims or {}).get(label), conv[label]):
                    g = bm[key].setdefault(x['name'], {'name': x['name'], 'royalty': 0.0, 'streams': 0})
                    g['royalty'] += x['royalty']
                    g['streams'] += x['streams']
            toko = _ps_rows((dims or {}).get('Toko'))
            if toko:
                bm['accounts'].append({'id': a['id'], 'name': a.get('name', ''), 'all': True,
                                       'royalty': sum(x['royalty'] for x in toko), 'streams': sum(x['streams'] for x in toko)})
    by_month = {m: {'accounts': sorted(v['accounts'], key=lambda x: x['streams'], reverse=True),
                    'stores': order(v['stores']), 'artists': order(v['artists'])[:300],
                    'countries': order(v['countries'])[:300], 'partial': m in recent}
                for m, v in sorted(by_month.items()) if v['accounts'] or v['artists'] or v['countries']}
    tot_r = sum(x['royalty'] for x in accts)
    tot_s = sum(x['streams'] for x in accts)
    return {
        'royalty': tot_r, 'streams': tot_s,
        'accounts': sorted(accts, key=lambda x: x['streams'], reverse=True),
        'stores': order(agg.get('stores', {})), 'countries': order(agg.get('countries', {}))[:300],
        'artists': order(agg.get('artists', {}))[:300],
        'months': [dict(v, partial=v['month'] in recent) for _, v in sorted(months.items())],
        'by_month': by_month,
    }


def income_history(accts):
    """Pendapatan masuk & penarikan dari Riwayat Transaksi, SEMUA bulan, per mata uang."""
    months, totals, per_acct = {}, {}, {}
    first = None
    for a in accts:
        for t in a.get('transactions') or []:
            st = t.get('status')
            if st and not TX.SUCCESS.search(str(st)):
                continue
            m = str(t.get('date', ''))[:7]
            if not re.fullmatch(r'\d{4}-\d{2}', m):
                continue
            c = str(t.get('currency') or '?').upper()
            try:
                amt = float(t.get('amount', 0) or 0)
            except (TypeError, ValueError):
                continue
            kind = 'income' if t.get('kind') == 'in' else 'out'
            months.setdefault(m, {}).setdefault(c, {'income': 0.0, 'out': 0.0})[kind] += amt
            tc = totals.setdefault(c, {'income': 0.0, 'out': 0.0, 'count': 0})
            tc[kind] += amt
            tc['count'] += 1
            pa = per_acct.setdefault(str(a['id']), {'id': a['id'], 'name': a.get('name', ''), 'cur': {}})
            pa['cur'].setdefault(c, {'income': 0.0, 'out': 0.0})[kind] += amt
            first = m if first is None or m < first else first
    curs = sorted(totals, key=_cur_order)
    mlist = []
    if first:
        y, mo = int(first[:4]), int(first[5:])
        end = date.today().strftime('%Y-%m')
        while '%04d-%02d' % (y, mo) <= end:
            mlist.append('%04d-%02d' % (y, mo))
            mo += 1
            if mo > 12:
                y, mo = y + 1, 1
    return {'currencies': curs, 'totals': totals, 'months': mlist, 'first': first,
            'series': {c: [round(months.get(m, {}).get(c, {}).get('income', 0.0), 2) for m in mlist] for c in curs},
            'out': {c: [round(months.get(m, {}).get(c, {}).get('out', 0.0), 2) for m in mlist] for c in curs},
            'accounts': sorted(per_acct.values(),
                               key=lambda x: -sum(v['income'] for v in x['cur'].values())),
            'full_accounts': sum(1 for a in accts if a.get('tx_full')),
            'tx_accounts': sum(1 for a in accts if a.get('transactions'))}


def notices_page():
    """Kotak masuk gabungan: notifikasi SoundOn yang dibaca saat Sinkron (a['notices'])."""
    accts = load_accounts(active_distributor())
    items, with_data = [], 0
    for idx, a in enumerate(accts):
        nd = a.get('notices')
        if not isinstance(nd, dict):
            continue
        with_data += 1
        for it in nd.get('items') or []:
            if isinstance(it, dict):
                items.append({'account': a.get('name', ''), 'account_id': str(a.get('id', '')), 'color': idx,
                              'title': str(it.get('title') or 'Notifikasi')[:300],
                              'body': str(it.get('body') or '')[:2000],
                              'time': str(it.get('time') or ''), 'read': bool(it.get('read'))})
    items.sort(key=lambda x: x['time'], reverse=True)
    return {'auto': active_distributor() == DEFAULT_DIST, 'items': items[:1000], 'total': len(items),
            'unread': sum(1 for x in items if not x['read']),
            'accounts_with_items': len({x['account_id'] for x in items}),
            'with_data': with_data, 'account_count': len(accts)}


def compare_page(days=28):
    """Streams harian per akun (daily_streams) untuk periode `days` + periode sebelumnya."""
    days = days if days in (7, 28, 90, 180) else 28
    accts = load_accounts(active_distributor())
    today = date.today()
    dates = [today - timedelta(days=days - 1 - i) for i in range(days)]
    prevd = [d - timedelta(days=days) for d in dates]
    rows = []
    for a in accts:
        store = a.get('daily_streams') or {}
        vals = [store.get(d.isoformat()) for d in dates]
        if not any(v is not None for v in vals):
            continue
        cur = sum(v or 0 for v in vals)
        prev_vals = [store.get(d.isoformat()) for d in prevd]
        prev = sum(v or 0 for v in prev_vals) if any(v is not None for v in prev_vals) else None
        rows.append({'id': str(a.get('id', '')), 'name': a.get('name', ''), 'category': category(a),
                     'total': cur, 'prev': prev,
                     'change': ((cur - prev) / prev * 100) if prev else None,
                     'values': [int(v) if v is not None else None for v in vals]})
    rows.sort(key=lambda r: r['total'], reverse=True)
    grand = sum(r['total'] for r in rows)
    for r in rows:
        r['share'] = (r['total'] / grand * 100) if grand else 0
    return {'auto': active_distributor() == DEFAULT_DIST, 'days': days,
            'dates': [d.isoformat() for d in dates],
            'labels': ['%d %s' % (d.day, BULAN_PENDEK[d.month - 1]) for d in dates],
            'rows': rows, 'total': grand, 'avg': round(grand / days) if days else 0,
            'account_count': len(accts)}


HARI_PENDEK = ['Sen', 'Sel', 'Rab', 'Kam', 'Jum', 'Sab', 'Min']


def daily_page(aid=None, days=14):
    """Tabel streams per hari. Tanpa akun: kolom = akun. Dengan akun: kolom = artis (daily_artists),
    kolom Total dari daily_streams (lebih tepat; jumlah artis bila tanggal itu belum ada)."""
    days = days if days in (7, 14, 30, 60, 90, 180) else 14
    accts = load_accounts(active_distributor())
    today = date.today()
    dates = [today - timedelta(days=i) for i in range(days)]          # terbaru di atas
    isos = [d.isoformat() for d in dates]
    choices = sorted(({'id': str(a.get('id', '')), 'name': a.get('name', '')} for a in accts
                      if a.get('daily_streams')), key=lambda x: x['name'].casefold())
    acct = None
    if aid not in (None, ''):
        acct = next((a for a in accts if str(a.get('id')) == str(aid)), None)
        if acct is None:
            raise ValueError('Akun tidak ditemukan.')
    if acct is None:
        cols = []
        for a in accts:
            store = a.get('daily_streams') or {}
            vals = [store.get(k) for k in isos]
            if any(v is not None for v in vals):
                cols.append({'key': str(a.get('id', '')), 'label': a.get('name', ''), 'values': vals})
        totals = [sum((c['values'][i] or 0) for c in cols) if any(c['values'][i] is not None for c in cols) else None
                  for i in range(days)]
        has_art = False
    else:
        store = acct.get('daily_streams') or {}
        artists = acct.get('daily_artists') or {}
        cols = [{'key': k, 'label': k, 'values': [artists[k].get(x) for x in isos]} for k in artists]
        cols = [c for c in cols if any(v for v in c['values'])]
        has_art = bool(cols)
        totals = []
        for i, x in enumerate(isos):
            if x in store:
                totals.append(int(store[x]))
            elif has_art and any(c['values'][i] is not None for c in cols):
                totals.append(sum(c['values'][i] or 0 for c in cols))
            else:
                totals.append(None)
    for c in cols:
        c['values'] = [int(v) if v is not None else None for v in c['values']]
        c['total'] = sum(v or 0 for v in c['values'])
    cols.sort(key=lambda c: c['total'], reverse=True)
    grand = sum(v or 0 for v in totals)
    active = [v for v in totals if v]
    best_i = max(range(days), key=lambda i: totals[i] or 0) if active else None
    return {'distributor': active_distributor(), 'auto': active_distributor() == DEFAULT_DIST, 'days': days,
            'account': ({'id': str(acct.get('id', '')), 'name': acct.get('name', ''), 'category': category(acct)}
                        if acct else None),
            'accounts': choices, 'has_art': has_art,
            'dates': isos, 'labels': ['%s, %d %s %d' % (HARI_PENDEK[d.weekday()], d.day, BULAN_PENDEK[d.month - 1], d.year)
                                      for d in dates],
            'cols': cols, 'totals': totals, 'grand': grand, 'avg': round(grand / len(active)) if active else 0,
            'active_days': len(active),
            'best': {'date': isos[best_i], 'label': '%d %s' % (dates[best_i].day, BULAN_PENDEK[dates[best_i].month - 1]),
                     'value': totals[best_i]} if best_i is not None else None}


# Kunci Pengaturan yang boleh diubah dari tampilan baru (nilai sama persis dengan aplikasi lama).
SYNC_BOOL_KEYS = ('sync_enabled', 'sync_open_closed', 'sync_balance', 'sync_regions', 'sync_transactions',
                  'sync_hidden', 'sync_retry_failed', 'sync_auto_login')
SYNC_DEFAULTS = {k: True for k in SYNC_BOOL_KEYS}


def _app_dir():
    return os.path.dirname(os.path.abspath(__file__))


def _distributor_names(settings, all_accts):
    try:
        import distributors as D            # butuh tkinter (via ui_theme); selalu ada di aplikasi
        return D.names(), D.url_for, D.DEFAULT
    except Exception:
        extra = [n for n in settings.get('distributors_extra', []) if isinstance(n, str)]
        seen = [DEFAULT_DIST] + sorted({a.get('distributor') or DEFAULT_DIST for a in all_accts} - {DEFAULT_DIST})
        urls = settings.get('distributor_urls') if isinstance(settings.get('distributor_urls'), dict) else {}
        return seen + [n for n in extra if n not in seen], (lambda n: urls.get(n, '')), DEFAULT_DIST


def settings_page(app_version=''):
    st = _read_json(SETTINGS, {})
    st = st if isinstance(st, dict) else {}
    all_accts = _read_json(FILE, [])
    all_accts = [a for a in all_accts if isinstance(a, dict)] if isinstance(all_accts, list) else []
    try:
        hour = max(0, min(23, int(st.get('sync_hour', 8))))
    except (TypeError, ValueError):
        hour = 8
    try:
        workers = max(1, min(3, int(st.get('sync_workers', 1))))
    except (TypeError, ValueError):
        workers = 1
    sync = {k: bool(st.get(k, SYNC_DEFAULTS[k])) for k in SYNC_BOOL_KEYS}
    sync.update(sync_hour=hour, sync_workers=workers)
    try:
        import updater
        cfg = updater.load_config(_app_dir())
    except Exception:
        cfg = {}
    names, url_for, default = _distributor_names(st, all_accts)
    active = active_distributor()
    dists = []
    for n in names:
        count = sum(1 for a in all_accts if (a.get('distributor') or DEFAULT_DIST) == n)
        dists.append({'name': n, 'count': count, 'auto': n == default, 'active': n == active,
                      'url': url_for(n) or ''})
    log = [{'time': w, 'status': s, 'id': i, 'name': nm, 'note': note[:200]}
           for w, s, i, nm, note in sync_results()[-60:]][::-1]
    return {'version': app_version, 'auto_update': bool(cfg.get('auto_update', True)),
            'repo': cfg.get('github_repo') or '', 'theme': st.get('theme', 'light'),
            'ui_mode': 'classic' if st.get('ui_mode') == 'classic' else 'web',
            'web_theme': web_theme(st),
            'sync': sync, 'last_date': st.get('sync_last_date', ''), 'last_summary': st.get('sync_last_summary', ''),
            'distributors': dists, 'active': active, 'log': log, 'data_dir': BASE}


WEB_THEMES = ('light', 'dark', 'system')


def web_theme(st=None):
    """Mode warna tampilan baru: terang / gelap / ikuti sistem (default terang)."""
    if st is None:
        st = _read_json(SETTINGS, {})
    v = st.get('web_theme') if isinstance(st, dict) else None
    return v if v in WEB_THEMES else 'light'


def save_settings(changes):
    """Simpan hanya kunci sinkron yang dikenal; sisanya ditolak. Tulis atomik, gabung dengan isi lama."""
    if not isinstance(changes, dict) or not changes:
        raise ValueError('tidak ada perubahan')
    clean = {}
    for k, v in changes.items():
        if k in SYNC_BOOL_KEYS and isinstance(v, bool):
            clean[k] = v
        elif k == 'sync_hour' and isinstance(v, int) and not isinstance(v, bool) and 0 <= v <= 23:
            clean[k] = v
        elif k == 'sync_workers' and isinstance(v, int) and not isinstance(v, bool) and 1 <= v <= 3:
            clean[k] = v
        elif k == 'ui_mode' and v in ('web', 'classic'):
            clean[k] = v
        elif k == 'web_theme' and v in WEB_THEMES:
            clean[k] = v
        else:
            raise ValueError('pengaturan tidak dikenal: %s' % str(k)[:40])
    data = _read_json(SETTINGS, {})
    data = data if isinstance(data, dict) else {}
    data.update(clean)
    os.makedirs(BASE, exist_ok=True)
    tmp = SETTINGS + '.web.tmp'
    with open(tmp, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)
    os.replace(tmp, SETTINGS)
    return clean


def available_months(n=12):
    t = date.today()
    keys = month_keys(n, t)[::-1]
    return [{'key': k, 'label': BULAN[int(k[5:]) - 1] + ' ' + k[:4]} for k in keys]


# ---------------------------------------------------------------- jembatan ke aplikasi utama
# Diisi oleh aplikasi desktop (connect_app). Tanpa itu (mis. server dijalankan sendiri untuk uji),
# tombol aksi menjelaskan bahwa aplikasi utama tidak terhubung.
_APP = {'status': None, 'action': None, 'upload': None}


class AppNotConnected(Exception):
    pass


def connect_app(status, action, upload=None):
    _APP.update(status=status, action=action, upload=upload)


def upload_state():
    if not _APP['upload']:
        return {'live': False, 'connected': False, 'jobs': [], 'accounts': [], 'log': [], 'stats': {}}
    return dict(_APP['upload'](), connected=True)


def activity():
    """(waktu permintaan terakhir dari halaman, waktu halaman ditutup) — untuk menutup aplikasi
    saat jendela tampilan baru ditutup. None bila server belum berjalan / belum ada permintaan."""
    srv = _server[0]
    if srv is None:
        return None, None
    return srv.last_seen, srv.bye_at


def app_status():
    if not _APP['status']:
        return {'connected': False}
    return _APP['status']()


def app_action(body):
    if not _APP['action']:
        raise AppNotConnected('Aplikasi utama tidak terhubung. Buka tampilan ini lewat tombol "Tampilan baru" di aplikasi.')
    if not isinstance(body, dict) or not isinstance(body.get('action'), str):
        raise ValueError('Permintaan tidak valid.')
    return _APP['action'](body)


# ---------------------------------------------------------------- server
class _Handler(BaseHTTPRequestHandler):
    server_version = 'SoundOnWeb'

    def log_message(self, *_):
        pass

    def _send(self, code, body, ctype='application/json; charset=utf-8'):
        data = body.encode('utf-8') if isinstance(body, str) else body
        self.send_response(code)
        self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(data)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.send_header('Referrer-Policy', 'no-referrer')
        self.send_header('Content-Security-Policy',
                         "default-src 'self'; style-src 'self' 'unsafe-inline'; script-src 'self' 'unsafe-inline'; "
                         "img-src 'self' data: https:; connect-src 'self'; frame-ancestors 'none'")
        self.end_headers()
        self.wfile.write(data)

    def _allowed(self, query):
        host = self.headers.get('Host', '')
        if host not in ('127.0.0.1:%d' % self.server.server_port, 'localhost:%d' % self.server.server_port):
            return False
        token = self.headers.get('X-Token') or (query.get('t') or [''])[0]
        return secrets.compare_digest(token, self.server.token)

    def do_GET(self):
        url = urlsplit(self.path)
        q = parse_qs(url.query)
        if not self._allowed(q):
            return self._send(403, '{"error":"forbidden"}')
        self.server.last_seen = time.time()
        try:
            if url.path == '/':
                import webui_page
                html = webui_page.PAGE.replace('__TOKEN__', self.server.token).replace('__THEME__', web_theme())
                return self._send(200, html, 'text/html; charset=utf-8')
            if url.path == '/api/overview':
                plat = (q.get('platform') or ['Semua Platform'])[0]
                return self._send(200, json.dumps(overview((q.get('month') or [None])[0], plat), ensure_ascii=False))
            if url.path == '/api/accounts':
                plat = (q.get('platform') or ['Semua Platform'])[0]
                return self._send(200, json.dumps(accounts_page((q.get('month') or [None])[0], plat), ensure_ascii=False))
            if url.path == '/api/songs':
                return self._send(200, json.dumps(songs_page(), ensure_ascii=False))
            if url.path == '/api/royalty':
                return self._send(200, json.dumps(royalty_page((q.get('cur') or [None])[0]), ensure_ascii=False))
            if url.path == '/api/analytics':
                plat = (q.get('platform') or ['Semua Platform'])[0]
                return self._send(200, json.dumps(analytics_page((q.get('month') or [None])[0], plat), ensure_ascii=False))
            if url.path == '/api/inventory':
                return self._send(200, json.dumps(inventory_page(), ensure_ascii=False))
            if url.path == '/api/owners':
                return self._send(200, json.dumps(owners_page((q.get('month') or [None])[0]), ensure_ascii=False))
            if url.path == '/api/countries':
                plat = (q.get('platform') or ['Semua Platform'])[0]
                return self._send(200, json.dumps(countries_page((q.get('month') or [None])[0], plat), ensure_ascii=False))
            if url.path == '/api/distributors':
                return self._send(200, json.dumps(distributors_page(), ensure_ascii=False))
            if url.path == '/api/notices':
                return self._send(200, json.dumps(notices_page(), ensure_ascii=False))
            if url.path == '/api/compare':
                try:
                    days = int((q.get('days') or ['28'])[0])
                except ValueError:
                    days = 28
                return self._send(200, json.dumps(compare_page(days), ensure_ascii=False))
            if url.path == '/api/settings':
                return self._send(200, json.dumps(settings_page(self.server.app_version), ensure_ascii=False))
            if url.path == '/api/daily':
                try:
                    days = int((q.get('days') or ['14'])[0])
                except ValueError:
                    days = 14
                try:
                    return self._send(200, json.dumps(daily_page((q.get('id') or [None])[0], days), ensure_ascii=False))
                except ValueError as exc:
                    return self._send(404, json.dumps({'error': str(exc)}, ensure_ascii=False))
            if url.path == '/api/meta':
                accts = load_accounts(active_distributor())
                cur = date.today().strftime('%Y-%m')
                synced = sum(1 for a in accts if month_record(a, cur, 'Semua Platform'))
                return self._send(200, json.dumps({'months': available_months(), 'stamp': data_stamp(),
                                                   'version': self.server.app_version,
                                                   'account_count': len(accts), 'synced_count': synced},
                                                  ensure_ascii=False))
            if url.path == '/api/stamp':
                return self._send(200, json.dumps({'stamp': data_stamp()}))
            if url.path == '/api/upload':
                return self._send(200, json.dumps(upload_state(), ensure_ascii=False))
            if url.path == '/api/app':
                return self._send(200, json.dumps(app_status(), ensure_ascii=False))
        except Exception as exc:          # jangan sampai jendela kosong tanpa penjelasan
            return self._send(500, json.dumps({'error': str(exc)[:300]}))
        return self._send(404, '{"error":"not found"}')

    def do_POST(self):
        # Hanya token di HEADER (bukan ?t=): halaman lain tidak bisa mengirim header khusus tanpa izin CORS.
        url = urlsplit(self.path)
        if url.path == '/api/bye':
            # navigator.sendBeacon saat jendela ditutup: tidak bisa mengirim header, jadi token lewat ?t=.
            # Hanya mencatat waktu; aplikasi memutuskan sendiri (dan hanya bila tidak ada permintaan baru).
            if not self._allowed(parse_qs(url.query)):
                return self._send(403, '{"error":"forbidden"}')
            self.server.bye_at = time.time()
            return self._send(204, b'')
        if not self._allowed({}) or self.headers.get('Content-Type', '').split(';')[0] != 'application/json':
            return self._send(403, '{"error":"forbidden"}')
        self.server.last_seen = time.time()
        try:
            n = int(self.headers.get('Content-Length') or 0)
        except ValueError:
            n = 0
        if n <= 0 or n > 8192:
            return self._send(400, '{"error":"bad request"}')
        try:
            body = json.loads(self.rfile.read(n).decode('utf-8'))
            if url.path == '/api/settings':
                saved = save_settings(body)
                return self._send(200, json.dumps({'ok': True, 'saved': saved}))
            if url.path == '/api/action':
                result = app_action(body) or {}
                return self._send(200, json.dumps(dict(result, ok=True), ensure_ascii=False))
        except AppNotConnected as exc:
            return self._send(503, json.dumps({'error': str(exc)[:300]}, ensure_ascii=False))
        except TimeoutError as exc:
            return self._send(504, json.dumps({'error': str(exc)[:300]}, ensure_ascii=False))
        except ValueError as exc:
            return self._send(400, json.dumps({'error': str(exc)[:200]}, ensure_ascii=False))
        except Exception as exc:
            return self._send(500, json.dumps({'error': str(exc)[:300]}))
        return self._send(404, '{"error":"not found"}')


_server = [None]


def start_server(app_version=''):
    """Jalankan server sekali per proses (thread latar). Mengembalikan URL lengkap dengan token."""
    if _server[0] is None:
        srv = ThreadingHTTPServer(('127.0.0.1', 0), _Handler)
        srv.daemon_threads = True
        srv.token = secrets.token_urlsafe(24)
        srv.app_version = app_version
        srv.last_seen = None
        srv.bye_at = None
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        _server[0] = srv
    srv = _server[0]
    return 'http://127.0.0.1:%d/?t=%s' % (srv.server_port, srv.token)


def chrome_path():
    candidates = [os.path.expandvars(p) for p in (
        r'%ProgramFiles%\Google\Chrome\Application\chrome.exe',
        r'%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe',
        r'%LocalAppData%\Google\Chrome\Application\chrome.exe')]
    return next((p for p in candidates if os.path.isfile(p)), None)


def open_window(app_version=''):
    """Buka tampilan baru di jendela aplikasi Chrome (profil terpisah, tanpa bilah alamat)."""
    url = start_server(app_version)
    chrome = chrome_path()
    if chrome:
        prof = os.path.join(BASE, 'WebUI_Profile')
        os.makedirs(prof, exist_ok=True)
        # Tanpa perlambatan saat diperkecil: halaman tetap memberi kabar ke aplikasi (lihat activity()).
        subprocess.Popen([chrome, '--user-data-dir=' + prof, '--app=' + url, '--window-size=1440,900',
                          '--no-first-run', '--no-default-browser-check',
                          '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
                          '--disable-backgrounding-occluded-windows'] + list(LEAN_CHROME_FLAGS),
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        webbrowser.open(url)
    return url


if __name__ == '__main__':
    import sys
    import time
    u = start_server()
    print(u, flush=True)
    if '--no-open' not in sys.argv:
        open_window()
    try:
        while True:
            time.sleep(3600)
    except KeyboardInterrupt:
        pass
