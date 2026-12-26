"""Sinkron otomatis Streams & Pendengar dari halaman Analytics SoundOn.

Untuk setiap akun (berurutan, satu per satu):
  1. Pakai Chrome akun yang sedang terbuka, atau buka Chrome profil akun itu
     (diperkecil) bila tertutup dan pengaturan mengizinkan.
  2. Buka https://www.soundon.global/library/analytics?startTime=..&endTime=..[&store=..]
  3. Pastikan rentang tanggal yang tampil di SoundOn sesuai permintaan.
  4. Baca kartu Streams dan Listeners/Pendengar (hanya membaca halaman yang tampil;
     tidak memakai API privat, tidak mengubah apa pun di SoundOn).
  5. Tutup tab yang dibuka, dan tutup Chrome bila Chrome itu dibuka oleh sinkron.

Modul ini tidak menyentuh Tkinter. Hasil dikirim lewat callback; aplikasi
menyimpannya di thread utama.
"""
import copy
import json
import os
import re
import subprocess
import threading
import time
import urllib.parse

import transactions as TX
from datetime import date, datetime, timedelta

ANALYTICS_URL = 'https://www.soundon.global/library/analytics'
ROYALTY_URL = 'https://www.soundon.global/library/royalty'
LOGIN_URL = 'https://www.soundon.global/login?lang=id&region=ID'
# Halaman SoundOn yang mengalihkan ke /login bila sesi akun sudah habis.
LOGIN_CHECK_URL = 'https://www.soundon.global/library/login-after?lang=id&region=ID'
# Keadaan formulir login SoundOn (tab "Melalui Email"): formulir tampil, pesan galat, atau verifikasi.
LOGIN_STATE_JS = r"""() => {
  const vis = e => { if (!e) return false; const r = e.getBoundingClientRect(); const s = getComputedStyle(e);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const form = [...document.querySelectorAll('input[name="username"], input[type="email"]')].some(vis);
  let error = '';
  for (const e of document.querySelectorAll('.semi-form-field-error-message, .semi-toast-content, [role="alert"]')) {
    const t = (e.innerText || '').trim();
    if (t && vis(e)) { error = t; break; }
  }
  const captcha = [...document.querySelectorAll('[id*="captcha" i], [class*="captcha" i], [class*="verify-wrap" i], ' +
    'iframe[src*="verif" i], iframe[src*="captcha" i]')].some(vis);
  return { form, error: error.slice(0, 200), captcha };
}"""


def is_login_url(url):
    """True bila halaman ini halaman login SoundOn (bukan /library/login-after)."""
    path = (urllib.parse.urlsplit(url or '').path or '').lower().rstrip('/')
    return path.endswith('/login') or path.endswith('/signin') or path.endswith('/sign-in')
# Halaman promosi paket SoundOn ("Plans that grow with your career") — bukan data; ditutup/dilewati.
UPGRADE_URL = re.compile(r'/(pricing|plans?|upgrade|subscriptions?|membership|premium)(?:[/?#]|$)', re.I)
UPGRADE_TEXT = re.compile(r'plans that grow with your career|paket yang tumbuh', re.I)
PROMO_SKIPS = 2           # berapa kali halaman promosi paket dilewati (buka ulang tujuan) sebelum menyerah
MAX_ARTISTS = 12          # batas artis per akun agar satu putaran tidak terlalu lama
REGION_WAIT = 15          # detik maksimum menunggu grafik wilayah satu artis yang punya Streams

# Baris artis di tab "Artists" Analytics: nama + tombol/tautan "View Insights".
ARTIST_ROWS_JS = r"""() => {
  const label = /^(view insights|lihat insights?|lihat wawasan|lihat analitik)$/i;
  const visible = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const rows = [...document.querySelectorAll('tbody tr, [role=row]')].filter(visible);
  const out = [];
  rows.forEach((r, i) => {
    const btn = [...r.querySelectorAll('a,button,span,div')].find(e => label.test((e.textContent || '').trim()));
    if (!btn) return;
    const cell = r.querySelector('td,[role=cell]');
    const lines = ((cell ? cell.innerText : r.innerText) || '').split('\n').map(t => t.trim()).filter(Boolean);
    const link = btn.closest('a');
    // Nilai kolom "Streams" baris ini (bila tabel punya judul kolom itu) agar artis
    // yang 0 Streams bisa dilewati tanpa membuka halaman insights-nya.
    let streams = null;
    const table = r.closest('table');
    const heads = table ? [...table.querySelectorAll('thead th')]
                        : [...document.querySelectorAll('[role=columnheader]')];
    const col = heads.findIndex(h => /^streams?\b/i.test((h.innerText || '').trim()));
    const cells = [...r.querySelectorAll(':scope > td, [role=cell]')];
    if (col >= 0 && cells[col]) streams = (cells[col].innerText || '').trim().split('\n')[0] || null;
    // Baris pertama sel sering huruf avatar ("C"); ambil teks pertama yang benar-benar nama.
    const name = lines.find(t => t.length > 1 && !/^[\d.,%#\s]+$/.test(t) && !label.test(t)) || lines[0] || '';
    out.push({index: out.length, name, href: link ? link.href : null, streams});
  });
  return out;
}"""
# Tab "Artists" di halaman Analytics. Teks yang sama bisa juga ada di menu samping SoundOn (sering
# tersembunyi) — dulu itu yang terklik sehingga klik macet ("Locator.click: Timeout"). Pilih elemen yang
# terlihat, bukan di menu/navigasi, utamakan yang berperan sebagai tab; klik lewat DOM (tidak terhalang
# lapisan lain). Mengembalikan jumlah kandidat; argumen `pick` memilih kandidat ke-n.
ARTIST_TAB_JS = r"""(pick) => {
  const re = /^(artists?|artis)$/i;
  const vis = el => { const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && s.opacity !== '0'; };
  const inMenu = el => !!el.closest('nav, aside, header, [role=menu], [role=navigation], [class*=menu], [class*=Menu], [class*=sider], [class*=Sider], [class*=sidebar], [class*=Sidebar]');
  const tabby = el => { for (let e = el, i = 0; e && i < 4; e = e.parentElement, i++) {
      if (e.getAttribute && (e.getAttribute('role') === 'tab' || /tab/i.test(String(e.className || '')))) return true; } return false; };
  const all = [...document.querySelectorAll('body *')].filter(el => re.test((el.textContent || '').trim()) && vis(el));
  // Hanya elemen terdalam (yang tidak membungkus kandidat lain).
  const inner = all.filter(el => !all.some(o => o !== el && el.contains(o)));
  const cands = inner.filter(el => !inMenu(el)).sort((a, b) => tabby(b) - tabby(a));
  if (pick === undefined || pick === null) return cands.length;
  const el = cands[pick]; if (!el) return 0;
  el.scrollIntoView({block: 'center'});
  const target = el.closest('[role=tab], button, a, [class*=tab]') || el;
  target.click();
  return cands.length;
}"""

# Klik "View Insights" pada baris artis ke-n (urutan sama dengan ARTIST_ROWS_JS: hanya baris terlihat).
VIEW_INSIGHTS_JS = r"""(n) => {
  const label = /^(view insights|lihat insights?|lihat wawasan|lihat analitik)$/i;
  const visible = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const rows = [...document.querySelectorAll('tbody tr, [role=row]')].filter(visible);
  let k = 0;
  for (const r of rows) {
    const btn = [...r.querySelectorAll('a,button,span,div')].find(e => label.test((e.textContent || '').trim()));
    if (!btn) continue;
    if (k++ === n) { btn.scrollIntoView({block: 'center'}); (btn.closest('a,button') || btn).click(); return true; }
  }
  return false;
}"""

# Tabel tanpa isi ("No data") — dipakai agar tab Artists yang kosong tidak ditunggu lama.
NO_DATA_JS = r"""() => {
  const re = /^(no data|tidak ada data|belum ada data|data tidak tersedia)$/i;
  return [...document.querySelectorAll('body *')].some(el => {
    if (el.children.length > 1 || !re.test((el.innerText || '').trim())) return false;
    const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0;
  });
}"""

# ID "store" SoundOn untuk filter platform. "Semua Platform" = tanpa parameter store.
STORE_IDS = {'Spotify': '1026'}
SUPPORTED_PLATFORMS = ('Semua Platform',) + tuple(STORE_IDS)
# Status yang diulang otomatis sekali di akhir sinkron (opsi retry_failed).
RETRY_STATUSES = ('login', 'lewati', 'gagal')

RANGE_JS = r"""() => {
  const re = /(\d{4}-\d{2}-\d{2})\s*[~–-]\s*(\d{4}-\d{2}-\d{2})/;
  const visible = el => { const r = el.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  for (const el of document.querySelectorAll('input')) {
    if (visible(el) && re.test(el.value || '')) { const m = (el.value).match(re); return [m[1], m[2]]; }
  }
  const nodes = [...document.querySelectorAll('div,span,p,button')].filter(el => el.children.length <= 3);
  for (const el of nodes) {
    const t = (el.innerText || '').trim();
    if (t.length < 40 && re.test(t) && visible(el)) { const m = t.match(re); return [m[1], m[2]]; }
  }
  return null;
}"""

# Jumlah harian dari grafik (bila ECharts tersedia di halaman) untuk angka Streams yang persis.
CHART_SUM_JS = r"""() => {
  try {
    const ec = window.echarts;
    if (!ec || !ec.getInstanceByDom) return null;
    for (const el of document.querySelectorAll('[_echarts_instance_]')) {
      const inst = ec.getInstanceByDom(el);
      if (!inst) continue;
      const bars = (inst.getOption().series || []).filter(s => s.type === 'bar');
      if (!bars.length) continue;
      let sum = 0;
      for (const s of bars) for (const d of (s.data || [])) {
        let v = (d !== null && typeof d === 'object') ? (Array.isArray(d) ? d[d.length - 1] : d.value) : d;
        if (Array.isArray(v)) v = v[v.length - 1];
        const n = Number(v);
        if (isFinite(n)) sum += n;
      }
      return sum;
    }
  } catch (e) {}
  return null;
}"""


# Streams per hari dari grafik Analytics (ECharts): label sumbu X + jumlah semua seri per hari.
CHART_DAILY_JS = r"""() => {
  try {
    const ec = window.echarts;
    if (!ec || !ec.getInstanceByDom) return null;
    const num = d => {
      let v = (d !== null && typeof d === 'object') ? (Array.isArray(d) ? d[d.length - 1] : d.value) : d;
      if (Array.isArray(v)) v = v[v.length - 1];
      const n = Number(v);
      return isFinite(n) ? n : 0;
    };
    const key = d => (d !== null && typeof d === 'object') ? (Array.isArray(d) ? d[0] : (Array.isArray(d.value) ? d.value[0] : null)) : null;
    for (const kind of ['bar', 'line']) {
      for (const el of document.querySelectorAll('[_echarts_instance_]')) {
        const inst = ec.getInstanceByDom(el);
        if (!inst) continue;
        const opt = inst.getOption();
        const series = (opt.series || []).filter(s => s.type === kind);
        if (!series.length) continue;
        const ax = [].concat(opt.xAxis || [])[0] || {};
        let labels = (ax.data || []).map(x => (x !== null && typeof x === 'object') ? x.value : x);
        const values = [];
        series.forEach(s => (s.data || []).forEach((d, i) => {
          values[i] = (values[i] || 0) + num(d);
          if (!labels.length || labels.length <= i) { const k = key(d); if (k !== null) labels[i] = k; }
        }));
        if (values.length) return {labels: labels.map(x => x === undefined || x === null ? '' : String(x)), values};
      }
    }
  } catch (e) {}
  return null;
}"""

# Ringkas isi grafik ECharts di halaman (untuk catatan bila Stream harian gagal terbaca).
CHART_DIAG_JS = r"""() => {
  try {
    const nodes = document.querySelectorAll('[_echarts_instance_]');
    const ec = window.echarts;
    if (!ec || !ec.getInstanceByDom) return 'echarts global tidak tersedia (' + nodes.length + ' kanvas)';
    const parts = [];
    for (const el of nodes) {
      const inst = ec.getInstanceByDom(el);
      if (!inst) continue;
      const opt = inst.getOption() || {};
      const types = (opt.series || []).map(x => x.type + '(' + ((x.data || []).length) + ')');
      const ax = [].concat(opt.xAxis || [])[0] || {};
      const lab = (ax.data || []).slice(0, 2).map(String).join(',');
      if (types.length) parts.push(types.join('+') + (lab ? ' x=[' + lab + '..]' : ''));
    }
    return parts.length ? parts.join(' | ') : 'tidak ada seri bar/line (' + nodes.length + ' kanvas)';
  } catch (e) { return 'gagal baca grafik: ' + e; }
}"""


_MONTHS = {m: i + 1 for i, ms in enumerate(
    [('jan',), ('feb',), ('mar',), ('apr',), ('may', 'mei'), ('jun',), ('jul',), ('aug', 'agu', 'agt'), ('sep',),
     ('oct', 'okt'), ('nov',), ('dec', 'des')]) for m in ms}


def _label_date(text, start, end):
    """Tanggal dari label sumbu grafik (ISO, 12-01, 12/01, 1 Dec, Dec 1, timestamp ms) di dalam start..end."""
    t = str(text).strip()
    m = re.fullmatch(r'(\d{1,2})', t)            # label hanya angka tanggal, mis. "8"
    if m:
        day = int(m.group(1))
        hits = set()
        for y, mo in {(start.year, start.month), (end.year, end.month)}:
            try:
                x = date(y, mo, day)
            except ValueError:
                continue
            if start <= x <= end:
                hits.add(x)
        return hits.pop() if len(hits) == 1 else None
    if re.fullmatch(r'\d{12,13}', t):
        try:
            d = datetime.fromtimestamp(int(t) / 1000).date()
            return d if start <= d <= end else None
        except (ValueError, OSError):
            return None
    cands = []
    m = re.search(r'(\d{4})[-/.](\d{1,2})[-/.](\d{1,2})', t)
    if m:
        cands.append((int(m.group(1)), int(m.group(2)), int(m.group(3))))
    else:
        m = re.fullmatch(r'(\d{1,2})[-/.](\d{1,2})', t)
        if m:
            a, b = int(m.group(1)), int(m.group(2))
            for y in {start.year, end.year}:
                cands += [(y, a, b), (y, b, a)]
        else:
            m = re.fullmatch(r'(\d{1,2})\s*([A-Za-z]{3})[a-z]*\.?', t) or re.fullmatch(r'([A-Za-z]{3})[a-z]*\.?\s*(\d{1,2})', t)
            if m:
                day, mon = (m.group(1), m.group(2)) if m.group(1).isdigit() else (m.group(2), m.group(1))
                mo = _MONTHS.get(mon.lower())
                if mo:
                    for y in {start.year, end.year}:
                        cands.append((y, mo, int(day)))
    hits = set()
    for y, mo, d in cands:
        try:
            x = date(y, mo, d)
        except ValueError:
            continue
        if start <= x <= end:
            hits.add(x)
    return hits.pop() if len(hits) == 1 else None


def _ymd8(t, start, end):
    try:
        d = date(int(t[:4]), int(t[4:6]), int(t[6:]))
    except ValueError:
        return None
    return d if start <= d <= end else None


def _any_day(v):
    """Nilai -> date TANPA batas rentang (dipakai saat deret angka sudah cocok dgn Streams). None bila bukan tanggal."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)) and float(v).is_integer():
        iv = int(v)
        t = str(abs(iv))
        if len(t) == 8:
            try:
                return date(int(t[:4]), int(t[4:6]), int(t[6:]))
            except ValueError:
                return None
        for scale in (1000.0, 1.0):
            try:
                d = datetime.utcfromtimestamp(iv / scale).date()
            except (ValueError, OSError, OverflowError):
                continue
            if 2000 <= d.year <= 2100:
                return d
        return None
    if isinstance(v, str):
        t = v.strip().replace('T', ' ').split(' ')[0]
        if re.fullmatch(r'\d{8}', t):
            try:
                return date(int(t[:4]), int(t[4:6]), int(t[6:]))
            except ValueError:
                return None
        for fmt in ('%Y-%m-%d', '%Y/%m/%d', '%Y.%m.%d'):
            try:
                return datetime.strptime(t, fmt).date()
            except ValueError:
                pass
    return None


def _as_day(v, start, end):
    """Nilai apa pun -> date dalam start..end, atau None. Menerima ISO, 'YYYY-MM-DD HH:MM', epoch ms/dtk, '8', '1 Des'."""
    if v is None or isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        if float(v).is_integer():
            iv = int(v)
            if len(str(abs(iv))) == 8:            # YYYYMMDD, mis. 20251201
                d = _ymd8(str(iv), start, end)
                if d:
                    return d
        n = float(v)
        for scale in (1000.0, 1.0):               # epoch milidetik lalu detik
            try:
                d = datetime.utcfromtimestamp(n / scale).date()
            except (ValueError, OSError, OverflowError):
                continue
            if start <= d <= end:
                return d
        if float(v).is_integer():
            return _label_date(str(int(v)), start, end)
        return None
    t = str(v).strip()
    if not t:
        return None
    if re.fullmatch(r'\d{8}', t):                  # "20251201"
        d = _ymd8(t, start, end)
        if d:
            return d
    t = t.replace('T', ' ').split(' ')[0]          # buang bagian jam bila ada
    d = _label_date(t, start, end)
    if d:
        return d
    try:
        d = date.fromisoformat(t)
        return d if start <= d <= end else None
    except ValueError:
        return None


def _iter_lists(obj, depth=0):
    """Hasilkan setiap list di dalam struktur JSON (rekursif, batas kedalaman)."""
    if depth > 8:
        return
    if isinstance(obj, list):
        yield obj
        for x in obj:
            yield from _iter_lists(x, depth + 1)
    elif isinstance(obj, dict):
        for x in obj.values():
            yield from _iter_lists(x, depth + 1)


def _to_num(v):
    """int/float atau teks angka ('1234', '1,234', '1234.0') -> float; selain itu None (bool & tanggal ditolak)."""
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        t = v.strip().replace(',', '')
        if re.fullmatch(r'\d{1,12}(\.\d+)?', t):
            return float(t)
    return None


_STREAM_HINT = re.compile(r'stream|play|count|value|total|num|listen|vv|pv', re.I)
_DATE_HINT = re.compile(r'date|day|time|ts|label|x|period', re.I)


def _daily_candidates(data, start, end, streams):
    """Kumpulkan (skor, {tanggal: nilai}) dari satu objek JSON yang jumlah hariannya ≈ streams."""
    out = []
    tol = max(1.0, streams * 0.06)
    days_n = (end - start).days + 1
    for lst in _iter_lists(data):
        n = len(lst)
        if n < 2 or n > 70:
            continue
        # Bentuk A: daftar objek. Cocokkan deret angka ke Streams, lalu JUMLAHKAN per tanggal
        # (satu akun bisa punya banyak artis -> banyak baris per hari; dashboard = total per hari).
        if all(isinstance(x, dict) for x in lst):
            keys = set().union(*[set(x.keys()) for x in lst])
            date_keys = [k for k in keys if all(_any_day(x.get(k)) for x in lst)]
            num_keys = [k for k in keys if k not in date_keys and all(_to_num(x.get(k)) is not None for x in lst)]
            for nk in num_keys:
                tot = sum(_to_num(x[nk]) for x in lst)
                if abs(tot - streams) > tol:
                    continue
                mapping = None
                for dk in date_keys:                # tanggal apa adanya (tanpa batas rentang), digabung per hari
                    agg = {}
                    for x in lst:
                        agg[_any_day(x[dk])] = agg.get(_any_day(x[dk]), 0) + _to_num(x[nk])
                    if 2 <= len(agg) <= 70:
                        mapping = {d.isoformat(): int(round(v)) for d, v in sorted(agg.items())}
                        break
                if mapping is None and not date_keys and n == days_n:  # tak ada kolom tanggal & panjang pas: urut dari tanggal mulai
                    vals = [_to_num(x[nk]) for x in lst]
                    mapping = {(start + timedelta(days=i)).isoformat(): int(round(v)) for i, v in enumerate(vals)}
                if mapping:
                    score = abs(tot - streams) - (1 if _STREAM_HINT.search(str(nk)) else 0) * tol * 0.5
                    out.append((score, mapping))
        # Bentuk B: deret angka murni; pasangkan dengan deret tanggal sepanjang sama (tanpa batas rentang).
        elif all(_to_num(x) is not None for x in lst):
            vals = [_to_num(x) for x in lst]
            tot = sum(vals)
            if abs(tot - streams) > tol:
                continue
            mapping = None
            for other in _iter_lists(data):
                if len(other) != n or other is lst:
                    continue
                days = [_any_day(x) for x in other]
                if all(days) and len(set(days)) == n:
                    mapping = {d.isoformat(): int(round(v)) for d, v in zip(days, vals)}
                    break
            if mapping is None and n == days_n:  # tak ada deret tanggal: urut dari tanggal mulai (panjang pas)
                mapping = {(start + timedelta(days=i)).isoformat(): int(round(v)) for i, v in enumerate(vals)}
            if mapping:
                out.append((abs(tot - streams), mapping))
    return out


def daily_by_group_from_json(texts, start, end, total):
    """{label_artis: {tanggal: streams}} dari JSON berbentuk baris {grup, tanggal, nilai}; None bila tak ada.
    Dipilih pengelompokan yang jumlah totalnya ≈ total akun dan menghasilkan 2..200 grup."""
    if not total:
        return None
    tol = max(2.0, total * 0.08)
    best = None  # (selisih, -jumlah_grup, mapping)
    for txt in texts:
        try:
            data = json.loads(txt)
        except (ValueError, TypeError):
            continue
        for lst in _iter_lists(data):
            if len(lst) < 4 or not all(isinstance(x, dict) for x in lst):
                continue
            keys = set().union(*[set(x.keys()) for x in lst])
            date_keys = [k for k in keys if all(_any_day(x.get(k)) for x in lst)]
            num_keys = [k for k in keys if k not in date_keys and all(_to_num(x.get(k)) is not None for x in lst)]
            if not date_keys or not num_keys:
                continue
            for dk in date_keys:
                for nk in num_keys:
                    gtot = sum(_to_num(x[nk]) for x in lst)
                    if abs(gtot - total) > tol:
                        continue
                    for gk in keys:
                        if gk == dk or gk == nk:
                            continue
                        if any(x.get(gk) is None for x in lst):
                            continue
                        groups = {}
                        for x in lst:
                            lab = str(x.get(gk))
                            d = _any_day(x.get(dk)).isoformat()
                            groups.setdefault(lab, {})
                            groups[lab][d] = groups[lab].get(d, 0) + _to_num(x[nk])
                        ng = len(groups)
                        if not (2 <= ng <= 200):
                            continue
                        cand = (abs(gtot - total), -ng,
                                {lab: {d: int(round(v)) for d, v in days.items()} for lab, days in groups.items()})
                        if best is None or cand[:2] < best[:2]:
                            best = cand
    return best[2] if best else None


def group_report(texts, start, end, total):
    """Ringkasan bentuk data pengelompokan (untuk catatan bila per-artis gagal)."""
    found = []
    for txt in texts:
        try:
            data = json.loads(txt)
        except (ValueError, TypeError):
            continue
        for lst in _iter_lists(data):
            if len(lst) < 4 or not all(isinstance(x, dict) for x in lst):
                continue
            keys = set().union(*[set(x.keys()) for x in lst])
            date_keys = [k for k in keys if all(_any_day(x.get(k)) for x in lst)]
            num_keys = [k for k in keys if k not in date_keys and all(_to_num(x.get(k)) is not None for x in lst)]
            if date_keys and num_keys:
                cats = [k for k in keys if k not in date_keys and k not in num_keys]
                found.append('n=%d tgl=%s nilai=%s grup=%s' % (len(lst), ','.join(date_keys), ','.join(num_keys), ','.join(cats) or '-'))
    return ' | '.join(found[:5]) if found else 'tak ada baris berkolom tanggal+nilai'


def daily_from_json(texts, start, end, streams):
    """{'YYYY-MM-DD': streams} dari badan JSON yang ditangkap halaman Analytics; None bila tidak ada yang cocok."""
    if not streams:
        return None
    best = None
    for txt in texts:
        try:
            data = json.loads(txt)
        except (ValueError, TypeError):
            continue
        for score, mapping in _daily_candidates(data, start, end, streams):
            if best is None or score < best[0]:
                best = (score, mapping)
    return best[1] if best else None


def _daily_report(texts, start, end, streams):
    """Ringkasan bentuk data untuk catatan: deret yang panjang & jumlahnya paling mendekati Streams."""
    cands = []
    parsed = 0
    for txt in texts:
        try:
            data = json.loads(txt)
        except (ValueError, TypeError):
            continue
        parsed += 1
        for lst in _iter_lists(data):
            n = len(lst)
            if n < 2 or n > 70:
                continue
            if all(isinstance(x, dict) for x in lst):
                keys = set().union(*[set(x.keys()) for x in lst]) if lst else set()
                for k in keys:
                    vals = [_to_num(x.get(k)) for x in lst]
                    if all(v is not None for v in vals):
                        cands.append((n, sum(vals), str(k)))
            elif all(_to_num(x) is not None for x in lst):
                cands.append((n, sum(_to_num(x) for x in lst), '[]'))
    if not cands:
        return 'JSON diparse %d, tak ada deret angka (data harian mungkin bukan JSON)' % parsed
    cands.sort(key=lambda c: abs(c[1] - streams))
    tops = '; '.join('len=%d sum=%d%s(%s)' % (n, round(tot), '≈' if abs(tot - streams) <= max(1, streams * 0.06) else '', k)
                     for n, tot, k in cands[:5])
    return 'Streams=%d · kandidat: %s' % (streams, tops)


def daily_from_chart(chart, start, end):
    """{'YYYY-MM-DD': streams} dari hasil CHART_DAILY_JS; None bila tanggal tidak bisa dipastikan."""
    if not chart or not isinstance(chart.get('values'), list):
        return None
    values = [int(round(v or 0)) for v in chart['values']]
    labels = list(chart.get('labels') or [])
    days = (end - start).days + 1
    if not values or days <= 0:
        return None
    out = {}
    parsed = [_label_date(x, start, end) for x in labels[:len(values)]] if len(labels) >= len(values) else []
    if parsed and all(parsed) and len(set(parsed)) == len(parsed):
        for d, v in zip(parsed, values):
            out[d.isoformat()] = v
    elif len(values) == days:              # satu batang per hari, berurutan dari tanggal mulai
        for i, v in enumerate(values):
            out[(start + timedelta(days=i)).isoformat()] = v
    else:
        return None
    return out


CARD_JS = r"""(labels) => {
  // Cadangan bila struktur kartu SoundOn berubah: cari label persis (mis. "Streams")
  // lalu angka di kartu yang sama. Kartu ringkasan muncul sebelum tabel lagu.
  const num = /^[\d.,]+\s*(K|M|B|rb|jt|ribu|juta)?$/i;
  const leaves = el => [...el.querySelectorAll('*')].filter(x => x.children.length === 0);
  for (const lab of labels) {
    for (const el of leaves(document.body)) {
      if (el.textContent.trim() !== lab || el.closest('th,thead,table')) continue;
      let card = el.parentElement;
      for (let k = 0; k < 2 && card; k++, card = card.parentElement) {
        const hit = leaves(card).map(x => x.textContent.trim()).find(t => num.test(t));
        if (hit) return hit;
      }
    }
  }
  return null;
}"""
CARD_LABELS = {'streams': ['Streams'], 'listeners': ['Listeners', 'Pendengar']}

# Diagnostik: kumpulkan SEMUA kartu ringkasan (label + angka) yang terlihat di halaman,
# supaya kita tahu metrik apa saja yang ditampilkan SoundOn (Saves, TikTok, dll.).
ALL_CARDS_JS = r"""() => {
  const num = /^[\d.,]+\s*(K|M|B|rb|jt|ribu|juta|%)?$/i;
  const isNum = t => num.test(t) && /\d/.test(t);
  const leaves = el => [...el.querySelectorAll('*')].filter(x => x.children.length === 0 && x.textContent.trim());
  const out = []; const seen = new Set();
  for (const el of leaves(document.body)) {
    const t = el.textContent.trim();
    if (!isNum(t) || el.closest('th,thead,table')) continue;
    let card = el.parentElement, label = '';
    for (let k = 0; k < 3 && card && !label; k++, card = card.parentElement) {
      for (const x of leaves(card)) {
        const lt = x.textContent.trim();
        if (x !== el && lt && lt.length <= 28 && !isNum(lt) && /[A-Za-z]/.test(lt)) { label = lt; break; }
      }
    }
    if (!label) continue;
    const key = label + '=' + t;
    if (seen.has(key)) continue; seen.add(key);
    out.push({label, value: t});
    if (out.length >= 40) break;
  }
  return out;
}"""

# kata kunci metrik yang kita cari di badan JSON mentah (untuk diagnostik + penangkapan nanti)
_METRIC_HINTS = ('stream', 'listener', 'pendengar', 'save', 'disimpan', 'like', 'suka',
                 'view', 'tampilan', 'video', 'follow', 'revenue', 'earning', 'royalt',
                 'balance', 'saldo', 'income', 'store', 'platform', 'spotify', 'apple',
                 'youtube', 'tiktok', 'amount', 'count', 'total')

def metrics_report(texts, limit=60):
    """Ringkas angka bertanda-nama di badan JSON mentah: 'kunci=nilai' untuk kunci yang
    cocok kata kunci metrik. Membantu melihat data apa yang sebenarnya dikirim SoundOn."""
    found = {}
    def walk(obj, path=''):
        if len(found) >= limit:
            return
        if isinstance(obj, dict):
            for k, v in obj.items():
                kl = str(k).lower()
                if isinstance(v, (int, float)) and not isinstance(v, bool):
                    if any(h in kl for h in _METRIC_HINTS):
                        found.setdefault(str(k), v)
                else:
                    walk(v, kl)
        elif isinstance(obj, list):
            for v in obj[:8]:
                walk(v, path)
    for t in texts:
        if len(found) >= limit:
            break
        try:
            walk(json.loads(t))
        except Exception:
            continue
    return found


def _ep_path(url):
    try:
        p = urllib.parse.urlsplit(url)
        return p.path or url[:80]
    except Exception:
        return str(url)[:80]


def endpoint_report(urls, texts, limit=60):
    """Ringkasan tiap endpoint JSON: path + metrik yang ditemukan. Untuk melihat
    sumber data (endpoint) SoundOn dan isinya."""
    out, seen = [], set()
    for u, t in zip(urls, texts):
        path = _ep_path(u)
        if path in seen:
            continue
        try:
            json.loads(t)
        except Exception:
            continue
        seen.add(path)
        mr = metrics_report([t], limit=20)
        out.append((path, mr))
        if len(out) >= limit:
            break
    return out


def keep_latest_dump(path):
    """Hapus rekaman lama milik akun yang sama (nama sama persis + stempel waktu); sisakan `path`.
    Dulu setiap sinkron menambah satu berkas per akun sehingga folder diagnostics terus membesar."""
    folder, name = os.path.split(path)
    m = re.match(r'^(.*_)\d{8}-\d{6}\.json$', name)
    if not m:
        return
    pat = re.compile('^' + re.escape(m.group(1)) + r'\d{8}-\d{6}\.json$')
    try:
        for other in os.listdir(folder):
            if other != name and pat.match(other):
                try:
                    os.remove(os.path.join(folder, other))
                except OSError:
                    pass
    except OSError:
        pass


def _lean_flags():
    """Opsi Chrome hemat ruang (profil akun tetap kecil). Kosong bila modul tidak tersedia."""
    try:
        from disk_cleanup import LEAN_CHROME_FLAGS
        return list(LEAN_CHROME_FLAGS)
    except Exception:
        return []


def dump_endpoints(urls, texts, path, max_body=40000):
    """Tulis semua endpoint JSON (URL + isi) ke satu berkas, untuk dipetakan ke aplikasi."""
    items = []
    for u, t in zip(urls, texts):
        body = t if len(t) <= max_body else t[:max_body] + '…(terpotong)'
        try:
            parsed = json.loads(t)
            keys = list(parsed.keys()) if isinstance(parsed, dict) else ['(list)']
        except Exception:
            keys = ['(bukan JSON)']
        items.append({'url': u, 'len': len(t), 'keys': keys[:40], 'body': body})
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
    return len(items)


# Peta ID toko SoundOn → nama. Yang pasti: 1026=Spotify, 1028=Apple Music.
# Sisanya diberi label "Toko <id>" sampai dikonfirmasi.
# Peta ID toko → nama, diambil dari /api/renenue/royalty/store/list SoundOn (resmi).
STORE_NAMES = {
    '1': 'TikTok', '2': 'TikTok Music (Resso)', '3': 'Capcut', '4': 'Douyin',
    '5': 'Commercial Music Licensing', '6': 'Soda Music', '7': 'Third Party', '8': 'TikTok Shop',
    '1007': 'Napster', '1008': 'MediaNet', '1012': 'VerveLife', '1013': 'Amazon Music',
    '1025': 'iHeartRadio', '1026': 'Spotify', '1028': 'YouTube Music / Content ID', '1032': 'Deezer',
    '1036': 'Apple Music / iTunes', '1039': 'Tidal', '1041': 'Gracenote', '1042': 'Shazam',
    '1043': 'Triller / 7Digital', '1044': 'YouSee Musik / Telmore Musik', '1052': 'Anghami', '1053': 'KKBox',
    '1058': 'Yandex', '1063': 'ClaroMusica', '1064': 'MusicTime', '1067': 'Zvooq', '1068': 'JioSaavn',
    '1071': 'Q.Sic', '1077': 'Kuack', '1078': 'Pandora', '1079': 'Boomplay Music',
    '1082': 'TouchTunes / PlayNetwork', '1085': 'Music Island', '1086': 'Tencent', '1088': 'BOOM',
    '1089': 'NetEase', '1091': 'Gaana', '1092': 'Joox', '1093': 'TIM', '1094': 'Wynk / Hungama',
    '1095': 'Zed+', '1096': 'Qobuz', '1100': 'Facebook / Instagram story', '1201': 'AWA', '1202': 'Adaptr',
    '1203': 'Genie Music', '1204': 'Line Music', '1205': 'Naver Music / Vibe', '1206': 'Peloton',
    '1209': 'SoundCloud', '1210': 'Trebel', '1220': 'Beatport', '1240': 'FLO Music', '1241': 'Bugs!',
    '1242': 'Melon', '1244': 'Audiomack', '1245': 'Vevo', '1246': 'Juno', '1248': 'ROXI',
    '1250': 'Traxsource', '1251': 'Audible Magic', '1253': 'Fizy', '1257': 'Volumo', '1261': 'Ami',
    '1262': 'Jaxsta', '1263': 'Nightlife', '1264': 'Bleep', '1265': 'Canva', '1267': 'Kikan',
    '1268': 'UtaPass', '1269': 'SnapChat', '1270': 'XITE', '1272': 'Leaplay Music',
}


def store_name(sid):
    sid = str(sid)
    return STORE_NAMES.get(sid, 'Toko %s' % sid)


def read_api_metrics(urls, texts):
    """Baca metrik langsung dari JSON endpoint SoundOn yang tertangkap (lebih andal
    daripada membaca kartu DOM). Mengembalikan dict berisi sebagian dari:
      saves, tiktok_videos, tiktok_views, tiktok_likes, per_store {id: streams}.
    Hanya mengisi kunci yang benar-benar ditemukan."""
    out = {}
    per_store = {}
    for u, t in zip(urls, texts):
        path = _ep_path(u).lower()
        try:
            obj = json.loads(t)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        # Ringkasan streaming (DSP): /api/data/dsp/sum → {"sum":{stream,dailyListener,save}}
        if path.endswith('/dsp/sum'):
            s = obj.get('sum') or {}
            if isinstance(s, dict) and 'save' in s and isinstance(s['save'], (int, float)):
                out['saves'] = int(s['save'])
        # Ringkasan TikTok: /api/data/tt/sum → {"sum":{cv,vv,like,...}}
        elif path.endswith('/tt/sum'):
            s = obj.get('sum') or {}
            if isinstance(s, dict):
                if isinstance(s.get('cv'), (int, float)):
                    out['tiktok_videos'] = int(s['cv'])
                if isinstance(s.get('vv'), (int, float)):
                    out['tiktok_views'] = int(s['vv'])
                if isinstance(s.get('like'), (int, float)):
                    out['tiktok_likes'] = int(s['like'])
        # Tren harian per toko: /api/data/dsp/trend?...&groupField=store_id
        # → {"trend":[{dDate, groupField:"1026", stream, ...}, ...]}
        elif path.endswith('/dsp/trend'):
            trend = obj.get('trend')
            if isinstance(trend, list):
                # hanya pakai bila groupField tampak seperti ID toko (angka), bukan tanggal
                looks_store = any(
                    isinstance(r, dict) and str(r.get('groupField', '')).isdigit()
                    for r in trend[:5])
                if looks_store:
                    agg = {}
                    for r in trend:
                        if not isinstance(r, dict):
                            continue
                        gid = str(r.get('groupField', ''))
                        if not gid.isdigit():
                            continue
                        st = r.get('stream')
                        if isinstance(st, (int, float)):
                            agg[gid] = agg.get(gid, 0) + int(st)
                    if agg:
                        per_store = agg
    if per_store:
        out['per_store'] = per_store
    return out


def read_songs(urls, texts):
    """Ambil daftar lagu per akun dari /api/data/song/list yang tertangkap.
    Mengembalikan list [{songId,albumId,title,version,artist,release,cover,
    stream,listeners,saves,tiktok_videos,tiktok_views,tiktok_likes}], atau None
    bila endpoint lagu tidak ditemukan. Dipilih tangkapan dengan lagu terbanyak."""
    def iv(x):
        try:
            return int(x)
        except Exception:
            return 0
    best = None
    for u, t in zip(urls, texts):
        if not _ep_path(u).lower().endswith('/song/list'):
            continue
        try:
            obj = json.loads(t)
        except Exception:
            continue
        dl = obj.get('dataList') if isinstance(obj, dict) else None
        if not isinstance(dl, list):
            continue
        songs = []
        for r in dl:
            if not isinstance(r, dict):
                continue
            si = r.get('songItem') or {}
            if not isinstance(si, dict):
                si = {}
            # artis utama
            art = ''
            arts = si.get('uniMainArtistObjects')
            if isinstance(arts, list) and arts:
                nm = [x.get('name') or x.get('artistName') for x in arts if isinstance(x, dict)]
                art = ', '.join(n for n in nm if n)
            # cover (URL bertanda-tangan, bisa kedaluwarsa)
            cover = ''
            cu = si.get('coverUrls')
            if isinstance(cu, dict):
                cover = cu.get('origin') or cu.get('large') or cu.get('extraLarge') or ''
            songs.append({
                'songId': str(si.get('songId') or r.get('songId') or ''),
                'albumId': str(si.get('albumId') or ''),
                'title': si.get('title') or si.get('songName') or si.get('name') or '(tanpa judul)',
                'version': si.get('version') or '',
                'artist': art, 'release': si.get('releaseTime') or '', 'cover': cover,
                'stream': iv(r.get('stream')), 'listeners': iv(r.get('dailyListener')),
                'saves': iv(r.get('save')), 'tiktok_videos': iv(r.get('cv')),
                'tiktok_views': iv(r.get('vv')), 'tiktok_likes': iv(r.get('like')),
            })
        if best is None or len(songs) > len(best):
            best = songs
    return best


# Peta groupField -> nama tab (seperti konsol web / halaman royalti SoundOn).
ROYALTY_FIRST_DAY = '2019-01-01'   # awal riwayat yang diminta ke SoundOn
ROYALTY_MONTHS = 12   # rincian royalti per bulan (Toko/Artis/Wilayah) untuk N bulan terakhir


def royalty_months(n, today=None):
    """N bulan terakhir (terbaru dulu) sebagai {m: YYYY-MM, a: awal, b: akhir bulan}."""
    t = today or date.today()
    y, m = t.year, t.month
    out = []
    for _ in range(n):
        nxt = date(y + (m == 12), m % 12 + 1, 1)
        out.append({'m': '%04d-%02d' % (y, m), 'a': '%04d-%02d-01' % (y, m),
                    'b': (nxt - timedelta(days=1)).isoformat()})
        y, m = (y - 1, 12) if m == 1 else (y, m - 1)
    return out


GROUPFIELD_LABELS = {1: 'Toko', 2: 'Trek', 3: 'Album', 4: 'Artis', 5: 'Wilayah',
                     6: 'Jenis royalti', 7: 'Jenis penjualan', 8: 'Subjenis penjualan'}

# JS dijalankan di tab SoundOn (halaman royalti) untuk mengambil SEMUA dimensi rincian
# royalti (Trek/Album/Artis/Wilayah/…) — halaman hanya memuat groupField=1 (Toko).
ROYALTY_FETCH_JS = r"""
async (args) => {
  // Seluruh riwayat royalti: halaman SoundOn hanya memuat 6 bulan terakhir.
  // URL yang direkam diberi penanda #all / #yYYYY (bukan bagian dari permintaan).
  const today=args.today, first=args.first, y0=+first.slice(0,4), y1=+today.slice(0,4);
  const out=[];
  const get=async (q)=>{
    const r=await fetch(q,{credentials:'include',headers:{'accept':'application/json'}});
    const txt=await r.text();
    let j=null; try{j=JSON.parse(txt);}catch(e){}
    const ok=r.status===200 && j && !(j.baseResp && j.baseResp.errorCode);
    return {ok,txt,j};
  };
  const rng=(a,b)=>`filterParams[salesPeriod][startTime]=${a}&filterParams[salesPeriod][endTime]=${b}`+
                     `&filterParams[reportingPeriod][startTime]=${a}&filterParams[reportingPeriod][endTime]=${b}`;
  const list=async (gf,a,b,tag)=>{
    let off=0, total=0; const got=[];
    for (let p=0;p<30;p++){
      const q=`/api/revenue/royalty/list?offset=${off}&count=100&groupField=${gf}&${rng(a,b)}`;
      let res; try{res=await get(q);}catch(e){return false;}
      if(!res.ok) return false;
      got.push({url:location.origin+q+tag,status:200,body:res.txt.slice(0,900000)});
      const rows=(res.j.revenueData||[]).length;
      total=+res.j.total||0; off+=rows;
      if(!rows || off>=total) break;
    }
    out.push(...got);
    return true;
  };
  const trend=async (a,b,tag)=>{
    const q=`/api/revenue/royalty/trend?groupField=1&${rng(a,b)}`;
    let res; try{res=await get(q);}catch(e){return false;}
    if(!res.ok || !res.j.periodData) return false;
    out.push({url:location.origin+q+tag,status:200,body:res.txt.slice(0,900000)});
    return true;
  };
  // Total seluruh riwayat (periode laporan)
  try{
    const q=`/api/revenue/royalty/total?reportingPeriod[startTime]=${first}&reportingPeriod[endTime]=${today}`;
    const res=await get(q);
    if(res.ok) out.push({url:location.origin+q+'#all',status:200,body:res.txt.slice(0,400000)});
  }catch(e){}
  // Tren: satu permintaan; bila ditolak, per tahun.
  if(!(await trend(first,today,'#all'))){
    for(let y=y0;y<=y1;y++) await trend(`${y}-01-01`, y===y1?today:`${y}-12-31`, '#y'+y);
  }
  // Rincian per dimensi: satu rentang; bila ditolak, per tahun.
  for(let gf=1;gf<=8;gf++){
    if(!(await list(gf,first,today,'#all'))){
      for(let y=y0;y<=y1;y++) await list(gf,`${y}-01-01`, y===y1?today:`${y}-12-31`, '#y'+y);
    }
  }
  // Rincian per BULAN streams diputar (Toko/Artis/Wilayah), semua laporan yang memuat bulan itu.
  const t0=Date.now();
  const listM=async (gf,mm)=>{
    let off=0;
    for (let p=0;p<10;p++){
      const q=`/api/revenue/royalty/list?offset=${off}&count=100&groupField=${gf}`+
              `&filterParams[salesPeriod][startTime]=${mm.a}&filterParams[salesPeriod][endTime]=${mm.b}`+
              `&filterParams[reportingPeriod][startTime]=${first}&filterParams[reportingPeriod][endTime]=${today}`;
      let res; try{res=await get(q);}catch(e){return;}
      if(!res.ok) return;
      out.push({url:location.origin+q+'#m'+mm.m,status:200,body:res.txt.slice(0,400000)});
      const rows=(res.j.revenueData||[]).length;
      off+=rows;
      if(!rows || off>=(+res.j.total||0)) break;
    }
  };
  for(const mm of (args.months||[])){
    if(Date.now()-t0>90000) break;
    for(const gf of [1,4,5]) await listM(gf,mm);
  }
  return out;
}
"""


def read_royalty(urls, texts):
    """Baca Rincian Royalti dari endpoint /api/revenue/* yang tertangkap di halaman
    /library/royalty. Mengembalikan dict (atau None bila tidak ada data royalti):
      {currency, total, balance, balance_str, withdrawable, min_withdraw,
       stores:[{id,name,royalty,streams,downloads}], trend:[(YYYY-MM, amount)],
       trend_stores:{YYYY-MM:{nama_toko:amount}},
       breakdowns:{label:[{value,royalty,streams,downloads}]}}."""
    def jload(t):
        try:
            o = json.loads(t)
            return o if isinstance(o, dict) else None
        except Exception:
            return None

    def num(x, X=1000000):
        try:
            return float(x) / (X or 1)
        except Exception:
            return 0.0
    by = {}
    for u, t in zip(urls, texts):
        by.setdefault(_ep_path(u).lower(), []).append((u, t))

    def first(path):
        for suf in by:
            if suf.endswith(path):
                return by[suf][0][1]
        return None
    out = {'currency': 'USD', 'total': 0.0, 'balance': 0.0, 'balance_str': '', 'withdrawable': False,
           'min_withdraw': 0, 'stores': [], 'trend': [], 'trend_stores': {}, 'breakdowns': {}}
    found = False
    # Total + rincian per toko (income saja)
    def tagged(path, tag):
        return [(u, t) for suf, items in by.items() if suf.endswith(path)
                for u, t in items if urllib.parse.urlsplit(u or '').fragment.startswith(tag)]
    tot_all = tagged('/revenue/royalty/total', 'all')
    tot = jload(tot_all[0][1] if tot_all else (first('/revenue/royalty/total') or ''))
    if tot_all and tot:
        out['range'] = 'all'
    store_income = {}
    if tot:
        found = True
        X = tot.get('currencyX') or 1000000
        out['currency'] = tot.get('currency') or 'USD'
        out['total'] = num(tot.get('totalIncome'), X)
        for s in tot.get('storeIncomeList') or []:
            try:
                store_income[str(s.get('storeID'))] = num(s.get('income'), X)
            except Exception:
                pass
    # Per toko lebih kaya (royalty + streams + downloads) dari royalty/list groupField=1
    stores = {}
    for suf, items in by.items():
        if not suf.endswith('/revenue/royalty/list'):
            continue
        for u, t in items:
            if 'groupfield=1' not in (u or '').lower():
                continue
            if urllib.parse.urlsplit(u or '').fragment.startswith('m'):
                continue   # rincian per bulan dibaca terpisah di bawah
            j = jload(t)
            if not j:
                continue
            for r in j.get('revenueData') or []:
                sid = str(r.get('value'))
                X = r.get('currencyX') or 1000000
                stores[sid] = {'id': sid, 'name': store_name(sid), 'royalty': num(r.get('royalty'), X),
                               'streams': int(r.get('streams') or 0), 'downloads': int(r.get('downloads') or 0)}
            if stores:
                found = True
    if stores:
        out['stores'] = sorted(stores.values(), key=lambda x: x['royalty'], reverse=True)
    elif store_income:
        out['stores'] = sorted(({'id': k, 'name': store_name(k), 'royalty': v, 'streams': 0, 'downloads': 0}
                                for k, v in store_income.items()), key=lambda x: x['royalty'], reverse=True)
    # Tren bulanan (jumlah seluruh toko per bulan) + rincian per toko per bulan
    trs = [jload(t) for _, t in (tagged('/revenue/royalty/trend', 'all') or tagged('/revenue/royalty/trend', 'y'))]
    trs = [t for t in trs if t and isinstance(t.get('periodData'), dict)]
    if not trs:
        one = jload(first('/revenue/royalty/trend') or '')
        trs = [one] if one and isinstance(one.get('periodData'), dict) else []
    if trs:
        found = True
        months, tstores = {}, {}
        for tr in trs:
            X = tr.get('currencyX') or 1000000
            for day, stores_map in tr['periodData'].items():
                if not isinstance(stores_map, dict):
                    continue
                mon = str(day)[:7]
                months[mon] = months.get(mon, 0.0) + sum(num(v, X) for v in stores_map.values())
                per = tstores.setdefault(mon, {})
                for sid, v in stores_map.items():
                    nm = store_name(str(sid))
                    per[nm] = per.get(nm, 0.0) + num(v, X)
        out['trend'] = sorted(months.items())
        out['trend_stores'] = tstores
    # Rincian per dimensi (Toko/Trek/Album/Artis/Wilayah/…) dari royalty/list groupField=N
    breakdowns = {}
    # Seluruh riwayat: halaman-halaman #all digabung; cadangan #yYYYY dijumlahkan per nilai.
    full = {}
    for scope in ('all', 'y'):
        for u, t in tagged('/revenue/royalty/list', scope):
            m = re.search(r'groupfield=(\d+)', (u or '').lower())
            j = jload(t)
            if not m or not j:
                continue
            gf = int(m.group(1))
            if scope == 'y' and (gf, 'all') in full:
                continue
            agg = full.setdefault((gf, scope), {})
            for r in j.get('revenueData') or []:
                X = r.get('currencyX') or 1000000
                val = r.get('value')
                name = store_name(str(val)) if gf == 1 else (str(val) if val not in (None, '') else '—')
                g = agg.setdefault(name, {'value': name, 'royalty': 0.0, 'streams': 0, 'downloads': 0,
                                          'id': str(val)})
                g['royalty'] += num(r.get('royalty'), X)
                g['streams'] += int(r.get('streams') or 0)
                g['downloads'] += int(r.get('downloads') or 0)
    for (gf, scope), agg in full.items():
        if agg:
            found = True
            breakdowns[GROUPFIELD_LABELS.get(gf, 'Dimensi %d' % gf)] = sorted(
                agg.values(), key=lambda x: x['royalty'], reverse=True)
            if gf == 1:
                out['stores'] = [{'id': g['id'], 'name': g['value'], 'royalty': g['royalty'],
                                  'streams': g['streams'], 'downloads': g['downloads']} for g in breakdowns['Toko']]
            for g in breakdowns[GROUPFIELD_LABELS.get(gf, 'Dimensi %d' % gf)]:
                g.pop('id', None)
    for suf, items in by.items():
        if not suf.endswith('/revenue/royalty/list'):
            continue
        for u, t in items:
            if urllib.parse.urlsplit(u or '').fragment:
                continue
            m = re.search(r'groupfield=(\d+)', (u or '').lower())
            if not m:
                continue
            gf = int(m.group(1))
            j = jload(t)
            if not j:
                continue
            rows = []
            for r in j.get('revenueData') or []:
                X = r.get('currencyX') or 1000000
                val = r.get('value')
                name = store_name(str(val)) if gf == 1 else (str(val) if val not in (None, '') else '—')
                rows.append({'value': name, 'royalty': num(r.get('royalty'), X),
                             'streams': int(r.get('streams') or 0), 'downloads': int(r.get('downloads') or 0)})
            if rows:
                found = True
                label = GROUPFIELD_LABELS.get(gf, 'Dimensi %d' % gf)
                prev = breakdowns.get(label)
                if any(k[0] == gf for k in full):
                    continue
                if prev is None or len(rows) > len(prev):
                    breakdowns[label] = sorted(rows, key=lambda x: x['royalty'], reverse=True)
    if breakdowns:
        out['breakdowns'] = breakdowns
    # Rincian per bulan streams diputar (#mYYYY-MM) — hanya Toko/Artis/Wilayah.
    monthly = {}
    for suf, items in by.items():
        if not suf.endswith('/revenue/royalty/list'):
            continue
        for u, t in items:
            frag = urllib.parse.urlsplit(u or '').fragment
            mm = re.fullmatch(r'm(\d{4}-\d{2})', frag or '')
            g = re.search(r'groupfield=(\d+)', (u or '').lower())
            j = jload(t)
            if not mm or not g or not j:
                continue
            gf = int(g.group(1))
            label = GROUPFIELD_LABELS.get(gf)
            if label not in ('Toko', 'Artis', 'Wilayah'):
                continue
            agg = monthly.setdefault(mm.group(1), {}).setdefault(label, {})
            for r in j.get('revenueData') or []:
                X = r.get('currencyX') or 1000000
                val = r.get('value')
                name = store_name(str(val)) if gf == 1 else (str(val) if val not in (None, '') else '—')
                row = agg.setdefault(name, {'value': name, 'royalty': 0.0, 'streams': 0})
                row['royalty'] += num(r.get('royalty'), X)
                row['streams'] += int(r.get('streams') or 0)
    if monthly:
        found = True
        out['monthly'] = {m: {lbl: sorted((x for x in d.values() if x['royalty'] or x['streams']),
                                          key=lambda x: x['streams'], reverse=True)[:200]
                              for lbl, d in dims.items()}
                          for m, dims in sorted(monthly.items())}
    # Saldo tersedia
    bal = jload(first('/revenue/balance') or '')
    if bal:
        found = True
        try:
            out['balance'] = float(bal.get('balanceStr') or bal.get('balance') or 0)
        except Exception:
            out['balance'] = float(bal.get('balance') or 0)
        out['balance_str'] = str(bal.get('balanceStr') or '')
        out['withdrawable'] = bool(bal.get('withdrawable'))
        out['min_withdraw'] = bal.get('minimalWithdraw') or 0
        out['currency'] = bal.get('currency') or out['currency']
    return out if found else None


def _fmt_notice_time(v):
    if v in (None, ''):
        return ''
    try:
        n = float(v)
        if n > 1e12:
            n /= 1000.0
        if n > 1e9:
            return datetime.fromtimestamp(n).strftime('%Y-%m-%d %H:%M')
    except (TypeError, ValueError):
        pass
    return str(v)[:19]


# JS dijalankan di dalam tab SoundOn (sudah login) untuk mengambil SELURUH notifikasi
# langsung dari API. Header SoundOn hanya memanggil notice/list dengan filter sempit
# (category=11, isRead=0, count=1) sehingga tak pernah memuat daftar lengkap. Di sini
# kita minta banyak item, tanpa batas isRead, dan menelusuri beberapa kategori/jenis.
NOTICE_FETCH_JS = r"""
async () => {
  const base = '/api/notice/list';
  const knownTypes = [1603,1604,1605,1606,1607,1601,1602,1608,1609,1610];
  const tparam = knownTypes.map((t,i)=>`types[${i}]=${t}`).join('&');
  const cats = [11,1,2,3,4,5,6,7,8,9,10,12,13,14,15];
  const queries = [];
  for (const c of cats) {
    queries.push(`${base}?category=${c}&count=50&offset=0`);        // semua jenis, baca+belum
    queries.push(`${base}?category=${c}&count=50&offset=0&${tparam}`);
  }
  const out = [];
  for (const q of queries) {
    try {
      const r = await fetch(q, {credentials:'include', headers:{'accept':'application/json'}});
      const txt = await r.text();
      out.push({url: location.origin + q, status: r.status, body: (txt||'').slice(0, 800000)});
    } catch (e) {
      out.push({url: q, status: 0, body: '', error: String(e)});
    }
  }
  return out;
}
"""


def _notice_items_from_obj(obj):
    """Ambil daftar item dari satu respons notice/list (toleran variasi field)."""
    if not isinstance(obj, dict):
        return [], 0, 0
    lst = obj.get('noticeList')
    if not isinstance(lst, list):
        lst = obj.get('list') if isinstance(obj.get('list'), list) else []
        if not lst and isinstance(obj.get('data'), dict):
            d = obj['data']
            lst = d.get('noticeList') or d.get('list') or []
    items = []
    for r in lst:
        if not isinstance(r, dict):
            continue

        def pick(keys):
            for k in keys:
                val = r.get(k)
                if isinstance(val, str) and val.strip():
                    return val.strip()
                if isinstance(val, dict):
                    for kk in ('text', 'content', 'value', 'en', 'default', 'enUS', 'en_US'):
                        if isinstance(val.get(kk), str) and val[kk].strip():
                            return val[kk].strip()
            return ''
        title = pick(['title', 'noticeTitle', 'subject', 'name', 'header', 'pushTitle'])
        body = pick(['content', 'text', 'body', 'desc', 'description', 'message', 'summary', 'pushContent'])
        tval = None
        for k in ('createTime', 'create_time', 'time', 'createdAt', 'ctime',
                  'timestamp', 'ts', 'publishTime', 'sendTime', 'updateTime'):
            if r.get(k) not in (None, ''):
                tval = r.get(k)
                break
        read = bool(r.get('isRead') or r.get('read') or (str(r.get('status', '')).lower() == 'read'))
        items.append({'title': title or (body[:40] if body else 'Notifikasi'), 'body': body,
                      'time': _fmt_notice_time(tval), 'read': read,
                      'type': str(r.get('type') or r.get('category') or r.get('noticeType') or '')})
    total = int(obj.get('total') or 0)
    unread = int(obj.get('messageCount') or 0)
    return items, total, unread


def read_notices(urls, texts):
    """Baca & GABUNGKAN notifikasi dari semua respons /api/notice/list yang tertangkap.
    Mengembalikan dict {'total','unread','items':[{title,body,time,read,type}]} atau None
    bila endpoint tidak tertangkap. Item digabung lintas kategori/jenis lalu di-dedupe."""
    seen = False
    merged = []
    seen_keys = set()
    total_max = 0
    unread_max = 0
    for u, t in zip(urls, texts):
        if not _ep_path(u).lower().endswith('/notice/list'):
            continue
        try:
            obj = json.loads(t)
        except Exception:
            continue
        if not isinstance(obj, dict):
            continue
        seen = True
        items, total, unread = _notice_items_from_obj(obj)
        total_max = max(total_max, total)
        unread_max = max(unread_max, unread)
        for it in items:
            key = (it['type'], it['title'], it['body'][:80], it['time'])
            if key in seen_keys:
                continue
            seen_keys.add(key)
            merged.append(it)
    if not seen:
        return None
    # Urutkan terbaru dahulu bila ada waktu.
    merged.sort(key=lambda i: i['time'], reverse=True)
    unread_count = sum(1 for i in merged if not i['read'])
    return {'total': max(total_max, len(merged)),
            'unread': max(unread_max, unread_count),
            'items': merged}


def read_card_fallback(page, kind):
    try:
        return page.evaluate(CARD_JS, CARD_LABELS[kind])
    except Exception:
        return None


def analytics_url(start, end, platform):
    params = {'startTime': start.isoformat(), 'endTime': end.isoformat()}
    store = STORE_IDS.get(platform)
    if store:
        params['store'] = store
    return ANALYTICS_URL + '?' + urllib.parse.urlencode(params)


class SyncStopped(Exception):
    pass


class Syncer:
    """Jalankan di thread latar belakang: Syncer(...).run(accounts)."""

    def __init__(self, *, start, end, platform, open_closed, chrome_path, profile_dir, port_for, ready,
                 read_card, parse_number, on_progress, on_result, should_stop, busy_account=None, log=None,
                 read_balance=None, on_balance=None, read_regions=None, on_region=None, periods=None,
                 retry_failed=False, workers=1, hidden=False, on_transactions=None, on_royalty=None,
                 get_login=None, on_login=None):
        # Login otomatis: get_login(akun) -> (email, kata sandi) atau None; on_login(akun, berhasil, pesan).
        self.get_login, self.on_login = get_login, on_login
        self._login_refused = set()           # akun yang ditolak SoundOn (sandi salah): jangan dicoba ulang
        self._login_lock = threading.Lock()
        self.retry_failed = retry_failed      # ulang sekali akun yang belum berhasil di akhir sinkron
        self.workers = max(1, min(3, int(workers or 1)))   # jumlah Chrome yang dibaca bersamaan
        self.hidden = hidden                  # Chrome sinkron tanpa jendela (lihat _launch)
        self.start, self.end = start, end
        # Beberapa periode sekaligus (mis. bulan ini + bulan lalu). Periode pertama juga dipakai
        # untuk Asal Streams.
        self.periods = list(periods) if periods else [(start, end)]
        self.start, self.end = self.periods[0]
        self.platform = platform if platform in SUPPORTED_PLATFORMS else 'Semua Platform'
        self.open_closed = open_closed
        self.chrome_path, self.profile_dir, self.port_for, self.ready = chrome_path, profile_dir, port_for, ready
        self.read_card, self.parse_number = read_card, parse_number
        self.on_progress, self.on_result, self.should_stop = on_progress, on_result, should_stop
        self.busy_account = busy_account or (lambda a: False)
        raw_log = log or (lambda text: None)
        log_lock = threading.Lock()

        def locked_log(text):
            with log_lock:                    # beberapa Chrome menulis laporan bersamaan
                raw_log(text)
        self.log = locked_log
        self.read_balance, self.on_balance = read_balance, on_balance      # saldo (My Earnings)
        self.read_regions, self.on_region = read_regions, on_region        # asal Streams per artis
        self.on_transactions = on_transactions                             # riwayat transaksi (rekap bulanan)
        self.on_royalty = on_royalty                                       # rincian royalti (per toko, tren, saldo)
        self._diag_left = 2                 # diagnostik lengkap untuk 2 akun pertama (lihat semua data SoundOn)
        self._diag_lock = threading.Lock()

    def _diag_take(self):
        with self._diag_lock:
            if self._diag_left > 0:
                self._diag_left -= 1
                return True
            return False

    # ------------------------------------------------------------ helpers
    def _sleep(self, seconds):
        end = time.time() + seconds
        while time.time() < end:
            if self.should_stop():
                raise SyncStopped()
            self._close_popups()
            time.sleep(0.25)

    # ---- sinkron di latar: tidak membuka jendela/tab yang mengganggu
    def _watch_popups(self, ctx, page):
        """Tab/jendela yang dibuka SoundOn sendiri saat sinkron (mis. halaman paket Upgrade) dicatat
        lalu ditutup di _sleep. Tab milik pengguna tidak disentuh."""
        self._main_page = page
        self._popups = []

        def on_page(p):
            try:
                opener = p.opener()
            except Exception:
                opener = None
            if opener is not None and opener == self._main_page:
                self._popups.append((p, True))           # dibuka halaman sinkron: selalu ditutup
            else:
                self._popups.append((p, False))          # lainnya: ditutup hanya bila halaman paket
        ctx.on('page', on_page)
        self._popup_handler = (ctx, on_page)

    def _unwatch_popups(self):
        ctx, handler = getattr(self, '_popup_handler', (None, None))
        if ctx is not None:
            try:
                ctx.remove_listener('page', handler)
            except Exception:
                pass
        self._popup_handler = (None, None)
        self._close_popups()
        self._popups = []

    def _close_popups(self):
        pending = getattr(self, '_popups', None)
        if not pending:
            return
        keep = []
        for p, ours in pending:
            try:
                if p.is_closed():
                    continue
                upgrade = self._is_upgrade_page(p)
                if upgrade:
                    self._saw_upgrade = True
                if ours or upgrade:
                    p.close()
                    self.log('  jendela tambahan SoundOn%s ditutup otomatis' % (' (paket Upgrade)' if upgrade else ''))
                elif p.url in ('', 'about:blank'):
                    keep.append((p, ours))                 # belum dimuat; periksa lagi nanti
            except Exception:
                pass
        self._popups[:] = keep

    def _new_hidden_window_page(self, browser, ctx):
        """Chrome akun sedang Anda pakai: buka jendela terpisah yang langsung diperkecil, sehingga
        tidak ada tab sinkron yang muncul di jendela Anda."""
        try:
            cdp = browser.new_browser_cdp_session()
            with ctx.expect_page(timeout=8000) as info:
                cdp.send('Target.createTarget', {'url': 'about:blank', 'newWindow': True, 'background': True})
            page = info.value
            self._minimize(page)
            return page
        except Exception:
            return self._new_background_page(browser, ctx)

    def _new_background_page(self, browser, ctx):
        """Tab baru di latar (tidak mengambil fokus jendela Chrome pengguna)."""
        try:
            cdp = browser.new_browser_cdp_session()
            with ctx.expect_page(timeout=8000) as info:
                cdp.send('Target.createTarget', {'url': 'about:blank', 'background': True})
            return info.value
        except Exception:
            return ctx.new_page()

    def _minimize(self, page):
        """Perkecil jendela Chrome yang dibuka sinkron sendiri."""
        try:
            cdp = page.context.new_cdp_session(page)
            wid = cdp.send('Browser.getWindowForTarget')['windowId']
            cdp.send('Browser.setWindowBounds', {'windowId': wid, 'bounds': {'windowState': 'minimized'}})
            cdp.detach()
        except Exception:
            pass

    def _is_upgrade_page(self, page):
        try:
            if UPGRADE_URL.search(urllib.parse.urlsplit(page.url).path or ''):
                return True
            return bool(page.get_by_text(UPGRADE_TEXT).count())
        except Exception:
            return False

    @staticmethod
    def _chrome_user_agent(chrome):
        """User-Agent Chrome biasa untuk versi yang terpasang (folder versi di samping chrome.exe).
        Mode tanpa jendela memakai ini agar SoundOn melihat Chrome yang sama seperti biasa."""
        try:
            folder = os.path.dirname(chrome)
            versions = [d for d in os.listdir(folder) if re.fullmatch(r'\d+\.\d+\.\d+\.\d+', d)]
        except OSError:
            return None
        if not versions:
            return None
        major = max(int(v.split('.')[0]) for v in versions)
        return ('Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/%d.0.0.0 Safari/537.36' % major)

    # ------------------------------------------------------------ login otomatis
    def _restore_window(self, page):
        try:
            cdp = page.context.new_cdp_session(page)
            wid = cdp.send('Browser.getWindowForTarget')['windowId']
            cdp.send('Browser.setWindowBounds', {'windowId': wid, 'bounds': {'windowState': 'normal'}})
            cdp.detach()
            page.bring_to_front()
        except Exception:
            pass

    @staticmethod
    def _session_status(page):
        """Kode HTTP API akun SoundOn dari halaman ini: 401 = belum login, 0 = tidak terbaca."""
        try:
            return int(page.evaluate("""() => fetch('/api/system/basic', {credentials: 'include'})
                .then(r => r.status).catch(() => 0)""") or 0)
        except Exception:
            return 0

    @staticmethod
    def _login_state(page):
        try:
            return page.evaluate(LOGIN_STATE_JS) or {}
        except Exception:                    # halaman sedang berpindah (mis. tepat setelah berhasil masuk)
            return {}

    def _auto_login(self, page, a, wait_manual=0):
        """Isi formulir login SoundOn dengan data login tersimpan akun ini lalu tekan Masuk.
        Mengembalikan (True, pesan) bila berhasil masuk, (False, alasan) bila gagal,
        atau (None, '') bila akun ini belum punya data login. wait_manual > 0: bila SoundOn meminta
        verifikasi, jendela Chrome ditampilkan dan ditunggu sekian detik agar pengguna menyelesaikannya."""
        creds = self.get_login(a) if self.get_login else None
        if not creds:
            return None, ''
        key = str(a.get('id'))
        with self._login_lock:
            if key in self._login_refused:
                return False, 'sudah ditolak SoundOn di sinkron ini; periksa email/kata sandi'
        email, password = creds
        self.log('  %s: login otomatis…' % a.get('name', ''))
        if not is_login_url(page.url):
            page.goto(LOGIN_URL, wait_until='domcontentloaded', timeout=60000)
        for _ in range(50):
            self._sleep(0.5)
            if not is_login_url(page.url) and 'login' not in (page.url or '').lower():
                return True, 'sesi masih aktif'
            if self._login_state(page).get('form'):
                break
        else:
            return False, 'formulir login SoundOn tidak muncul'
        try:
            tab = page.locator('.semi-tabs-tab').first          # "Melalui Email"
            if tab.count() and 'active' not in (tab.get_attribute('class') or ''):
                tab.click()
                self._sleep(0.5)
        except SyncStopped:
            raise
        except Exception:
            pass
        page.locator('input[name="username"]:visible, input[type="email"]:visible').first.fill(email)
        field = page.locator('input[type="password"]:visible').first
        field.fill(password)
        button = page.locator('form button.semi-button-primary:visible')
        if button.count():
            button.first.click()
        else:
            field.press('Enter')
        waited, limit, asked = 0.0, 30.0, False
        while waited < limit:
            self._sleep(0.5)
            waited += 0.5
            if not is_login_url(page.url):
                return True, 'berhasil masuk'
            st = self._login_state(page)
            if st.get('error'):
                with self._login_lock:
                    self._login_refused.add(key)
                return False, st['error']
            if st.get('captcha') and not asked:
                asked = True
                if not wait_manual:
                    return False, ('SoundOn meminta verifikasi (captcha). Pakai "Login otomatis" di akun ini '
                                   'agar jendela Chrome tampil, lalu selesaikan verifikasinya sekali.')
                self.log('  %s: SoundOn meminta verifikasi — selesaikan di jendela Chrome akun ini' % a.get('name', ''))
                self._restore_window(page)
                limit = waited + wait_manual
        return False, ('verifikasi belum diselesaikan' if asked else
                       'SoundOn tidak merespons setelah tombol Masuk ditekan')

    def _login_and_report(self, page, a, wait_manual=0):
        try:
            ok, msg = self._auto_login(page, a, wait_manual)
        except SyncStopped:
            raise
        except Exception as exc:
            ok, msg = False, str(exc).split('\n')[0][:160]
        if ok is None:
            return None, ''
        self.log('  %s: login otomatis %s — %s' % (a.get('name', ''), 'berhasil' if ok else 'gagal', msg))
        if self.on_login:
            try:
                self.on_login(a, ok, msg)
            except Exception:
                pass
        return ok, msg

    def login_all(self, accounts, wait_manual=120):
        """Login otomatis untuk akun-akun ini (satu per satu). Akun yang sesinya masih aktif tidak diisi ulang.
        Mengembalikan {'ok': [...], 'sudah': [...], 'gagal': [...], 'lewati': [...]} berisi (akun, catatan)."""
        from playwright.sync_api import sync_playwright
        summary = {'ok': [], 'sudah': [], 'gagal': [], 'lewati': []}
        self.log('Mulai login otomatis %d akun' % len(accounts))
        with sync_playwright() as pw:
            for i, a in enumerate(accounts, 1):
                if self.should_stop():
                    break
                self.on_progress(i, len(accounts), a)
                try:
                    key, note = self._login_one(pw, a, wait_manual)
                except SyncStopped:
                    break
                except Exception as exc:
                    key, note = 'gagal', str(exc).split('\n')[0][:160]
                summary[key].append((a, note))
                self.log('[%s] %s: %s' % ({'ok': 'OK', 'sudah': 'OK', 'gagal': 'GAGAL', 'lewati': 'LEWATI'}[key],
                                          a.get('name', ''), note))
        return summary

    def _login_one(self, pw, a, wait_manual):
        if self.busy_account(a):
            return 'lewati', 'sedang dipakai Studio unggah'
        if not (self.get_login and self.get_login(a)):
            return 'lewati', 'belum ada data login'
        opened_by_us = False
        if not self.ready(a):
            self._launch(a, hidden=False)        # jendela diperkecil: bisa ditampilkan bila ada verifikasi
            opened_by_us = True
        browser = page = None
        try:
            browser = pw.chromium.connect_over_cdp('http://127.0.0.1:%d' % self.port_for(a), timeout=15000)
            ctx = browser.contexts[0] if browser.contexts else None
            if ctx is None:
                raise RuntimeError('Profil Chrome belum siap.')
            if opened_by_us and ctx.pages:
                page = ctx.pages[0]
                self._minimize(page)
            else:
                page = self._new_background_page(browser, ctx)
            self._watch_popups(ctx, page)
            page.goto(LOGIN_CHECK_URL, wait_until='domcontentloaded', timeout=60000)
            # Belum login: SoundOn mengalihkan ke /login. Masih login: halaman tetap, dan API akun menjawab
            # selain 401. Ditunggu 6 detik agar pengalihan yang lambat tidak dikira "sudah login".
            for i in range(60):
                self._sleep(0.5)
                if is_login_url(page.url):
                    break
                if i >= 11 and self._session_status(page) not in (0, 401):
                    if self.on_login:
                        try:
                            self.on_login(a, True, 'sesi masih aktif')
                        except Exception:
                            pass
                    return 'sudah', 'sudah login'
                if i >= 11 and self._session_status(page) == 401:
                    page.goto(LOGIN_URL, wait_until='domcontentloaded', timeout=60000)
                    break
            else:
                return 'gagal', 'SoundOn tidak memuat halaman (cek koneksi internet)'
            ok, msg = self._login_and_report(page, a, wait_manual)
            return ('ok' if ok else 'gagal'), msg
        finally:
            self._unwatch_popups()
            try:
                if page is not None and not opened_by_us:
                    page.close()
            except Exception:
                pass
            if opened_by_us and browser is not None:
                try:
                    browser.new_browser_cdp_session().send('Browser.close')
                except Exception:
                    pass
            elif opened_by_us:
                self._close_launched(pw, a)      # gagal terhubung: jangan tinggalkan Chrome tak terlihat
            try:
                if browser is not None:
                    browser.close()
            except Exception:
                pass

    def _launch(self, a, hidden=False):
        """Buka Chrome profil akun. hidden=True: tanpa jendela sama sekali (headless) bila versi
        Chrome terbaca; selain itu jendela diperkecil. Mengembalikan True bila tanpa jendela."""
        chrome = self.chrome_path()
        if not chrome:
            raise RuntimeError('Google Chrome tidak ditemukan.')
        os.makedirs(self.profile_dir(a), exist_ok=True)
        ua = self._chrome_user_agent(chrome) if hidden else None
        view = (['--headless=new', '--user-agent=' + ua, '--window-size=1440,900'] if ua
                else ['--start-minimized'])
        subprocess.Popen([chrome, '--user-data-dir=' + self.profile_dir(a), '--remote-debugging-address=127.0.0.1',
                          '--remote-debugging-port=' + str(self.port_for(a))] + view + [
                          # Jendela diperkecil tetap diproses normal (tanpa perlambatan latar).
                          '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
                          '--disable-backgrounding-occluded-windows'] + _lean_flags() + [
                          '--no-first-run', '--no-default-browser-check', 'about:blank'],
                         stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)   # log Chrome tidak ke konsol
        for _ in range(80):
            self._sleep(0.5)
            if self.ready(a):
                return bool(ua)
        raise RuntimeError('Chrome akun tidak siap dalam 40 detik.')

    def _close_launched(self, pw, a):
        """Tutup Chrome yang kita buka bila koneksi pertama gagal (agar tidak tertinggal di latar belakang)."""
        try:
            b = pw.chromium.connect_over_cdp('http://127.0.0.1:%d' % self.port_for(a), timeout=5000)
            try:
                b.new_browser_cdp_session().send('Browser.close')
            finally:
                b.close()
        except Exception:
            pass

    def _wait_closed(self, a):
        for _ in range(20):
            if not self.ready(a):
                return
            self._sleep(0.5)

    def _skip_promo(self, page, url, skipped):
        """SoundOn kadang mengalihkan ke halaman promosi paket ("Plans that grow with your career")
        walau halaman tujuan bisa dibuka. Buka ulang tujuan, paling banyak PROMO_SKIPS kali.
        Mengembalikan True bila sudah dilewati (lanjut menunggu), False bila sudah habis."""
        if skipped[0] >= PROMO_SKIPS:
            return False
        skipped[0] += 1
        self.log('  halaman promosi paket SoundOn dilewati; membuka ulang halaman tujuan')
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        return True

    def _balance(self, page, a):
        # Rekam endpoint JSON halaman royalti (untuk memetakan Rincian Royalti nanti).
        cap, cap_u = [], []

        def _grab(resp):
            try:
                ul = (resp.url or '').lower()
                ct = (resp.headers or {}).get('content-type', '').lower()
                if ('json' not in ct and not ul.endswith('.json')) or ul.endswith('.js'):
                    return
                if len(cap) >= 120:
                    return
                b = resp.text()
                if b and 2 < len(b) < 4_000_000:
                    cap.append(b)
                    cap_u.append(resp.url or '')
            except Exception:
                pass
        try:
            page.on('response', _grab)
        except Exception:
            pass
        try:
            page.goto(ROYALTY_URL, wait_until='domcontentloaded', timeout=60000)
            skipped = [0]
            for _ in range(50):
                self._sleep(0.5)
                if 'login' in page.url.lower():
                    return 'saldo: perlu login'
                if self._is_upgrade_page(page):
                    if self._skip_promo(page, ROYALTY_URL, skipped):
                        continue
                    return 'saldo: SoundOn menampilkan halaman paket (Upgrade)'
                try:
                    result = self.read_balance(page)
                except Exception:
                    result = None
                if result:
                    amount, currency, raw = result
                    self.on_balance(a, amount, currency)
                    # Beri waktu singkat agar endpoint rincian royalti sempat termuat, lalu rekam.
                    self._sleep(1.2)
                    # Ambil semua dimensi rincian (Trek/Album/Artis/Wilayah/…) langsung dari API.
                    try:
                        args = {'today': date.today().isoformat(), 'first': ROYALTY_FIRST_DAY,
                                'months': royalty_months(ROYALTY_MONTHS)}
                        for rec in (page.evaluate(ROYALTY_FETCH_JS, args) or []):
                            b = (rec or {}).get('body') or ''
                            if b and len(b) > 2:
                                cap.append(b)
                                cap_u.append(rec.get('url') or 'https://www.soundon.global/api/revenue/royalty/list')
                    except Exception:
                        pass
                    return 'saldo ' + str(raw).strip()
            return 'saldo tidak terbaca'
        finally:
            try:
                page.remove_listener('response', _grab)
            except Exception:
                pass
            self._dump_royalty(a, cap_u, cap)

    def _dump_royalty(self, a, urls, texts):
        """Baca Rincian Royalti dari endpoint yang tertangkap lalu simpan ke akun
        (per toko, tren bulanan, saldo). Bila struktur tak dikenali, tulis berkas
        diagnostik agar bisa dipetakan kemudian."""
        try:
            if not texts:
                return
            data = None
            try:
                data = read_royalty(urls, texts)
            except Exception as exc:
                self.log('  %s: baca royalti gagal — %s' % (a.get('name', ''), str(exc)[:120]))
            if data and self.on_royalty:
                try:
                    self.on_royalty(a, data)
                    ns = len(data.get('stores') or [])
                    self.log('  %s: royalti terbaca — total %.2f %s · %d toko'
                             % (a.get('name', ''), data.get('total', 0), data.get('currency', ''), ns))
                    return
                except Exception:
                    pass
            if not data:
                ddir = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts', 'diagnostics')
                os.makedirs(ddir, exist_ok=True)
                safe = re.sub(r'[^\w.-]+', '_', str(a.get('name', a.get('id', 'akun')))).strip('_') or 'akun'
                fpath = os.path.join(ddir, 'royalty_%s.json' % safe)
                dump_endpoints(urls, texts, fpath)
                self.log('  %s: struktur royalti belum dikenali — direkam ke %s' % (a.get('name', ''), fpath))
        except Exception:
            pass

    def _dump_notices(self, a, fetched):
        """Rekam seluruh respons API notifikasi (mentah) ke berkas diagnostik,
        agar isi notifikasi bisa diperiksa/dipetakan bila strukturnya berbeda."""
        try:
            if not fetched:
                return
            # Hanya simpan respons yang benar-benar berisi daftar (agar berkas ringkas & berguna).
            useful = []
            for rec in fetched:
                b = (rec or {}).get('body') or ''
                if not b:
                    continue
                try:
                    obj = json.loads(b)
                except Exception:
                    continue
                items, total, _unread = _notice_items_from_obj(obj)
                if items or total:
                    useful.append(rec)
            if not useful:
                return
            ddir = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts', 'diagnostics')
            os.makedirs(ddir, exist_ok=True)
            safe = re.sub(r'[^\w.-]+', '_', str(a.get('name', a.get('id', 'akun')))).strip('_') or 'akun'
            fpath = os.path.join(ddir, 'notices_%s.json' % safe)
            with open(fpath, 'w', encoding='utf-8') as f:
                json.dump(fetched, f, ensure_ascii=False)
            self.log('  %s: isi notifikasi direkam ke %s' % (a.get('name', ''), fpath))
        except Exception:
            pass

    def _transactions(self, page, a):
        """Baca Riwayat Transaksi (beberapa halaman) untuk rekap pendapatan bulanan."""
        page.goto(TX.TRANSACTIONS_URL, wait_until='domcontentloaded', timeout=60000)
        skipped, got, info = [0], None, ''
        for _ in range(40):
            self._sleep(0.5)
            if 'login' in page.url.lower():
                return 'transaksi: perlu login'
            if self._is_upgrade_page(page):
                if self._skip_promo(page, TX.TRANSACTIONS_URL, skipped):
                    continue
                return 'transaksi: SoundOn menampilkan halaman paket (Upgrade)'
            data = page.evaluate(TX.READ_JS) or {}
            info = data.get('info', '')
            if data.get('rows'):
                got = data['rows']
                break
            if info and re.search(r'(?:dari|of)\s+0\b', info, re.I):
                return 'transaksi: belum ada'
        if not got:
            return 'transaksi tidak terbaca'
        rows = list(got)
        total = TX.total_from_info(info)
        pages = min(TX.MAX_PAGES, -(-total // 10)) if total else TX.MAX_PAGES
        # Riwayat penuh dibaca sekali (a['tx_full']); sesudahnya berhenti begitu satu halaman
        # berisi baris yang semuanya sudah tersimpan.
        known = set()
        if a.get('tx_full'):
            for t in a.get('transactions') or []:
                try:
                    known.add(TX.tx_key(t))
                except Exception:
                    pass
        complete = pages <= 1
        for n in range(2, pages + 1):
            if known:
                fresh = TX.parse_rows(got)
                if fresh and all(TX.tx_key(t) in known for t in fresh):
                    complete = True
                    break
            if not page.evaluate(TX.NEXT_JS, n):
                complete = not total          # tanpa info jumlah: tidak ada tombol berikutnya = akhir
                break
            first = got[0][0]
            page.locator('[data-soundon-next]').first.click(timeout=8000)
            for _ in range(20):                       # tunggu isi tabel berganti
                self._sleep(0.5)
                data = page.evaluate(TX.READ_JS) or {}
                if data.get('rows') and data['rows'][0][0] != first:
                    got = data['rows']
                    break
            else:
                break
            rows.extend(got)
            if n == pages:
                complete = True
        parsed = TX.parse_rows(rows)
        try:
            self.on_transactions(a, parsed, complete)
        except TypeError:
            self.on_transactions(a, parsed)
        return 'transaksi %d baris' % len(parsed)

    def _open_artists_tab(self, page):
        url = analytics_url(self.start, self.end, self.platform)
        page.goto(url, wait_until='domcontentloaded', timeout=60000)
        for _ in range(40):
            self._sleep(0.5)
            if self.read_card(page, 'streams'):
                break
        total = 0
        for _ in range(10):                       # tab bisa muncul sedikit setelah kartu angka
            total = page.evaluate(ARTIST_TAB_JS, None) or 0
            if total:
                break
            self._sleep(0.5)
        if not total:
            raise RuntimeError('tab Artists tidak ditemukan')
        self._upgrade = self._saw_upgrade = False
        rows = []
        for pick in range(min(total, 3)):         # kandidat berikutnya bila klik pertama tidak membuka tabel
            page.evaluate(ARTIST_TAB_JS, pick)
            empty_hits = 0
            for _ in range(24):
                self._sleep(0.5)
                if self._is_upgrade_page(page) or self._saw_upgrade:
                    self._upgrade = True      # tab Artists butuh paket berbayar di akun ini
                    return []
                rows = page.evaluate(ARTIST_ROWS_JS) or []
                if rows:
                    return rows
                # "No data" terlihat dua kali berturut-turut (±1 detik) → tidak ada artis.
                try:
                    empty_hits = empty_hits + 1 if page.evaluate(NO_DATA_JS) else 0
                except Exception:
                    empty_hits = 0
                if empty_hits >= 2:
                    return []
        return rows

    def _ensure_range(self, page):
        shown = None
        for _ in range(20):
            shown = page.evaluate(RANGE_JS)
            if shown:
                break
            self._sleep(0.5)
        if shown and date.fromisoformat(shown[0]) == self.start and date.fromisoformat(shown[1]) <= self.end:
            return shown
        # Coba tambahkan tanggal ke alamat halaman insights.
        parts = urllib.parse.urlsplit(page.url)
        q = dict(urllib.parse.parse_qsl(parts.query))
        q.update(startTime=self.start.isoformat(), endTime=self.end.isoformat())
        if STORE_IDS.get(self.platform):
            q['store'] = STORE_IDS[self.platform]
        page.goto(urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(q))),
                  wait_until='domcontentloaded', timeout=60000)
        for _ in range(20):
            self._sleep(0.5)
            shown = page.evaluate(RANGE_JS)
            if shown:
                break
        if shown and date.fromisoformat(shown[0]) == self.start and date.fromisoformat(shown[1]) <= self.end:
            return shown
        return None

    def _number(self, text):
        """Angka dari teks kartu/tabel; None bila tidak terbaca."""
        if text is None or str(text).strip() in ('', '-', '--', '—'):
            return None
        try:
            value = self.parse_number(text)
        except Exception:
            return None
        return value[0] if isinstance(value, tuple) else value

    def _with_range(self, url):
        """Tambahkan periode (dan platform) ke alamat insights agar tidak perlu dimuat ulang."""
        parts = urllib.parse.urlsplit(url)
        q = dict(urllib.parse.parse_qsl(parts.query))
        q.update(startTime=self.start.isoformat(), endTime=self.end.isoformat())
        if STORE_IDS.get(self.platform):
            q['store'] = STORE_IDS[self.platform]
        return urllib.parse.urlunsplit(parts._replace(query=urllib.parse.urlencode(q)))

    def _wait_regions(self, page):
        """Tunggu grafik "Streams berdasarkan wilayah".

        Mengembalikan (regions, kosong). Artis yang Streams-nya 0 langsung dianggap kosong
        setelah angka 0 terlihat stabil ±1,5 detik — tidak lagi menunggu grafik sampai habis waktu.
        """
        heading_re = re.compile(r'^(streams by region|stream(s)? (berdasarkan|menurut) wilayah)$', re.I)
        started, zeros, scrolled = time.time(), 0, False
        while time.time() - started < REGION_WAIT:
            self._sleep(0.5)
            if not scrolled:
                try:
                    heading = page.get_by_text(heading_re)
                    if heading.count():
                        heading.first.scroll_into_view_if_needed(timeout=2000)
                        scrolled = True
                except Exception:
                    pass
            try:
                result = self.read_regions(page)
            except Exception:
                result = None
            if result and result.get('regions'):
                return result['regions'], False
            try:
                value = self._number(self.read_card(page, 'streams'))
            except Exception:
                value = None
            zeros = zeros + 1 if value == 0 else 0
            # 0 stabil + judul grafik sudah tampil (halaman selesai dimuat) → kosong.
            if (zeros >= 3 and scrolled) or zeros >= 8:
                return None, True
        return None, False

    def _regions(self, page, a):
        rows = self._open_artists_tab(page)
        if not rows:
            if getattr(self, '_upgrade', False):
                return 'asal Streams: butuh paket SoundOn berbayar, dilewati'
            return 'asal Streams: tidak ada artis'
        done, failed, empty = 0, 0, 0
        need_tab = False           # tab Artists hanya dibuka ulang bila harus menekan tombol
        for row in rows[:MAX_ARTISTS]:
            if self.should_stop():
                raise SyncStopped()
            # Kolom Streams di tabel Artists = 0 → lewati tanpa membuka insights.
            if self._number(row.get('streams')) == 0:
                empty += 1
                self.log('  %s · %s: 0 Streams, dilewati' % (a.get('name', ''), row['name']))
                continue
            try:
                if row.get('href'):
                    page.goto(self._with_range(row['href']), wait_until='domcontentloaded', timeout=60000)
                else:
                    if need_tab:
                        rows_now = self._open_artists_tab(page)
                        row = next((r for r in rows_now if r['name'] == row['name']), row)
                    if not page.evaluate(VIEW_INSIGHTS_JS, row['index']):
                        failed += 1
                        self.log('  %s · %s: tombol View Insights tidak ditemukan' % (a.get('name', ''), row['name']))
                        continue
                need_tab = True
                for _ in range(40):
                    if '/analytics/artist' in page.url:
                        break
                    self._sleep(0.5)
                if '/analytics/artist' not in page.url:
                    if self._is_upgrade_page(page):
                        return 'asal Streams: butuh paket SoundOn berbayar, dilewati'
                    failed += 1
                    self.log('  %s · %s: halaman insights artis tidak terbuka (%s)' % (a.get('name', ''), row['name'], page.url[:90]))
                    continue
                artist_id = urllib.parse.parse_qs(urllib.parse.urlsplit(page.url).query).get('id', [''])[0]
                shown = self._ensure_range(page)
                if not artist_id or not shown:
                    failed += 1
                    self.log('  %s · %s: periode/ID artis tidak cocok, dilewati' % (a.get('name', ''), row['name']))
                    continue
                regions, is_empty = self._wait_regions(page)
                if is_empty:
                    empty += 1
                    self.log('  %s · %s: 0 Streams pada periode ini, dilewati' % (a.get('name', ''), row['name']))
                    continue
                if not regions:
                    failed += 1
                    self.log('  %s · %s: grafik Streams berdasarkan wilayah tidak muncul dalam %d detik'
                             % (a.get('name', ''), row['name'], REGION_WAIT))
                    continue
                self.on_region(a, {'start': self.start.isoformat(), 'end': self.end.isoformat(), 'platform': self.platform,
                                   'artist_id': artist_id, 'artist_name': row['name'] or ('Artis ' + artist_id),
                                   'regions': regions, 'updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                                   'source': 'sinkron otomatis (%s ~ %s)' % (shown[0], shown[1])})
                done += 1
            except SyncStopped:
                raise
            except Exception as exc:
                failed += 1
                need_tab = True
                self.log('  %s · %s: gagal dibaca: %s' % (a.get('name', ''), row['name'], str(exc).split('\n')[0][:120]))
        extra = ' (maks. %d artis)' % MAX_ARTISTS if len(rows) > MAX_ARTISTS else ''
        return ('asal Streams %d artis%s' % (done, extra) + (', %d kosong' % empty if empty else '')
                + (', %d gagal' % failed if failed else ''))

    # ------------------------------------------------------------ satu akun
    def _read_streams(self, page, a):
        """Baca Streams & Pendengar untuk periode self.start..self.end di tab ini."""
        url = analytics_url(self.start, self.end, self.platform)
        captured = []
        cap_urls = []                                 # URL endpoint, sejajar indeks dengan captured

        def _grab(resp):
            try:
                url_l = (resp.url or '').lower()
                ct = (resp.headers or {}).get('content-type', '').lower()
                looks_json = 'json' in ct or url_l.endswith('.json')
                if not looks_json or url_l.endswith('.js'):
                    return
                if len(captured) >= 150:
                    return
                body = resp.text()
                if body and 2 < len(body) < 4_000_000:
                    captured.append(body)
                    cap_urls.append(resp.url or '')
            except Exception:
                pass
        page.on('response', _grab)
        try:
            page.goto(url, wait_until='domcontentloaded', timeout=60000)
            # Tunggu sampai kartu Streams tampil, atau terdeteksi halaman login.
            text = None
            skipped = [0]
            for _ in range(60):
                self._sleep(0.5)
                low = page.url.lower()
                if 'login' in low or 'signin' in low or 'sign-in' in low:
                    return 'login', 'Belum login. Buka akun ini dan login sekali.'
                if self._is_upgrade_page(page):
                    if self._skip_promo(page, url, skipped):
                        continue
                    return 'gagal', 'SoundOn menampilkan halaman paket (Upgrade), bukan Analytics.'
                try:
                    text = self.read_card(page, 'streams')
                except Exception:
                    text = None
                if text:
                    break
            if not text:
                return 'gagal', 'Kartu Streams tidak muncul (halaman lambat atau tampilan SoundOn berubah).'
            # Rentang tanggal yang benar-benar dipakai SoundOn.
            shown = None
            for _ in range(20):
                shown = page.evaluate(RANGE_JS)
                if shown:
                    break
                self._sleep(0.5)
            if not shown:
                return 'gagal', 'Rentang tanggal di SoundOn tidak terbaca; data tidak disimpan.'
            s_shown, e_shown = date.fromisoformat(shown[0]), date.fromisoformat(shown[1])
            if s_shown != self.start or e_shown > self.end:
                return 'gagal', 'SoundOn menampilkan %s ~ %s, bukan %s ~ %s; data tidak disimpan.' % (
                    shown[0], shown[1], self.start, self.end)
            # Beri waktu angka diperbarui, lalu baca dua kali sampai stabil.
            self._sleep(2.5)
            values = None
            for _ in range(6):
                s1 = self.read_card(page, 'streams')
                l1 = self.read_card(page, 'listeners')
                self._sleep(1.2)
                s2 = self.read_card(page, 'streams')
                l2 = self.read_card(page, 'listeners')
                if s1 and s1 == s2 and l1 == l2:
                    values = (s1, l1)
                    break
            if not values:
                return 'gagal', 'Angka belum stabil; coba lagi nanti.'
            streams, s_approx = self.parse_number(values[0])
            listeners, l_approx = self.parse_number(values[1]) if values[1] else (0, False)
            if s_approx:
                try:
                    exact = page.evaluate(CHART_SUM_JS)
                except Exception:
                    exact = None
                if exact is not None and streams and abs(exact - streams) <= max(1, streams * 0.06):
                    streams, s_approx = int(round(exact)), False
            # Streams per hari (untuk grafik Stream harian); dipakai hanya bila jumlahnya cocok dengan kartu Streams.
            daily = None
            try:
                daily = daily_from_chart(page.evaluate(CHART_DAILY_JS), s_shown, e_shown)
            except Exception:
                daily = None
            if daily and streams and abs(sum(daily.values()) - streams) > max(1, streams * 0.06):
                daily = None
            if not daily:                             # grafik ECharts tidak terbaca: pakai data mentah (JSON) halaman
                daily = daily_from_json(captured, s_shown, e_shown, streams)
            artists = None                            # streams per hari per artis (untuk rincian akun)
            if streams:
                try:
                    artists = daily_by_group_from_json(captured, s_shown, e_shown, int(streams))
                except Exception:
                    artists = None
            if daily and not artists:
                try:
                    self.log('  %s: rincian per-artis belum terbaca — %s' % (a.get('name', ''), group_report(captured, s_shown, e_shown, int(streams))))
                except Exception:
                    pass
            if not daily:
                self.log('  %s: Stream harian belum tersimpan (JSON %d) — %s'
                         % (a.get('name', ''), len(captured),
                            _daily_report(captured, s_shown, e_shown, int(streams))))
            # ---- DIAGNOSTIK: lihat semua data SoundOn (2 akun pertama) ----
            if self._diag_take():
                try:
                    cards = page.evaluate(ALL_CARDS_JS) or []
                    self.log('  [DIAG %s] kartu di halaman Analytics (%d):' % (a.get('name', ''), len(cards)))
                    for c in cards:
                        self.log('    • %s = %s' % (c.get('label', ''), c.get('value', '')))
                except Exception as exc:
                    self.log('  [DIAG] gagal baca kartu: %s' % str(exc)[:120])
                try:
                    mr = metrics_report(captured)
                    self.log('  [DIAG] metrik di JSON mentah (%d): %s'
                             % (len(mr), ', '.join('%s=%s' % (k, v) for k, v in list(mr.items())[:40]) or '—'))
                except Exception as exc:
                    self.log('  [DIAG] gagal ringkas JSON: %s' % str(exc)[:120])
                # ---- Endpoint: daftar sumber data + tulis semua isinya ke berkas ----
                try:
                    eps = endpoint_report(cap_urls, captured)
                    self.log('  [DIAG] endpoint JSON (%d unik):' % len(eps))
                    for path, mr in eps:
                        tail = (' → ' + ', '.join('%s=%s' % (k, v) for k, v in list(mr.items())[:10])) if mr else ''
                        self.log('    ◦ %s%s' % (path, tail))
                except Exception as exc:
                    self.log('  [DIAG] gagal ringkas endpoint: %s' % str(exc)[:120])
                try:
                    ddir = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts', 'diagnostics')
                    os.makedirs(ddir, exist_ok=True)
                    safe = re.sub(r'[^\w.-]+', '_', str(a.get('name', a.get('id', 'akun')))).strip('_') or 'akun'
                    fpath = os.path.join(ddir, 'endpoints_%s_%s.json' % (safe, datetime.now().strftime('%Y%m%d-%H%M%S')))
                    n = dump_endpoints(cap_urls, captured, fpath)
                    keep_latest_dump(fpath)
                    self.log('  [DIAG] %d endpoint ditulis ke berkas: %s' % (n, fpath))
                    self.log('  [DIAG] (kirim berkas itu ke pengembang untuk menyalin SEMUA data)')
                except Exception as exc:
                    self.log('  [DIAG] gagal menulis berkas endpoint: %s' % str(exc)[:120])
            # ---- Kartu metrik lain di halaman Analytics: Disimpan (Penyimpanan) + TikTok (Video/Tampilan/Suka).
            def _card_num(labels):
                try:
                    raw = page.evaluate(CARD_JS, labels)
                except Exception:
                    raw = None
                if not raw:
                    return None
                try:
                    n, _ = self.parse_number(raw)
                    return int(n)
                except Exception:
                    return None
            extra = {}
            for key, labels in (('saves', ['Penyimpanan', 'Disimpan', 'Saves', 'Saved']),
                                ('tiktok_videos', ['Video', 'Videos']),
                                ('tiktok_views', ['Tampilan', 'Views', 'Video Views']),
                                ('tiktok_likes', ['Suka', 'Likes'])):
                v = _card_num(labels)
                if v is not None:
                    extra[key] = v
            # Lebih andal: baca metrik langsung dari JSON endpoint yang tertangkap
            # (dsp/sum, tt/sum) dan rincian Per toko (dsp/trend). Ini menimpa hasil DOM.
            try:
                api = read_api_metrics(cap_urls, captured)
                if api:
                    extra.update(api)
            except Exception as exc:
                self.log('  %s: baca metrik JSON gagal — %s' % (a.get('name', ''), str(exc)[:120]))
            # Daftar lagu per akun (song/list) — untuk halaman Lagu/Rilisan.
            try:
                songs = read_songs(cap_urls, captured)
                if songs is not None:
                    extra['songs'] = songs
                    self.log('  %s: %d lagu terbaca' % (a.get('name', ''), len(songs)))
            except Exception as exc:
                self.log('  %s: baca daftar lagu gagal — %s' % (a.get('name', ''), str(exc)[:120]))
            # Notifikasi (notice/list) — untuk halaman Notifikasi.
            # Header SoundOn hanya mengambil 1 item belum-dibaca; di sini kita minta
            # SELURUH notifikasi langsung dari API (banyak item, semua kategori/jenis),
            # lalu rekam isi mentahnya ke berkas diagnostik.
            n_urls = list(cap_urls)
            n_texts = list(captured)
            try:
                fetched = page.evaluate(NOTICE_FETCH_JS) or []
                ok = 0
                for rec in fetched:
                    b = (rec or {}).get('body') or ''
                    if b and len(b) > 2:
                        n_urls.append((rec.get('url') or 'https://www.soundon.global/api/notice/list'))
                        n_texts.append(b)
                        ok += 1
                if ok:
                    self.log('  %s: ambil notifikasi penuh — %d respons API' % (a.get('name', ''), ok))
                # Selalu rekam isi mentah ke diagnostics agar bisa diperiksa/dipetakan.
                self._dump_notices(a, fetched)
            except Exception as exc:
                self.log('  %s: ambil notifikasi penuh gagal — %s' % (a.get('name', ''), str(exc)[:120]))
            try:
                notices = read_notices(n_urls, n_texts)
                if notices is not None:
                    extra['notices'] = notices
                    self.log('  %s: %d notifikasi (%d belum dibaca)'
                             % (a.get('name', ''), notices.get('total', 0), notices.get('unread', 0)))
            except Exception as exc:
                self.log('  %s: baca notifikasi gagal — %s' % (a.get('name', ''), str(exc)[:120]))
            record = {'start': self.start.isoformat(), 'end': self.end.isoformat(), 'platform': self.platform,
                      'streams': int(streams), 'listeners': int(listeners),
                      'updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S'), 'source': 'sinkron otomatis',
                      'streams_display': values[0], 'streams_approx': bool(s_approx),
                      'listeners_display': values[1] or '', 'listeners_approx': bool(l_approx),
                      'soundon_range': '%s ~ %s' % (shown[0], shown[1])}
            record.update(extra)
            if daily:
                record['daily'] = daily
            if artists:
                record['daily_artists'] = artists
            self.on_result(a, record)
            self._last_streams = int(streams)
            note = values[0] + ' streams'
            if e_shown < self.end:
                note += ' (data SoundOn s.d. %s)' % shown[1]
            return 'ok', note
        finally:
            try:
                page.remove_listener('response', _grab)
            except Exception:
                pass

    def sync_one(self, pw, a):
        self._headless = False
        status, note = self._sync_one(pw, a, self.hidden)
        if self._headless and status in ('login', 'gagal'):
            # Bila SoundOn tidak mau dibuka tanpa jendela, ulangi akun ini dengan Chrome diperkecil.
            self.log('  %s: mode tanpa jendela tidak berhasil (%s); dicoba lagi dengan Chrome diperkecil'
                     % (a.get('name', ''), note[:80]))
            self._wait_closed(a)
            status, note = self._sync_one(pw, a, False)
        return status, note

    def _sync_one(self, pw, a, hidden):
        opened_by_us = False
        if self.busy_account(a):
            return 'lewati', 'Sedang dipakai Studio unggah.'
        if not self.ready(a):
            if not self.open_closed:
                return 'lewati', 'Chrome akun tertutup.'
            self._headless = self._launch(a, hidden)
            opened_by_us = True
        browser = page = None
        try:
            browser = pw.chromium.connect_over_cdp('http://127.0.0.1:%d' % self.port_for(a), timeout=15000)
            ctx = browser.contexts[0] if browser.contexts else None
            if ctx is None:
                raise RuntimeError('Profil Chrome belum siap.')
            if opened_by_us and ctx.pages:
                page = ctx.pages[0]
                self._minimize(page)
            elif hidden:
                page = self._new_hidden_window_page(browser, ctx)
            else:
                page = self._new_background_page(browser, ctx)
            self._watch_popups(ctx, page)
            notes, oks, first_streams = [], [], None
            periods = self.periods
            tried_login = False
            for i, (p_start, p_end) in enumerate(periods):
                self.start, self.end = p_start, p_end
                self._last_streams = None
                status, note = self._read_streams(page, a)
                if status == 'login' and not tried_login:
                    tried_login = True
                    ok, msg = self._login_and_report(page, a)
                    if ok:
                        self._last_streams = None
                        status, note = self._read_streams(page, a)
                    elif ok is False:
                        note = 'Login otomatis gagal: ' + msg
                if i == 0:
                    first_streams = self._last_streams
                if status == 'login':
                    return status, note
                label = ('%s: ' % p_start.strftime('%m/%Y')) if len(periods) > 1 else ''
                notes.append(label + note)
                oks.append(status == 'ok')
            self.start, self.end = periods[0]
            note = ' · '.join(notes)
            if not any(oks):
                return 'gagal', note
            if self.read_regions and self.on_region and first_streams == 0:
                # Akun tanpa Streams pada periode ini: tidak ada artis yang perlu dibuka.
                note += ' · asal Streams: 0 Streams, dilewati'
            elif self.read_regions and self.on_region:
                try:
                    note += ' · ' + self._regions(page, a)
                except SyncStopped:
                    raise
                except Exception as exc:
                    note += ' · asal Streams gagal: ' + str(exc).split('\n')[0][:120]
            if self.on_transactions:
                try:
                    note += ' · ' + self._transactions(page, a)
                except SyncStopped:
                    raise
                except Exception as exc:
                    note += ' · transaksi gagal: ' + str(exc).split('\n')[0][:120]
            if self.read_balance and self.on_balance:
                try:
                    note += ' · ' + self._balance(page, a)
                except SyncStopped:
                    raise
                except Exception as exc:
                    note += ' · saldo gagal: ' + str(exc).split('\n')[0][:120]
            return 'ok', note
        finally:
            self._unwatch_popups()
            try:
                if page is not None and not opened_by_us:
                    page.close()
            except Exception:
                pass
            if opened_by_us and browser is not None:
                try:
                    browser.new_browser_cdp_session().send('Browser.close')
                except Exception:
                    pass
            elif opened_by_us:
                self._close_launched(pw, a)      # gagal terhubung: jangan tinggalkan Chrome tak terlihat
            try:
                if browser is not None:
                    browser.close()
            except Exception:
                pass

    # ------------------------------------------------------------ semua akun
    def run(self, accounts):
        summary = {'ok': [], 'login': [], 'lewati': [], 'gagal': []}
        total = len(accounts)
        self.log('Mulai sinkron %d akun · %s · %s' % (total, ', '.join('%s s.d. %s' % p for p in self.periods), self.platform))
        stopped = not self._round(accounts, summary)
        # Ulang otomatis satu kali untuk akun yang perlu login, dilewati, atau gagal (mis. login
        # baru terbaca setelah halaman lambat, Studio unggah sudah selesai, galat jaringan).
        failed = [(a, note, key) for key in RETRY_STATUSES for a, note in summary[key]]
        if self.retry_failed and failed and not stopped:
            self.log('Mengulang %d akun yang belum berhasil…' % len(failed))
            for key in RETRY_STATUSES:
                summary[key] = []
            retry = {'ok': [], 'login': [], 'lewati': [], 'gagal': []}
            try:
                self._sleep(10)
                done = self._round([a for a, _, _ in failed], retry, again=True)
            except SyncStopped:
                done = False
            for key in summary:
                summary[key].extend(retry[key])
            if not done:
                # Akun yang belum sempat diulang tetap tercatat dengan status dan keterangan awalnya.
                tried = {id(a) for key in retry for a, _ in retry[key]}
                for a, note, key in failed:
                    if id(a) not in tried:
                        summary[key].append((a, note))
        return summary

    # ------------------------------------------------------------ penemuan (discovery)
    def discover(self, a, url, seconds=180):
        """Mode penemuan untuk distributor mana pun (bukan khusus SoundOn):
        buka situs distributor, lalu rekam SEMUA endpoint JSON + kartu angka yang terlihat
        selama `seconds` detik sambil pengguna login & membuka halaman statistik/earnings,
        kemudian tulis berkas diagnostik. Tidak mengandaikan struktur halaman apa pun.
        Mengembalikan (status, keterangan, path_berkas_atau_None)."""
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            return self._discover_one(pw, a, url, seconds)

    def _discover_one(self, pw, a, url, seconds):
        if not self.ready(a):
            # Untuk penemuan, Chrome selalu dibuka dengan jendela (pengguna harus login & menavigasi).
            self._launch(a, hidden=False)
        browser = page = None
        captured, cap_urls = [], []

        def _grab(resp):
            try:
                url_l = (resp.url or '').lower()
                ct = (resp.headers or {}).get('content-type', '').lower()
                if ('json' not in ct and not url_l.endswith('.json')) or url_l.endswith('.js'):
                    return
                if len(captured) >= 400:
                    return
                body = resp.text()
                if body and 2 < len(body) < 4_000_000:
                    captured.append(body)
                    cap_urls.append(resp.url or '')
            except Exception:
                pass
        try:
            browser = pw.chromium.connect_over_cdp('http://127.0.0.1:%d' % self.port_for(a), timeout=15000)
            ctx = browser.contexts[0] if browser.contexts else None
            if ctx is None:
                raise RuntimeError('Profil Chrome belum siap.')
            page = ctx.pages[0] if ctx.pages else ctx.new_page()
            page.on('response', _grab)
            try:
                page.bring_to_front()
            except Exception:
                pass
            if url:
                try:
                    page.goto(url, wait_until='domcontentloaded', timeout=60000)
                except Exception:
                    pass
            self.log('  penemuan %s: Chrome dibuka. Login lalu buka halaman statistik/earnings Anda.' % a.get('name', ''))
            waited, last = 0, 0
            while waited < seconds:
                if self.should_stop():
                    self.log('  penemuan %s: dihentikan pengguna setelah %d dtk.' % (a.get('name', ''), waited))
                    break
                self._sleep(1.0)
                waited += 1
                if waited - last >= 15:
                    last = waited
                    try:
                        self.on_progress(waited, seconds, a)
                    except Exception:
                        pass
                    self.log('  penemuan %s: %d/%d dtk · %d endpoint JSON tertangkap'
                             % (a.get('name', ''), waited, seconds, len(captured)))
            # Ringkasan kartu angka yang terlihat (membantu pemetaan).
            try:
                cards = page.evaluate(ALL_CARDS_JS) or []
            except Exception:
                cards = []
            if cards:
                self.log('  [DIAG %s] kartu di layar (%d):' % (a.get('name', ''), len(cards)))
                for c in cards[:30]:
                    self.log('    • %s = %s' % (c.get('label', ''), c.get('value', '')))
            try:
                eps = endpoint_report(cap_urls, captured)
                self.log('  [DIAG %s] endpoint JSON (%d unik):' % (a.get('name', ''), len(eps)))
                for path, mr in eps:
                    tail = (' → ' + ', '.join('%s=%s' % (k, v) for k, v in list(mr.items())[:10])) if mr else ''
                    self.log('    ◦ %s%s' % (path, tail))
            except Exception:
                pass
            if not captured:
                return 'gagal', ('tidak ada data JSON tertangkap — pastikan Anda sudah login dan '
                                 'membuka halaman statistik/earnings sebelum waktu habis'), None
            ddir = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts', 'diagnostics')
            os.makedirs(ddir, exist_ok=True)
            dist = re.sub(r'[^\w.-]+', '_', str(a.get('distributor', 'dist'))).strip('_') or 'dist'
            safe = re.sub(r'[^\w.-]+', '_', str(a.get('name', a.get('id', 'akun')))).strip('_') or 'akun'
            fpath = os.path.join(ddir, 'endpoints_%s_%s_%s.json'
                                 % (dist, safe, datetime.now().strftime('%Y%m%d-%H%M%S')))
            n = dump_endpoints(cap_urls, captured, fpath)
            self.log('  penemuan %s: %d endpoint ditulis ke %s' % (a.get('name', ''), n, fpath))
            return 'ok', 'tertangkap %d endpoint JSON, %d kartu layar' % (n, len(cards)), fpath
        finally:
            try:
                if page is not None:
                    page.remove_listener('response', _grab)
            except Exception:
                pass
            # Jangan tutup Chrome: biarkan terbuka agar pengguna bisa melanjutkan; hanya lepas koneksi CDP.
            try:
                if browser is not None:
                    browser.close()
            except Exception:
                pass

    def _round(self, accounts, summary, again=False):
        """Sinkron satu putaran, satu per satu atau beberapa Chrome bersamaan (workers).
        Mengembalikan False bila dihentikan pengguna."""
        if getattr(self, 'workers', 1) <= 1 or len(accounts) <= 1:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                return self._pass(pw, accounts, summary, again)
        return self._pass_parallel(accounts, summary, again)

    def _pass(self, pw, accounts, summary, again=False):
        total = len(accounts)
        for i, a in enumerate(accounts, 1):
            if not self._one(pw, i, total, a, summary, again):
                return False
        return True

    def _pass_parallel(self, accounts, summary, again=False):
        """Setiap pekerja punya Playwright dan salinan Syncer sendiri (status per akun tidak
        tercampur); akun diambil bergantian dari satu antrean."""
        pending = list(enumerate(accounts, 1))
        total, lock, state = len(accounts), threading.Lock(), {'stopped': False}

        def work(n):
            clone = copy.copy(self)
            try:
                from playwright.sync_api import sync_playwright
                with sync_playwright() as pw:
                    while True:
                        with lock:
                            if state['stopped'] or not pending:
                                return
                            i, a = pending.pop(0)
                        if not clone._one(pw, i, total, a, summary, again, lock):
                            state['stopped'] = True
                            return
            except Exception as exc:
                self.log('Chrome sinkron #%d berhenti: %s' % (n, str(exc).split('\n')[0][:160]))

        threads = []
        for n in range(1, min(self.workers, total) + 1):
            t = threading.Thread(target=work, args=(n,), daemon=True)
            t.start()
            threads.append(t)
            time.sleep(2)             # Chrome tidak dibuka bersamaan persis
        for t in threads:
            t.join()
        if not state['stopped']:
            for i, a in pending:      # pekerja berhenti karena galat: jangan hilang dari laporan
                summary['gagal'].append((a, 'tidak sempat dibaca'))
        return not state['stopped'] and not self.should_stop()

    def _one(self, pw, i, total, a, summary, again=False, lock=None):
        """Sinkron satu akun dan catat hasilnya. False bila dihentikan pengguna."""
        if self.should_stop():
            self.log('Dihentikan pengguna.')
            return False
        self.on_progress(i, total, a)
        try:
            status, note = self.sync_one(pw, a)
        except SyncStopped:
            self.log('Dihentikan pengguna.')
            return False
        except Exception as exc:
            status, note = 'gagal', str(exc).split('\n')[0][:200]
        if again:
            note = 'ulang: ' + note
        if lock is not None:
            with lock:
                summary[status].append((a, note))
        else:
            summary[status].append((a, note))
        self.log('[%s] %s (#%s): %s' % (status.upper(), a.get('name', ''), a.get('id'), note))
        try:
            self._sleep(3)            # jeda sopan antarakun
        except SyncStopped:
            self.log('Dihentikan pengguna.')
            return False
        return True
