"""SoundOn multi-account dashboard; optional read-only visible-page capture."""
import calendar
import json
import os
import shutil
import subprocess
import re
import threading
import time
import urllib.request
import sys
import urllib.parse
import base64
import webbrowser
import tkinter as tk
if sys.stdout is None or sys.stderr is None:
    # Dibuka dengan pythonw (tanpa jendela cmd): pesan galat dicatat ke file.
    try:
        _log_path=os.path.join(os.path.expanduser('~'),'SoundOnAccounts','app_log.txt')
        os.makedirs(os.path.dirname(_log_path),exist_ok=True)
        _big=os.path.exists(_log_path) and os.path.getsize(_log_path)>1_000_000
        sys.stdout=sys.stderr=open(_log_path,'w' if _big else 'a',encoding='utf-8',buffering=1)
        print('--- dibuka',time.strftime('%Y-%m-%d %H:%M:%S'))
    except OSError:
        pass
# 4.3.0: semua file program di subfolder app/, hanya run_app.bat di folder atas (lihat layout.py).
import layout as _layout
if _layout.ensure(os.path.dirname(os.path.abspath(__file__))):
    os._exit(75)
from artist_finance import save_artist, owner_groups, available_artists, assign_artists, rename_owner, remove_owner

# Izin perangkat SoundOn
from device_license import check_license
from datetime import date, datetime, timedelta
from tkinter import filedialog, messagebox, simpledialog, ttk

_APP_DIR = os.path.dirname(os.path.abspath(__file__))
_ok_license, _license_msg = check_license(_APP_DIR)
if not _ok_license:
    _lr = tk.Tk(); _lr.withdraw()
    messagebox.showwarning('Izin Perangkat SoundOn', _license_msg + '\n\nJalankan get-device-id.bat (di folder app) lalu kirim Kode Perangkat kepada Master.')
    _lr.destroy()
    raise SystemExit(3)

BASE = os.path.join(os.path.expanduser('~'), 'SoundOnAccounts')
FILE = os.path.join(BASE, 'accounts.json')
URL = 'https://www.soundon.global/library/login-after?lang=id&region=ID'
ROYALTY_URL = 'https://www.soundon.global/library/royalty'
STREAMS_URL = 'https://www.soundon.global/library/analytics?endTime=now-2&startTime=now-8'
os.makedirs(BASE, exist_ok=True)
import ui_theme as UI
from date_picker import PeriodButton, MonthButton
from ui_theme import (bg_of, BG, SIDE, PANEL, CARD, LINE, LINE_SOFT, HOVER, WHITE, DIM, MUTED, PURPLE, GREEN, RED, BLUE, AMBER,
                      FONT, RoundedPanel, RoundButton, icon_badge, avatar, pill, menu_button, ACCENTS)
APP_VERSION='4.51.6'
CATEGORY_FILE=os.path.join(BASE,'categories.json')
INVENTORY_FILE=os.path.join(BASE,'phone_inventory.json')
DEFAULT_CATEGORIES=['Indonesia','Negara Lain','Belum dikategorikan']
UPDATE_CONFIG=os.path.join(os.path.dirname(os.path.abspath(__file__)),'update_config.json')

# Pembaruan otomatis saat aplikasi dibuka (GitHub Releases). Gagal/offline = lanjut seperti biasa.
_restart_for_update=False
try:
    from updater import auto_update_on_start, EXIT_FOR_UPDATE
    if auto_update_on_start(_APP_DIR, APP_VERSION, BASE):
        raise SystemExit(EXIT_FOR_UPDATE)
except SystemExit:
    raise
except Exception:
    pass

# Komponen tampilan (RoundedPanel, RoundButton, ikon) ada di ui_theme.py.
import account_store as AS
import data_reset as DR
from disk_cleanup import LEAN_CHROME_FLAGS as DCU_LEAN
# LOAD_ERROR terisi bila accounts.json ada tetapi tidak bisa dibaca. Selama itu aplikasi TIDAK
# menyimpan apa pun ke accounts.json (dulu file asli bisa tertimpa daftar kosong).
LOAD_ERROR=[None]
def read_accounts():
    data,err=AS.load(FILE)
    LOAD_ERROR[0]=err
    return data

def _startup_account_check():
    """Dipanggil sekali saat dibuka: bila accounts.json rusak atau kosong, tawarkan pemulihan dari
    cadangan; bila tidak ada cadangan, tawarkan membangun ulang daftar akun dari profil Chrome
    (Account_<id>) dan riwayat sinkron. File rusak selalu disimpan dulu sebagai .bak."""
    if not LOAD_ERROR[0] and ALL_ACCOUNTS:return
    if not LOAD_ERROR[0] and DR.has_marker(BASE):return      # sengaja dikosongkan lewat "Hapus semua data"
    broken=bool(LOAD_ERROR[0])
    head=('File data akun rusak dan tidak bisa dibaca:\n'+FILE+'\n('+LOAD_ERROR[0][:160]+')\n\n') if broken \
        else 'Daftar akun saat ini kosong.\n\n'
    _w=tk.Tk();_w.withdraw()
    try:
        found=AS.find_backups(BASE)
        if found:
            path,mtime,n=found[0]
            if messagebox.askyesno('Pulihkan data akun?',head+'Ditemukan cadangan:\n'+path+'\n'
                    +datetime.fromtimestamp(mtime).strftime('%d-%m-%Y %H:%M')+'  ·  '+str(n)+' akun\n\n'
                    'Pulihkan data akun dari cadangan ini? (File saat ini disimpan dulu sebagai .bak, tidak dihapus.)'
                    +('\n\nCadangan lain: '+str(len(found)-1)+' file di folder SoundOnAccounts.' if len(found)>1 else ''),parent=_w):
                ALL_ACCOUNTS[:]=AS.restore(FILE,path,BASE);LOAD_ERROR[0]=None
                messagebox.showinfo('Berhasil dipulihkan',str(len(ALL_ACCOUNTS))+' akun dipulihkan dari cadangan.',parent=_w)
                return
        rebuilt,named=AS.rebuild_from_traces(BASE)
        if rebuilt and messagebox.askyesno('Bangun ulang daftar akun?',head+
                ('Tidak ditemukan cadangan data akun.\n\n' if not found else '')+
                'Aplikasi bisa membangun ulang daftar akun dari profil Chrome tiap akun dan riwayat sinkron:\n'
                '•  '+str(len(rebuilt))+' akun ditemukan ('+str(named)+' dengan nama, sisanya bernama "Akun <nomor>")\n'
                '•  Login SoundOn tiap akun tetap tersimpan, jadi tidak perlu login ulang\n'
                '•  Streams, saldo, lagu, dan royalti terisi lagi setelah Sinkron\n'
                '•  Kategori, pemilik artis, jumlah HP, dan akun distributor lain perlu diatur ulang\n\n'
                'Sebelum memilih Ya, Anda juga bisa mencoba memulihkan file lama lewat Windows: klik kanan '
                'accounts.json › Properties › Previous Versions.\n\nBangun ulang sekarang? '
                '(File lama disimpan dulu sebagai .bak, tidak dihapus.)',parent=_w):
            AS.write(FILE,rebuilt,BASE);ALL_ACCOUNTS[:]=rebuilt;LOAD_ERROR[0]=None
            messagebox.showinfo('Daftar akun dibangun ulang',str(len(rebuilt))+' akun dipulihkan. Jalankan Sinkron untuk mengisi data terbaru.',parent=_w)
            return
        if broken:
            messagebox.showerror('Data akun tidak bisa dibaca',head+
                'Agar data tidak tertimpa, aplikasi TIDAK akan menyimpan perubahan akun sampai masalah ini selesai. '
                'Coba pulihkan lewat Windows: klik kanan accounts.json › Properties › Previous Versions. '
                'Bila tidak ada, kirim pesan ini ke pengembang.',parent=_w)
    except Exception as exc:
        messagebox.showerror('Gagal memulihkan',str(exc)[:300],parent=_w)
    finally:
        _w.destroy()

# Semua akun (semua distributor) disimpan bersama di accounts.json. `accounts` adalah tampilan
# distributor yang sedang dibuka; `soundon_list` hanya akun SoundOn (sinkron & Studio unggah).
import distributors as D
ALL_ACCOUNTS=read_accounts()
_startup_account_check()
for _a in ALL_ACCOUNTS:_a.setdefault('distributor',D.DEFAULT)
ACTIVE_DIST=[D.active()]
accounts=[];soundon_list=[]
def _rebuild_views():
    accounts[:]=[a for a in ALL_ACCOUNTS if D.of(a)==ACTIVE_DIST[0]]
    soundon_list[:]=[a for a in ALL_ACCOUNTS if D.of(a)==D.DEFAULT]
_rebuild_views()
def is_soundon(a=None):
    return D.is_auto(D.of(a) if a is not None else ACTIVE_DIST[0])
# Naik setiap data disimpan; halaman dirender ulang hanya bila data/filter berubah.
DATA_VERSION=[0]
OWNER_FILE=os.path.join(BASE,'owners.json')
def load_owners():
    try:
        with open(OWNER_FILE,encoding='utf-8') as f:data=json.load(f)
        return [x for x in data if isinstance(x,str) and x.strip()] if isinstance(data,list) else []
    except (OSError,ValueError):return []
owners=load_owners()
def save_owners():
    DATA_VERSION[0]+=1
    tmp=OWNER_FILE+'.tmp'
    with open(tmp,'w',encoding='utf-8') as f:json.dump(owners,f,ensure_ascii=False,indent=2)
    os.replace(tmp,OWNER_FILE)
def owner_names():
    names={name.casefold():name for name in owners}
    for a in accounts:
        for artist in a.get('artists',[]):
            name=' '.join(artist.get('owner','').split())
            if name:names.setdefault(name.casefold(),name)
    return sorted(names.values(),key=str.casefold)
def add_owner():
    name=simpledialog.askstring('Tambah Pemilik','Nama pemilik, misalnya Pak Mirwan:',parent=root)
    if name is None:return
    name=' '.join(name.split())
    if not name or name.casefold()=='belum ditentukan':
        messagebox.showerror('Nama tidak valid','Isi nama pemilik yang valid.',parent=root);return
    if name.casefold() in {x.casefold() for x in owner_names()}:
        messagebox.showinfo('Pemilik sudah ada','Nama tersebut sudah terdaftar.',parent=root);return
    owners.append(name)
    try:save_owners()
    except OSError as exc:
        owners.pop();messagebox.showerror('Gagal menyimpan',str(exc),parent=root);return
    get_list_vars()['view'].set('Per Pemilik')
    refresh()
def add_owner_artist(owner):
    import copy
    choices=available_artists(accounts)
    if not choices:
        messagebox.showinfo('Tidak ada artis tersedia','Semua artis yang tersedia sudah memiliki pemilik. Tambahkan akun/artis baru melalui Per Akun.',parent=root);return
    w=tk.Toplevel(root);w.title('Pilih Artis — Checklist');w.geometry('680x570');w.minsize(560,440)
    w.configure(bg=PANEL);w.transient(root);w.grab_set()
    label(w,'Pilih artis untuk '+owner,15,bold=True).pack(anchor='w',padx=20,pady=(20,8))
    label(w,'Centang beberapa artis sekaligus. Artis yang sudah dimiliki tidak ditampilkan.',10,DIM,wraplength=620,justify='left').pack(anchor='w',padx=20)
    label(w,'Untuk akun belum didata, nama akun akan dicatat sebagai nama artis setelah dipilih.',9,DIM,wraplength=620,justify='left').pack(anchor='w',padx=20,pady=(5,8))
    query=tk.StringVar();tk.Entry(w,textvariable=query,bg=CARD,fg=WHITE,insertbackground=WHITE,font=(FONT,11)).pack(fill='x',padx=20,pady=6)
    area=tk.Frame(w,bg=PANEL);area.pack(fill='both',expand=True,padx=20,pady=8)
    canvas=tk.Canvas(area,bg=PANEL,highlightthickness=0)
    scroll=ttk.Scrollbar(area,orient='vertical',command=canvas.yview);scroll.pack(side='right',fill='y')
    canvas.configure(yscrollcommand=scroll.set);canvas.pack(side='left',fill='both',expand=True)
    listing=tk.Frame(canvas,bg=PANEL);win=canvas.create_window((0,0),window=listing,anchor='nw')
    listing.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
    canvas.bind('<Configure>',lambda e:canvas.itemconfigure(win,width=e.width))
    variables=[tk.BooleanVar(value=False) for _ in choices]
    def show(*args):
        clear(listing)
        for item,var in zip(choices,variables):
            if query.get().casefold() not in (item['name']+' '+item['account_name']).casefold():continue
            text=item['name']+f'  ·  Akun #{item["account_id"]}'
            if item['from_account']:text+=' (nama dari akun)'
            check=tk.Checkbutton(listing,text=text,variable=var,bg=CARD,fg=WHITE,selectcolor=PANEL,
                activebackground=CARD,activeforeground=WHITE,anchor='w',justify='left',wraplength=540,font=(FONT,11),padx=10,pady=9)
            check.pack(fill='x',pady=3)
    query.trace_add('write',show);show()
    def save():
        selected=[x for x,v in zip(choices,variables) if v.get()]
        before=copy.deepcopy(accounts)
        try:
            assign_artists(accounts,selected,owner)
            if os.path.isfile(FILE):shutil.copy2(FILE,FILE+'.before-checklist-'+datetime.now().strftime('%Y%m%d-%H%M%S-%f')+'.bak')
            persist()
        except (ValueError,OSError) as exc:
            for a,old in zip(accounts,before):a.clear();a.update(old)
            messagebox.showerror('Tidak dapat menyimpan',str(exc),parent=w);return
        w.destroy();refresh()
    actions=tk.Frame(w,bg=PANEL);actions.pack(fill='x',padx=20,pady=(8,18))
    button(actions,'Simpan Pilihan',save,True).pack(side='right')
    button(actions,'Batal',w.destroy).pack(side='right',padx=8)


# Inventaris HP: jumlah HP yang dipakai akun dihitung otomatis dari seluruh akun.
def load_phone_inventory():
    defaults={'tersedia':0,'rusak':0,'service':0,'tidak_terpakai':0,'catatan':''}
    try:
        with open(INVENTORY_FILE,encoding='utf-8') as f: data=json.load(f)
        if not isinstance(data,dict): return defaults.copy()
        result={k:max(0,int(data.get(k,0))) for k in ('tersedia','rusak','service','tidak_terpakai')}
        result['catatan']=str(data.get('catatan',''))
        return result
    except (OSError,ValueError,TypeError): return defaults.copy()
phone_inventory=load_phone_inventory()
def assigned_phone_count():
    return sum(max(0,int(a.get('phone_count',0) or 0)) for a in ALL_ACCOUNTS)
def save_phone_inventory():
    DATA_VERSION[0]+=1
    tmp=INVENTORY_FILE+'.tmp'
    with open(tmp,'w',encoding='utf-8') as f: json.dump(phone_inventory,f,ensure_ascii=False,indent=2)
    os.replace(tmp,INVENTORY_FILE)

def read_categories():
    try:
        with open(CATEGORY_FILE,encoding='utf-8') as f: saved=json.load(f)
        if isinstance(saved,list):
            return list(dict.fromkeys(DEFAULT_CATEGORIES+[x.strip() for x in saved if isinstance(x,str) and x.strip()]))
    except (OSError,ValueError): pass
    return DEFAULT_CATEGORIES.copy()
categories=read_categories()
def save_categories():
    DATA_VERSION[0]+=1
    tmp=CATEGORY_FILE+'.tmp'
    with open(tmp,'w',encoding='utf-8') as f:json.dump(categories,f,ensure_ascii=False,indent=2)
    os.replace(tmp,CATEGORY_FILE)
def account_category(a):
    return a.get('category') or 'Belum dikategorikan'

# Kategori negara otomatis dari mata uang saldo (4.47.0): Rp -> Indonesia, $ -> Amerika Serikat.
CURRENCY_COUNTRY={'IDR':'Indonesia','USD':'Amerika Serikat'}
_US_CAT_NAMES=('amerika serikat','united states','usa','us')
def _country_category_name(country):
    """Pakai nama kategori yang sudah ada (mis. "USA") bila setara; bila belum ada, tambahkan."""
    if country=='Amerika Serikat':
        found=next((c for c in categories if c.casefold() in _US_CAT_NAMES),None)
    else:
        found=next((c for c in categories if c.casefold()==country.casefold()),None)
    if found:return found
    categories.append(country);save_categories()
    return country
def auto_category(a):
    """Isi kategori negara dari mata uang saldo yang terbaca saat Sinkron. Hanya untuk akun yang belum
    dikategorikan atau yang kategorinya dulu juga diisi otomatis; kategori pilihan sendiri tidak diubah.
    Mengembalikan True bila kategori berubah."""
    if not a.get('balance_updated'):return False          # saldo belum pernah terbaca: mata uang belum pasti
    country=CURRENCY_COUNTRY.get(str(a.get('currency') or '').upper())
    if not country:return False
    cur=account_category(a)
    if cur!='Belum dikategorikan' and not a.get('category_auto'):return False
    cat=_country_category_name(country)
    if cur==cat:return False
    a['category']=cat;a['category_auto']=True
    return True


def persist():
    DATA_VERSION[0]+=1
    _rebuild_views()
    if LOAD_ERROR[0]:
        raise OSError('Data akun tidak disimpan: accounts.json gagal dibaca saat aplikasi dibuka. Tutup lalu buka lagi aplikasi.')
    AS.write(FILE,ALL_ACCOUNTS,BASE)
    if ALL_ACCOUNTS:DR.clear_marker(BASE)

def _startup_auto_categories():
    """Sekali saat dibuka: akun lama yang saldonya sudah terbaca ikut dikategorikan otomatis."""
    if LOAD_ERROR[0]:return
    if any([auto_category(a) for a in ALL_ACCOUNTS]):      # list: semua akun diproses, bukan berhenti di yang pertama
        try:persist()
        except OSError:pass
_startup_auto_categories()

def fix_region_names(a):
    """Ganti nama artis Asal Streams yang tersimpan sebagai huruf avatar ("C") dengan nama sebenarnya."""
    import artist_names as AN
    recs=[r for r in a.get('region_records') or [] if isinstance(r,dict)]
    changed=False
    for r in recs:
        if AN.looks_like_avatar(r.get('artist_name')):
            taken=[x.get('artist_name') for x in recs if x is not r and not AN.looks_like_avatar(x.get('artist_name'))]
            nm=AN.resolve(a,r.get('artist_name'),taken)
            if nm and nm!=r.get('artist_name'):r['artist_name']=nm;changed=True
    return changed

def _startup_fix_artist_names():
    """Sekali saat dibuka: perbaiki data lama (sinkron sebelum 4.48.2 menyimpan huruf avatar)."""
    if LOAD_ERROR[0]:return
    if any([fix_region_names(a) for a in ALL_ACCOUNTS]):
        try:persist()
        except OSError:pass
_startup_fix_artist_names()

def chrome_path():
    candidates=[os.path.expandvars(p) for p in [r'%ProgramFiles%\Google\Chrome\Application\chrome.exe',r'%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe',r'%LocalAppData%\Google\Chrome\Application\chrome.exe']]
    return next((p for p in candidates if os.path.isfile(p)),None)

def profile(a): return os.path.join(BASE,'Account_'+str(a['id']))
def _next_account_id():
    """ID baru yang tidak dipakai akun mana pun DAN belum punya folder profil Chrome, agar akun baru
    tidak mewarisi sesi login profil lama (mis. sisa setelah akun dihapus)."""
    ids=[int(a['id']) for a in ALL_ACCOUNTS if str(a.get('id','')).isdigit()]
    try:
        for name in os.listdir(BASE):
            m=re.fullmatch(r'Account_(\d+)',name)
            if m and os.path.isdir(os.path.join(BASE,name)):ids.append(int(m.group(1)))
    except OSError:pass
    return max(ids,default=0)+1
def money(x, currency='IDR'):
    currency=str(currency or 'IDR').upper()
    value=f'{float(x):,.2f}'
    if currency=='IDR':return 'Rp '+value.replace(',','X').replace('.',',').replace('X','.')
    if currency=='USD':return '$'+value
    return currency+' '+value

def account_money(a):
    return money(a.get('balance',0),a.get('currency','IDR'))

def grouped_balance(members):
    totals={}
    for a in members:
        currency=str(a.get('currency') or 'IDR').upper()
        totals[currency]=totals.get(currency,0)+float(a.get('balance',0))
    return '  ·  '.join(money(v,k) for k,v in sorted(totals.items())) or '—'

def parse_balance(text):
    """Return (amount, ISO currency); no exchange-rate conversion."""
    raw=str(text).replace('\u00a0',' ').replace('\u202f',' ').strip()
    m=re.search(r'(?i)(?:\b(IDR|USD)\b|(?<!\w)(Rp|US\$|\$))\s*([0-9][0-9., ]*)',raw)
    if m:
        currency=(m.group(1) or ('IDR' if m.group(2).lower()=='rp' else 'USD')).upper()
        num=m.group(3).strip()
    else:
        m=re.search(r'(?i)([0-9][0-9., ]*)\s*\b(IDR|USD)\b',raw)
        if not m:raise ValueError('Nominal IDR/USD tidak ditemukan pada kartu saldo: '+raw[:100])
        num=m.group(1).strip();currency=m.group(2).upper()
    num=num.replace(' ','')
    if ',' in num and '.' in num:
        decimal=',' if num.rfind(',')>num.rfind('.') else '.'
        num=num.replace('.','').replace(',','.') if decimal==',' else num.replace(',','')
    elif ',' in num:
        parts=num.split(',')
        num=''.join(parts) if len(parts)>2 or (len(parts[-1])==3 and len(parts[0])<=3) else num.replace(',','.')
    elif '.' in num:
        parts=num.split('.')
        num=''.join(parts) if len(parts)>2 or (currency=='IDR' and len(parts[-1])==3) else num
    return float(num),currency

def number(x): return f'{int(x):,}'.replace(',','.')
def _pct(part,whole):
    try:return ('%.1f%%'%(100.0*part/whole)).replace('.0%','%') if whole else '0%'
    except Exception:return '0%'
def label(parent,text,size=10,color=WHITE,bold=False,**kw):
    return tk.Label(parent,text=text,font=(FONT,size,'bold' if bold else 'normal'),fg=color,bg=parent.cget('bg'),**kw)
def mix_card(color,t=0.07):return UI.mix(PANEL,color,t)

def button(parent,text,cmd,primary=False,**kw):
    return RoundButton(parent,text,cmd,variant='primary' if primary else kw.pop('variant','secondary'),**kw)

# Antrean aman-thread: thread latar belakang TIDAK boleh menyentuh Tk secara langsung
# (penyebab crash/macet acak). Mereka menitipkan fungsi ke sini; thread utama menjalankannya.
import queue as _queue
_ui_queue=_queue.Queue()
def ui_call(fn):
    _ui_queue.put(fn)
def _drain_ui_queue():
    try:
        for _ in range(50):
            fn=_ui_queue.get_nowait()
            try:fn()
            except Exception:
                import traceback;traceback.print_exc()
    except _queue.Empty:pass
    root.after(50,_drain_ui_queue)

def parse_amount(text,currency='IDR'):
    """Angka saldo dari input pengguna: '4.160.229', '4160229', '897,78', '897.78', '1.234,50'."""
    raw=str(text).strip().replace(' ','').replace('\u00a0','')
    raw=re.sub(r'(?i)^(rp|idr|usd|us\$|\$)','',raw)
    if not raw or not re.fullmatch(r'[0-9.,]+',raw):raise ValueError('Angka tidak valid: '+str(text))
    if ',' in raw and '.' in raw:
        dec=',' if raw.rfind(',')>raw.rfind('.') else '.'
        raw=raw.replace('.' if dec==',' else ',','').replace(dec,'.')
    elif ',' in raw:
        parts=raw.split(',')
        raw=''.join(parts) if len(parts)>2 or (len(parts[-1])==3 and str(currency).upper()=='IDR') else raw.replace(',','.')
    elif '.' in raw:
        parts=raw.split('.')
        if len(parts)>2 or (len(parts[-1])==3 and str(currency).upper()=='IDR'):raw=''.join(parts)
    value=float(raw)
    if value<0:raise ValueError('Angka tidak boleh negatif.')
    return value

def format_amount(value,currency='IDR'):
    """Isi awal kolom saldo: tanpa pemisah ribuan, koma sebagai desimal."""
    try:value=float(value or 0)
    except (TypeError,ValueError):value=0.0
    if str(currency).upper()=='IDR' and value.is_integer():return str(int(value))
    return f'{value:.2f}'.replace('.',',')

def upsert_record(a,record):
    """Satu catatan per periode+platform (yang terbaru); file data tidak terus membesar."""
    key=(record['start'],record['end'],record.get('platform','Semua Platform'))
    daily=record.pop('daily',None)
    artists=record.pop('daily_artists',None)
    songs=record.pop('songs',None)
    if songs is not None and record.get('platform','Semua Platform')=='Semua Platform':
        # Katalog lagu terbaru akun (untuk halaman Lagu/Rilisan).
        a['songs']=songs
        a['songs_updated']=record.get('updated')
    notices=record.pop('notices',None)
    if notices is not None:
        a['notices']=notices
        a['notices_updated']=record.get('updated')
    if daily and record.get('platform','Semua Platform')=='Semua Platform':
        # Streams per hari (grafik Stream harian): ganti seluruh rentang yang disinkron (buang data basi/tergeser),
        # lalu simpan 180 hari terakhir.
        store=a.setdefault('daily_streams',{})
        lo,hi=min(daily),max(daily)
        rng=str(record.get('soundon_range','')).split('~')
        if len(rng)==2 and rng[1].strip()>hi:hi=rng[1].strip()   # sampai akhir rentang SoundOn (string ISO = urut tanggal)
        def _replace_range(d):
            for k in list(d):
                if lo<=k<=hi:d.pop(k,None)
        _replace_range(store)
        store.update({k:int(v) for k,v in daily.items()})
        for k in sorted(store)[:-180]:store.pop(k,None)
        if artists:                                   # streams per hari per artis
            ad=a.setdefault('daily_artists',{})
            for lab,days in list(ad.items()):         # buang rentang lama di tiap artis; hapus artis yang jadi kosong
                _replace_range(days)
            for lab,days in artists.items():
                cur=ad.setdefault(lab,{});cur.update({k:int(v) for k,v in days.items()})
            for lab in list(ad):
                ad[lab]={k:v for k,v in ad[lab].items() if k in store}   # jaga tetap selaras dengan rentang tersimpan
                if not ad[lab]:ad.pop(lab,None)
    records=a.setdefault('records',[])
    records[:]=[r for r in records if (r.get('start'),r.get('end'),r.get('platform','Semua Platform'))!=key]
    records.append(record)

def parse_date(s): return date.fromisoformat(s.strip())
def check_range():
    try:
        start=parse_date(start_var.get()); end=parse_date(end_var.get())
        if end<start: raise ValueError()
        return start,end
    except ValueError:
        messagebox.showerror('Tanggal tidak valid','Gunakan YYYY-MM-DD. Tanggal akhir tidak boleh sebelum tanggal mulai.',parent=root)
        return None

def latest(a,start,end,platform):
    entries=[]
    for item in a.get('records',[]):
        try:
            s=parse_date(item['start']); e=parse_date(item['end'])
            if s==start and e==end and item.get('platform','Semua Platform')==platform: entries.append(item)
        except (KeyError,ValueError,TypeError): continue
    return max(entries,key=lambda r:r.get('updated','')) if entries else None

def port_for(a):
    # A stable, localhost-only debugging port for each account profile.
    return 20000 + int(a['id'])

def debugger_ready(a):
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port_for(a)}/json/version',timeout=1) as response:
            return b'webSocketDebuggerUrl' in response.read()
    except Exception:
        return False

def chrome_info(a):
    """Isi /json/version Chrome akun ini (dict), atau None bila tidak ada Chrome di port akun."""
    try:
        with urllib.request.urlopen(f'http://127.0.0.1:{port_for(a)}/json/version',timeout=1) as response:
            d=json.loads(response.read().decode('utf-8','replace'))
        return d if isinstance(d,dict) and d.get('webSocketDebuggerUrl') else None
    except Exception:
        return None

def chrome_headless(a):
    """True bila Chrome akun ini berjalan tanpa jendela (mode latar sinkron/login), False bila berjendela,
    None bila tidak bisa dipastikan. Chrome tanpa jendela selalu melaporkan layar bawaan 800x600.
    Jangan dipanggil dari thread Tk."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b=pw.chromium.connect_over_cdp(f'http://127.0.0.1:{port_for(a)}',timeout=8000)
            try:
                pages=[pg for ctx in b.contexts for pg in ctx.pages]
                if not pages:return None
                return bool(pages[0].evaluate('()=>screen.width===800&&screen.height===600'))
            finally:
                b.close()                       # hanya memutus koneksi; Chrome tetap berjalan
    except Exception:
        return None

def close_account_chrome(a,wait=12):
    """Tutup Chrome akun ini (mis. sisa sinkron/login tanpa jendela). Jangan dipanggil dari thread Tk."""
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b=pw.chromium.connect_over_cdp(f'http://127.0.0.1:{port_for(a)}',timeout=8000)
            try:b.new_browser_cdp_session().send('Browser.close')
            except Exception:pass
            try:b.close()
            except Exception:pass
    except Exception:
        pass
    for _ in range(wait*2):
        if not debugger_ready(a):return True
        time.sleep(0.5)
    return False

def dist_url(a,ask=True):
    """Alamat login distributor akun ini; ditanyakan sekali bila belum diketahui."""
    name=D.of(a);url=D.url_for(name)
    if url or not ask:return url
    url=simpledialog.askstring('Alamat '+name,f'Alamat situs {name} untuk login (contoh: https://...):',parent=root)
    url=(url or '').strip()
    if not url:return ''
    if not re.match(r'https?://',url,re.I):url='https://'+url
    try:D.set_url(name,url)
    except OSError:pass
    return url

def open_account(a, target_url=None):
    """Launch the selected account's separate Chrome profile at target_url."""
    if target_url is None:
        target_url=dist_url(a)
        if not target_url:return False
    chrome=chrome_path()
    if not chrome:
        messagebox.showerror('Chrome tidak ditemukan','Instal Google Chrome terlebih dahulu.',parent=root)
        return False
    os.makedirs(profile(a),exist_ok=True)
    try:
        subprocess.Popen([chrome,'--user-data-dir='+profile(a),
                          '--remote-debugging-address=127.0.0.1',
                          '--remote-debugging-port='+str(port_for(a)),
                          # Jangan perlambat tab/jendela yang tidak terlihat: bot unggah dan sinkron
                          # tetap berjalan normal saat Chrome diminimalkan atau tertutup jendela lain.
                          '--disable-background-timer-throttling',
                          '--disable-renderer-backgrounding',
                          '--disable-backgrounding-occluded-windows',*DCU_LEAN,
                          '--new-window',target_url],stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        for delay in (3000,8000,15000):root.after(delay,poll_chrome_status)
        return True
    except OSError as ex:
        messagebox.showerror('Gagal membuka Chrome',str(ex),parent=root)
        return False

def open_soundon_page(a, target_url, page_title):
    """Navigate the selected account's own Chrome session without sharing logins."""
    if not debugger_ready(a):
        if open_account(a, target_url):
            status_var.set('Membuka '+page_title+': '+a.get('name','akun'))
        return
    status_var.set('Membuka '+page_title+': '+a.get('name','akun')+'…')
    def worker():
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                browser=pw.chromium.connect_over_cdp(
                    f'http://127.0.0.1:{port_for(a)}',timeout=10000)
                contexts=browser.contexts
                if not contexts:
                    raise ValueError('Profil Chrome belum siap. Coba lagi sebentar.')
                pages=[p for ctx in contexts for p in ctx.pages
                       if urllib.parse.urlparse(p.url).hostname in ('soundon.global','www.soundon.global')]
                page=pages[-1] if pages else contexts[0].new_page()
                page.goto(target_url,wait_until='domcontentloaded',timeout=30000)
                # SoundOn kadang menyelipkan halaman promosi paket; buka ulang tujuan.
                for _ in range(auto_sync.PROMO_SKIPS):
                    time.sleep(2)
                    try:promo=bool(auto_sync.UPGRADE_URL.search(urllib.parse.urlsplit(page.url).path or '')
                                   or page.get_by_text(auto_sync.UPGRADE_TEXT).count())
                    except Exception:promo=False
                    if not promo:break
                    page.goto(target_url,wait_until='domcontentloaded',timeout=30000)
                page.bring_to_front()
                ui_call(lambda:status_var.set(page_title+' terbuka: '+a.get('name','akun')))
        except Exception as ex:
            msg=str(ex)
            if 'No module named' in msg and 'playwright' in msg:
                msg='Playwright belum terpasang. Jalankan app\\install_dependencies.bat.'
            ui_call(lambda m=msg:messagebox.showwarning(
                'Gagal membuka '+page_title,
                m+'\n\nCoba buka akun lewat tombol Buka, lalu ulangi.',parent=root))
    threading.Thread(target=worker,daemon=True).start()

def open_streams(a):
    if not is_soundon(a):return open_account(a)
    open_soundon_page(a, STREAMS_URL, 'Analytics / Streams')

def open_balance(a):
    if not is_soundon(a):return open_account(a)
    open_soundon_page(a, ROYALTY_URL, 'Saldo / Penghasilan Saya')

def soundon_only(a,what):
    """True (dan beri tahu) bila fitur otomatis diminta untuk akun distributor lain."""
    if is_soundon(a):return False
    messagebox.showinfo(what,f'{what} otomatis baru tersedia untuk SoundOn.\n\n'
                        f'Untuk akun {D.of(a)}, buka situsnya lewat tombol Buka lalu isi angkanya lewat Data.',parent=root)
    return True

def add_account():
    nid=_next_account_id()
    name=simpledialog.askstring('Tambah akun','Nama akun:',initialvalue=f'Akun {nid}',parent=root)
    if name is None:return
    category=choose_category('Kategori akun baru')
    if category is None:return
    ALL_ACCOUNTS.append({'id':nid,'name':name.strip() or f'Akun {nid}','category':category,'phone_count':0,'artist_count':0,'song_count':0,'records':[],'balance':0,'balance_updated':'','currency':'IDR','distributor':ACTIVE_DIST[0]})
    persist(); refresh()

def choose_category(title, initial='Indonesia'):
    w=tk.Toplevel(root);w.title(title);w.configure(bg=PANEL);w.geometry('380x180')
    w.transient(root);w.grab_set();result=[None]
    label(w,'Pilih kategori / negara',12,bold=True).pack(anchor='w',padx=20,pady=(18,8))
    v=tk.StringVar(value=initial if initial in categories else 'Indonesia')
    ttk.Combobox(w,textvariable=v,values=categories,state='readonly',style='Dark.TCombobox').pack(fill='x',padx=20,ipady=5)
    def confirm():result[0]=v.get();w.destroy()
    button(w,'Simpan kategori',confirm,True).pack(pady=16)
    w.bind('<Escape>',lambda e:w.destroy());w.wait_window()
    return result[0]

def change_category(a):
    selected=choose_category('Pindahkan kategori: '+a['name'],account_category(a))
    if selected is not None:a['category']=selected;a.pop('category_auto',None);persist();refresh()

def add_category():
    name=simpledialog.askstring('Tambah kategori','Nama negara / kategori baru:',parent=root)
    if not name or not name.strip():return
    name=name.strip()
    if name not in categories:
        categories.append(name);save_categories()
        category_filter.configure(values=['Semua Kategori']+categories)
    refresh()

def edit_account_counts(a):
    """Modern combined editor for HP, artist and song counts."""
    w=tk.Toplevel(root);w.title('Atur Jumlah HP, Artis & Lagu');w.geometry('600x640')
    w.configure(bg=PANEL);w.transient(root);w.grab_set();w.resizable(False,False)
    try:
        w.update_idletasks()
        x=root.winfo_rootx()+(root.winfo_width()-600)//2
        y=root.winfo_rooty()+max(25,(root.winfo_height()-640)//2)
        w.geometry(f'600x640+{x}+{y}')
    except Exception: pass
    header=tk.Frame(w,bg=PANEL);header.pack(fill='x',padx=28,pady=(25,12))
    label(header,'Atur Jumlah HP, Artis & Lagu',15,bold=True).pack(anchor='w')
    profile_card=tk.Frame(w,bg=CARD,highlightbackground=LINE,highlightthickness=1);profile_card.pack(fill='x',padx=28,pady=(0,8))
    avatar(profile_card,a['name'],PURPLE,44,CARD).pack(side='left',padx=14,pady=11)
    profile_text=tk.Frame(profile_card,bg=CARD);profile_text.pack(side='left',fill='y',pady=10)
    label(profile_text,a['name'],13,WHITE,bold=True).pack(anchor='w')
    label(profile_text,'Akun #'+str(a['id'])+'  ·  '+account_category(a),9,DIM).pack(anchor='w',pady=(4,0))
    fields={}
    specs=[('phone','Jumlah HP','phone_count',BLUE,'HP yang digunakan untuk akun ini.'),
           ('users','Jumlah Artis','artist_count',GREEN,'Jumlah artis pada akun ini.'),
           ('music','Jumlah Lagu','song_count',PURPLE,'Jumlah lagu pada akun ini.')]
    for icon,title,key,color,desc in specs:
        card=tk.Frame(w,bg=CARD,highlightbackground=LINE,highlightthickness=1);card.pack(fill='x',padx=28,pady=6)
        left=tk.Frame(card,bg=CARD);left.pack(side='left',fill='x',expand=True,padx=15,pady=12)
        icon_badge(left,icon,color,CARD,38).pack(side='left',padx=(0,12))
        info=tk.Frame(left,bg=CARD);info.pack(side='left',fill='x',expand=True)
        label(info,title,11,WHITE,bold=True).pack(anchor='w')
        label(info,desc,9,DIM).pack(anchor='w',pady=(3,0))
        v=tk.StringVar(value=str(a.get(key,0)));fields[key]=v
        control=tk.Frame(card,bg=CARD);control.pack(side='right',padx=14)
        e=tk.Entry(control,textvariable=v,width=6,justify='center',bg=PANEL,fg=WHITE,insertbackground=WHITE,
            relief='flat',font=(FONT,13,'bold'),highlightthickness=1,highlightbackground=LINE,highlightcolor=PURPLE)
        e.pack(side='left',ipady=7)
        def adjust(delta,var=v):
            try:n=max(0,min(1000000,int(var.get() or 0)+delta))
            except ValueError:n=0
            var.set(str(n))
        RoundButton(control,'−',lambda v=v:adjust(-1,v),bg_color=CARD,padx=10,height=34,font_size=12).pack(side='left',padx=(7,3))
        RoundButton(control,'',lambda v=v:adjust(1,v),icon='plus',bg_color=CARD,variant='primary',height=34).pack(side='left',padx=(3,0))
    note_card=tk.Frame(w,bg=CARD,highlightbackground=LINE,highlightthickness=1);note_card.pack(fill='x',padx=28,pady=(9,6))
    label(note_card,'Catatan (opsional)',10,DIM,bold=True).pack(anchor='w',padx=14,pady=(10,5))
    notes=tk.Text(note_card,height=3,wrap='word',font=(FONT,10),bg=PANEL,fg=WHITE,insertbackground=WHITE,relief='flat',padx=10,pady=8)
    notes.insert('1.0',a.get('count_note',''));notes.pack(fill='x',padx=14,pady=(0,12))
    actions=tk.Frame(w,bg=PANEL);actions.pack(fill='x',padx=28,pady=(12,0))
    def save():
        values={}
        for key,v in fields.items():
            raw=v.get().strip()
            if not raw.isdecimal() or int(raw)>1000000:
                messagebox.showerror('Jumlah tidak valid','Isi bilangan bulat 0 sampai 1.000.000.',parent=w);return
            values[key]=int(raw)
        a.update(values);a['count_note']=notes.get('1.0','end-1c').strip();persist();w.destroy();refresh()
    button(actions,'✓  Simpan Perubahan',save,True).pack(side='right')
    button(actions,'Batal',w.destroy,variant='ghost').pack(side='right',padx=(0,9))
    w.bind('<Escape>',lambda e:w.destroy())

def edit_artists(a,default_owner="",target_artist=None):
    """Artis pada akun ini beserta pemiliknya (tambah, ubah nama/pemilik, hapus)."""
    import copy
    w=tk.Toplevel(root);w.title('Artis & Pemilik');w.geometry('760x560')
    w.minsize(700,500);w.configure(bg=PANEL);w.transient(root);w.grab_set()
    label(w,'Artis & Pemilik',15,bold=True).pack(anchor='w',padx=22,pady=(20,6))
    label(w,a['name']+' · Saldo akun dibaca otomatis lewat Sinkron',10,DIM).pack(anchor='w',padx=22,pady=(0,12))
    selected=[target_artist]
    def populate():
        table.delete(*table.get_children())
        for artist in a.get('artists',[]):
            table.insert('', 'end',iid=str(artist['id']),values=(artist['name'],artist.get('owner') or 'Belum ditentukan'))
        if selected[0] is not None and table.exists(str(selected[0])):
            table.selection_set(str(selected[0]))
            choose()
    tablebox=tk.Frame(w,bg=PANEL);tablebox.pack(fill='both',expand=True,padx=22)
    table=ttk.Treeview(tablebox,columns=('artist','owner'),show='headings',selectmode='browse',height=6,style='Dark.Treeview')
    for key,title,width in [('artist','Nama artis',360),('owner','Pemilik',260)]:
        table.heading(key,text=title);table.column(key,width=width,minwidth=120,stretch=True)
    scroll=ttk.Scrollbar(tablebox,orient='vertical',command=table.yview,style='Dark.Vertical.TScrollbar')
    table.configure(yscrollcommand=scroll.set);scroll.pack(side='right',fill='y');table.pack(fill='both',expand=True)
    form=tk.Frame(w,bg=PANEL);form.pack(fill='x',padx=22,pady=(14,6))
    name_var=tk.StringVar();owner_var=tk.StringVar(value=default_owner)
    for title,var in [('Nama artis',name_var),('Pemilik artis',owner_var)]:
        row=tk.Frame(form,bg=PANEL);row.pack(fill='x',pady=4)
        label(row,title,10,DIM,width=16,anchor='w').pack(side='left')
        if title=='Pemilik artis':
            ttk.Combobox(row,textvariable=var,values=owner_names(),style='Dark.TCombobox',font=(FONT,11)).pack(side='left',fill='x',expand=True,ipady=5)
        else:
            tk.Entry(row,textvariable=var,bg=CARD,fg=WHITE,insertbackground=WHITE,relief='flat',font=(FONT,11)).pack(side='left',fill='x',expand=True,ipady=5)
    def choose(event=None):
        selection=table.selection()
        if not selection:return
        selected[0]=int(selection[0])
        artist=next(x for x in a.get('artists',[]) if x['id']==selected[0])
        name_var.set(artist['name']);owner_var.set(artist.get('owner',''))
    table.bind('<<TreeviewSelect>>',choose)
    def new():
        selected[0]=None
        name_var.set('');owner_var.set(default_owner)
        if table.selection():table.selection_remove(*table.selection())
    def commit(change):
        before=copy.deepcopy(a)
        try:
            change()
            if os.path.isfile(FILE):
                backup=FILE+".before-artists-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f")+".bak"
                shutil.copy2(FILE,backup)
            persist()
        except (ValueError,OSError) as exc:
            a.clear();a.update(before)
            messagebox.showerror('Tidak dapat menyimpan',str(exc),parent=w);return False
        populate();refresh();return True
    def save():
        def change():
            artist=save_artist(a,selected[0],name_var.get(),owner_var.get())
            selected[0]=artist['id']
        commit(change)
    def remove_artist():
        if selected[0] is None:return
        if not messagebox.askyesno('Hapus artis','Hapus artis terpilih dari akun ini?',parent=w):return
        target=selected[0]
        def change():a['artists']=[x for x in a['artists'] if x['id']!=target]
        if commit(change):new()
    actions=tk.Frame(w,bg=PANEL);actions.pack(side='bottom',fill='x',padx=22,pady=(10,18),before=tablebox)
    for title,fn in [('Tambah Artis',new),('Simpan',save),('Hapus Artis',remove_artist),('Tutup',w.destroy)]:
        button(actions,title,fn,title=='Simpan').pack(side='left',padx=(0,7))
    populate()


def render_artists(parent,a):
    section=tk.Frame(parent,bg=CARD);section.pack(fill='x',pady=(12,0))
    top=tk.Frame(section,bg=CARD);top.pack(fill='x',padx=14,pady=(10,6))
    label(top,'ARTIS & PEMILIK',9,DIM,bold=True).pack(side='left')
    button(top,'Atur Artis & Pemilik',lambda:edit_artists(a),font_size=9,height=28).pack(side='right')
    rows=tk.Frame(section,bg=CARD);rows.pack(fill='x',padx=14,pady=(0,10))
    for col,weight in enumerate([3,2]):rows.columnconfigure(col,weight=weight,uniform='artist')
    for col,title in enumerate(['Nama artis','Pemilik']):
        label(rows,title,10,DIM,bold=True,anchor='w').grid(row=0,column=col,sticky='ew',padx=5,pady=5)
    artists=a.get('artists',[])
    for row,artist in enumerate(artists,1):
        for col,value in enumerate([artist['name'],artist.get('owner') or 'Belum ditentukan']):
            cell=label(rows,value,11,WHITE,anchor='w')
            cell.configure(wraplength=230,justify='left')
            cell.grid(row=row,column=col,sticky='ew',padx=5,pady=5)
            cell.bind('<Configure>',lambda e,l=cell:l.configure(wraplength=max(50,e.width-6)))
    if not artists:
        label(rows,'Belum ada data artis.',10,DIM).grid(row=1,column=0,columnspan=2,sticky='w',padx=5,pady=7)


def rename(a):
    name=simpledialog.askstring('Ubah nama','Nama akun:',initialvalue=a['name'],parent=root)
    if name and name.strip():a['name']=name.strip();persist();refresh()

def delete(a):
    delete_accounts([a])

def delete_accounts(targets):
    """Hapus satu atau beberapa akun beserta profil Chrome-nya (dengan konfirmasi)."""
    targets=[a for a in targets if a in accounts]
    if not targets:return
    names='\n'.join('•  '+a['name']+'  (#'+str(a['id'])+')' for a in targets[:12])
    if len(targets)>12:names+=f'\n…dan {len(targets)-12} akun lainnya'
    title='Hapus akun' if len(targets)==1 else f'Hapus {len(targets)} akun'
    if not messagebox.askyesno(title,f'{names}\n\nAkun di atas, data lokalnya, dan profil Chrome-nya akan dihapus permanen. '
                               f'Data di {D.of(targets[0])} tidak terpengaruh.\n\nLanjutkan?',icon='warning',parent=root):return
    failed=[]
    for a in targets:
        try:
            if os.path.exists(profile(a)):shutil.rmtree(profile(a))
        except OSError:
            failed.append(a);continue
        ALL_ACCOUNTS.remove(a);_chrome_status.pop(str(a['id']),None)
    persist()
    try:account_table.clear_selection()
    except NameError:pass
    refresh()
    if failed:
        messagebox.showwarning('Sebagian belum terhapus','Profil Chrome akun berikut sedang dipakai. Tutup jendela Chrome-nya lalu hapus lagi:\n\n'+
                               '\n'.join('•  '+a['name'] for a in failed),parent=root)


def parse_streams_display(text):
    """Read English/Indonesian formatted SoundOn metrics; abbreviated counts approximate."""
    import unicodedata
    raw = unicodedata.normalize('NFKC', str(text)).lower()
    clean = ''.join(ch for ch in raw if not ch.isspace() and
                    unicodedata.category(ch) != 'Cf')
    m = re.fullmatch(r'([\d.,]+)(ribu|rb|juta|jt|k|m|b)?', clean)
    if not m:
        raise ValueError('Format angka tidak dikenal: ' + str(text))
    num, unit = m.groups()
    if unit:
        # Both "27,5 rb" and "27.5K" represent 27,500.
        # Multiple separators: last separator is decimal when final group isn't 3 digits.
        if ',' in num and '.' in num:
            decimal = ',' if num.rfind(',') > num.rfind('.') else '.'
            other = '.' if decimal == ',' else ','
            numeric = num.replace(other, '').replace(decimal, '.')
        elif ',' in num or '.' in num:
            sep = ',' if ',' in num else '.'
            parts = num.split(sep)
            numeric = (''.join(parts) if len(parts)>2 else
                       num.replace(sep, '.') if len(parts[-1]) != 3 else
                       num.replace(sep, '.') if len(parts[0]) <= 2 else ''.join(parts))
        else:
            numeric = num
        multiplier = {'ribu':1000,'rb':1000,'k':1000,
                      'juta':1000000,'jt':1000000,'m':1000000,'b':1000000000}[unit]
        return round(float(numeric)*multiplier), True
    if ',' in num and '.' in num:
        decimal = ',' if num.rfind(',') > num.rfind('.') else '.'
        integer, fractional = num.rsplit(decimal, 1)
        if len(fractional) == 3:
            num = num.replace(',', '').replace('.', '')
        else:
            raise ValueError('Angka metrik tanpa satuan harus bilangan bulat: '+str(text))
    elif ',' in num or '.' in num:
        sep = ',' if ',' in num else '.'
        groups = num.split(sep)
        if not all(len(g)==3 for g in groups[1:]):
            raise ValueError('Angka metrik tanpa satuan harus bilangan bulat: '+str(text))
        num = ''.join(groups)
    return int(num), False

# Card headings differ according to the account's SoundOn interface language.
METRIC_LABELS = {
    'streams': ('Streams',),
    'listeners': ('Pendengar', 'Listeners'),
}

# ---------------------------------------------------------------- sinkron otomatis
import auto_sync
import transactions as TX
import login_store as LS
SYNC_LOG=os.path.join(BASE,'sync_log.txt')
_sync_state={'running':False,'stop':False,'text':''}

def _sync_workers(value):
    try:return max(1,min(3,int(value)))
    except (TypeError,ValueError):return 1

def sync_settings():
    st=UI.load_settings()
    try:hour=max(0,min(23,int(st.get('sync_hour',8))))
    except (TypeError,ValueError):hour=8
    return {'enabled':bool(st.get('sync_enabled',True)),'hour':hour,'open_closed':bool(st.get('sync_open_closed',True)),
            'balance':bool(st.get('sync_balance',True)),'regions':bool(st.get('sync_regions',True)),
            'retry_failed':bool(st.get('sync_retry_failed',True)),
            'transactions':bool(st.get('sync_transactions',True)),
            'workers':_sync_workers(st.get('sync_workers',1)),'hidden':bool(st.get('sync_hidden',True)),
            'auto_login':bool(st.get('sync_auto_login',True)),
            'last_date':st.get('sync_last_date',''),'last_summary':st.get('sync_last_summary','')}

def _sync_log(text):
    try:
        with open(SYNC_LOG,'a',encoding='utf-8') as f:f.write(datetime.now().strftime('%Y-%m-%d %H:%M:%S')+'  '+text+'\n')
    except OSError:pass

def _read_card_any(page,kind):
    try:value=visible_metric_card(page,kind)
    except Exception:value=None
    return value or auto_sync.read_card_fallback(page,kind)

def _set_sync_status(text):
    _sync_state['text']=text
    try:sync_status.set(text)
    except NameError:pass

def _upload_busy_accounts():
    um=globals().get('upload_manager_window')
    if um is None or not getattr(um,'busy',False):return set()
    return {str(j.get('account_id')) for j in getattr(um,'jobs',[]) if j.get('status')=='Memproses'}

def month_period(year,month):
    """Periode satu bulan penuh (berhenti di hari ini untuk bulan berjalan)."""
    first=date(year,month,1)
    last=date(year,month,calendar.monthrange(year,month)[1])
    return first,min(last,date.today())

def daily_periods():
    """Sinkron harian membaca data bulanan: bulan ini, ditambah bulan lalu pada tanggal 1–3
    (agar total bulan lalu lengkap, karena data SoundOn tertunda ±2 hari)."""
    t=date.today();periods=[month_period(t.year,t.month)]
    if t.day<=3:
        prev=t.replace(day=1)-timedelta(days=1);periods.append(month_period(prev.year,prev.month))
    return periods

def ask_month_and_sync():
    """Pilih bulan lalu jalankan sinkron untuk bulan itu."""
    w=tk.Toplevel(root);w.title('Sinkron per bulan');w.configure(bg=PANEL);w.transient(root);w.resizable(False,False)
    body=tk.Frame(w,bg=PANEL);body.pack(padx=22,pady=20)
    label(body,'Sinkron per bulan',14,bold=True).pack(anchor='w')
    label(body,'Baca data satu bulan penuh untuk semua akun.',9,DIM).pack(anchor='w',pady=(2,12))
    mv=tk.StringVar(value=date.today().strftime('%Y-%m'))
    MonthButton(body,mv).pack(anchor='w')
    acts=tk.Frame(body,bg=PANEL);acts.pack(fill='x',pady=(16,0))
    def go():
        y,m=map(int,mv.get().split('-'))
        if date(y,m,1)>date.today():
            messagebox.showinfo('Bulan belum berjalan','Pilih bulan ini atau bulan sebelumnya.',parent=w);return
        w.destroy();start_sync(periods=[month_period(y,m)])
    button(acts,'Mulai sinkron',go,True,icon='sync').pack(side='right')
    button(acts,'Batal',w.destroy,variant='ghost').pack(side='right',padx=6)

def start_discovery(a):
    """Mode penemuan untuk distributor non-SoundOn: buka situsnya, rekam semua endpoint
    JSON + kartu angka sambil pengguna login & membuka halaman statistik, lalu tulis berkas
    diagnostik untuk dipetakan (dasar sinkron otomatis per situs)."""
    if _sync_state['running']:
        messagebox.showinfo('Sedang berjalan','Sinkron/penemuan sedang berjalan: '+_sync_state['text'],parent=root);return
    dist=D.of(a)
    url=D.url_for(dist)
    secs=180
    if not messagebox.askyesno('Rekam data situs — '+dist,
        f'Aplikasi akan membuka situs {dist} di Chrome akun "{a["name"]}".\n\n'
        f'1) Login bila diminta.\n'
        f'2) Buka halaman STATISTIK / ANALYTICS / EARNINGS Anda (yang menampilkan angka streams, dll.).\n'
        f'3) Biarkan terbuka ± {secs//60} menit; aplikasi merekam data situs secara otomatis.\n\n'
        f'Setelah selesai, kirim berkas yang dibuat kepada pengembang untuk mengaktifkan sinkron otomatis {dist}.\n\n'
        f'Mulai sekarang?',parent=root):
        return
    _sync_state.update(running=True,stop=False)
    _set_sync_status(f'Rekam data {dist} · {a["name"]} — buka halaman statistik Anda…')
    result={}
    syncer=auto_sync.Syncer(start=date.today(),end=date.today(),periods=[(date.today(),date.today())],
        platform='Semua Platform',open_closed=True,chrome_path=chrome_path,profile_dir=profile,
        port_for=port_for,ready=debugger_ready,read_card=_read_card_any,parse_number=parse_streams_display,
        on_progress=lambda i,n,acc:ui_call(lambda:_set_sync_status(f'Rekam data {dist} · {i}/{n} dtk — buka halaman statistik Anda…')),
        on_result=lambda acc,r:None,should_stop=lambda:_sync_state['stop'],log=_sync_log)
    def worker():
        try:
            status,note,path=syncer.discover(a,url,seconds=secs);result.update(status=status,note=note,path=path,error=None)
        except Exception as exc:
            err=str(exc)
            if 'No module named' in err and 'playwright' in err:err='Playwright belum terpasang. Jalankan app\\install_dependencies.bat.'
            _sync_log('ERROR penemuan: '+err);result.update(status='gagal',note=err,path=None,error=err)
        ui_call(lambda:_finish_discovery(dist,result))
    threading.Thread(target=worker,daemon=True).start()

def _finish_discovery(dist,result):
    _sync_state['running']=False
    stamp=datetime.now().strftime('%d/%m %H:%M')
    if result.get('status')=='ok':
        _set_sync_status(f'Rekam data {dist} selesai ({stamp}): {result.get("note","")}')
        path=result.get('path') or ''
        folder=os.path.dirname(path)
        w=tk.Toplevel(root);w.title('Rekam data situs selesai');w.configure(bg=PANEL);w.transient(root);w.resizable(False,False)
        body=tk.Frame(w,bg=PANEL);body.pack(padx=22,pady=18,fill='both')
        label(body,'Rekam data situs selesai',14,bold=True).pack(anchor='w')
        label(body,f'{dist}: {result.get("note","")}.',10,justify='left',wraplength=520).pack(anchor='w',pady=(8,0))
        label(body,'Berkas tersimpan di:',9,DIM).pack(anchor='w',pady=(10,0))
        label(body,path,9,justify='left',wraplength=520).pack(anchor='w')
        label(body,'Kirim berkas ini kepada pengembang untuk mengaktifkan sinkron otomatis '+dist+'.',9,DIM,justify='left',wraplength=520).pack(anchor='w',pady=(10,0))
        acts=tk.Frame(body,bg=PANEL);acts.pack(fill='x',pady=(16,0))
        def openfolder():
            try:os.startfile(folder)
            except Exception:
                try:subprocess.Popen(['xdg-open',folder])
                except Exception:pass
        button(acts,'Buka folder berkas',openfolder,True,icon='external').pack(side='right')
        button(acts,'Tutup',w.destroy,variant='ghost').pack(side='right',padx=6)
    else:
        _set_sync_status(f'Rekam data {dist} gagal ({stamp}): {result.get("note","")}')
        messagebox.showinfo('Rekam data situs',f'Belum berhasil menangkap data {dist}.\n\n{result.get("note","")}\n\n'
                            'Coba lagi: pastikan Anda login dan membuka halaman statistik/earnings sebelum waktu habis.',parent=root)
    refresh()

def start_sync(auto=False,periods=None,only_ids=None,plat=None,web=False):
    """Baca Streams & Pendengar semua akun dari Analytics SoundOn (di latar belakang).
    only_ids: hanya akun ini (Ulangi yang belum berhasil), tanpa konfirmasi.
    web: dimulai dari tampilan baru (konfirmasi sudah di sana; tanpa dialog Tk)."""
    if only_ids is not None and len(only_ids)==1:
        one=next((a for a in ALL_ACCOUNTS if str(a['id'])==str(only_ids[0])),None)
        if one is not None and not is_soundon(one):return edit(one)
    if _sync_state['running']:
        if not auto:messagebox.showinfo('Sinkron berjalan','Sinkron sedang berjalan: '+_sync_state['text'],parent=root)
        return
    if not soundon_list:
        if not auto:messagebox.showinfo('Belum ada akun SoundOn','Sinkron otomatis hanya untuk akun SoundOn. Tambahkan akun SoundOn terlebih dahulu.',parent=root)
        return
    if periods is None and auto:periods=daily_periods()
    if periods is None:
        try:start=parse_date(start_var.get());end=parse_date(end_var.get())
        except ValueError:start=end=date.today()
        if end<start:start,end=end,start
        periods=[(start,end)]
    start,end=periods[0]
    plat=plat or platform_var.get()
    note=''
    if plat not in auto_sync.SUPPORTED_PLATFORMS:
        note=f'\n\nPlatform {plat} belum didukung sinkron otomatis; yang dibaca: Semua Platform.'
        plat='Semua Platform'
    cfg=sync_settings()
    targets=list(soundon_list)
    if only_ids is not None:
        wanted={str(x) for x in only_ids}
        targets=[a for a in soundon_list if str(a['id']) in wanted]
        if not targets:
            messagebox.showinfo('Tidak ada akun','Akun yang perlu diulang sudah tidak ada di daftar.',parent=root);return
    if not auto and not web and only_ids is None:
        minutes=max(1,round(len(targets)*(35+(25 if cfg['balance'] else 0)+(60 if cfg['regions'] else 0)+(20 if cfg['transactions'] else 0))/60/cfg['workers']))
        extra=(('Chrome akun yang tertutup dibuka '+('tanpa jendela (tersembunyi)' if cfg['hidden'] else '(diperkecil)')+' lalu ditutup lagi.')
               if cfg['open_closed'] else 'Hanya akun yang Chrome-nya sedang terbuka yang dibaca.')
        if cfg['workers']>1:extra+=f'\n{cfg["workers"]} Chrome dibaca bersamaan.'
        what='Streams & Pendengar'+(', Saldo' if cfg['balance'] else '')+(', Asal Streams per artis' if cfg['regions'] else '')+(', Riwayat Transaksi' if cfg['transactions'] else '')
        ptxt=', '.join(f'{p[0]} s.d. {p[1]}' for p in periods)
        if not messagebox.askyesno('Sinkron semua akun',f'Baca {what} untuk {len(targets)} akun SoundOn\nPeriode: {ptxt} · {plat}\n\n{extra}\n'
                                   f'Perkiraan waktu ± {minutes} menit. Aplikasi tetap bisa dipakai.{note}\n\nMulai sekarang?',parent=root):return
    _sync_state.update(running=True,stop=False,periods=list(periods),plat=plat,web=web,i=0,n=len(targets),cur='',kind='sync',
                       started=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    _set_sync_status(f'Sinkron dimulai · {len(targets)} akun'+(' (ulang)' if only_ids is not None else ''))
    busy=_upload_busy_accounts()
    def apply_balance(a,amount,currency):
        if a in ALL_ACCOUNTS:
            a['balance']=amount;a['currency']=currency;a['balance_updated']=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            auto_category(a)
            persist()
            if active_page=='Dashboard':refresh()
    def apply_transactions(a,rows,complete=False):
        if a in ALL_ACCOUNTS:
            a['transactions']=TX.merge(a.get('transactions'),rows)
            if complete:a['tx_full']=True
            persist()
    def apply_royalty(a,data):
        if a in ALL_ACCOUNTS:
            data['updated']=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            a['royalty']=data;persist()
            if active_page=='Dashboard':refresh()
    def apply_region(a,row):
        if a in ALL_ACCOUNTS:
            existing=a.setdefault('region_records',[])
            existing[:]=[old for old in existing if not (str(old.get('artist_id'))==str(row['artist_id']) and old.get('start')==row['start']
                         and old.get('end')==row['end'] and old.get('platform')==row['platform'])]
            existing.append(row);fix_region_names(a);persist()
    def apply_result(a,record):
        if a in ALL_ACCOUNTS:
            upsert_record(a,record);persist()
            # Hanya Dashboard yang diperbarui langsung; halaman lain ikut saat dibuka berikutnya.
            if active_page=='Dashboard':refresh()
    syncer=auto_sync.Syncer(start=start,end=end,periods=periods,platform=plat,open_closed=cfg['open_closed'],chrome_path=chrome_path,
        profile_dir=profile,port_for=port_for,ready=debugger_ready,read_card=_read_card_any,parse_number=parse_streams_display,
        on_progress=lambda i,n,a:ui_call(lambda:_sync_progress(i,n,a)),
        on_result=lambda a,r:ui_call(lambda:apply_result(a,r)),should_stop=lambda:_sync_state['stop'],
        busy_account=lambda a:str(a['id']) in busy,log=_sync_log,
        read_balance=visible_available_balance if cfg['balance'] else None,
        on_balance=lambda a,n,c:ui_call(lambda:apply_balance(a,n,c)),
        read_regions=(lambda page:page.evaluate(REGION_SVG_JS)) if cfg['regions'] else None,
        on_region=lambda a,row:ui_call(lambda:apply_region(a,row)),retry_failed=cfg['retry_failed'],
        workers=cfg['workers'],hidden=cfg['hidden'],
        on_transactions=(lambda a,rows:ui_call(lambda:apply_transactions(a,rows))) if cfg['transactions'] else None,
        on_royalty=(lambda a,data:ui_call(lambda:apply_royalty(a,data))) if cfg['balance'] else None,
        get_login=(lambda a:LS.get(a['id'])) if cfg['auto_login'] else None,
        on_login=lambda a,ok,msg:LS.record_result(a['id'],ok,msg))
    def worker():
        try:summary=syncer.run(targets);error=None
        except Exception as exc:
            summary=None;error=str(exc)
            if 'No module named' in error and 'playwright' in error:error='Playwright belum terpasang. Jalankan app\\install_dependencies.bat.'
            _sync_log('ERROR: '+error)
        ui_call(lambda:_finish_sync(summary,error,auto))
    threading.Thread(target=worker,daemon=True).start()

def _sync_progress(i,n,a):
    _sync_state.update(i=i,n=n,cur=a.get('name',''))
    _set_sync_status(f'Sinkron {i}/{n} · {a.get("name","")}')

def _finish_sync(summary,error,auto):
    _sync_state['running']=False
    _schedule_auto_clean()
    if _sync_state.get('web'):auto=True     # dimulai dari tampilan baru: hasilnya tampil di sana, bukan dialog Tk
    stamp=datetime.now().strftime('%d/%m %H:%M')
    if error:
        text=f'Sinkron gagal ({stamp}): {error}'
    else:
        text=(f'Sinkron {stamp}: {len(summary["ok"])} berhasil · {len(summary["login"])} perlu login · '
              f'{len(summary["lewati"])} dilewati · {len(summary["gagal"])} gagal'+(' · dihentikan' if _sync_state['stop'] else ''))
    _set_sync_status(text)
    try:UI.save_settings(sync_last_date=date.today().isoformat(),sync_last_summary=text)
    except OSError:pass
    if _login_queue:root.after(1500,_run_login_queue)
    if summary:
        # Akun yang belum berhasil disimpan agar bisa diulang (juga setelah aplikasi dibuka ulang).
        pending=[str(a['id']) for key in ('login','gagal','lewati') for a,_ in summary[key]]
        retry={'ids':pending,'platform':_sync_state.get('plat','Semua Platform'),
               'periods':[[str(s),str(e)] for s,e in _sync_state.get('periods',[])]}
        try:UI.save_settings(sync_retry=retry)
        except OSError:pass
    refresh()
    if not auto:
        detail=''
        if summary:
            for key,title in (('login','Perlu login'),('gagal','Gagal'),('lewati','Dilewati')):
                if summary[key]:
                    detail+=f'\n\n{title}:\n'+'\n'.join('•  '+a.get('name','')+' — '+n for a,n in summary[key][:10])
                    if len(summary[key])>10:detail+=f'\n…dan {len(summary[key])-10} lainnya'
        _sync_done_dialog(text+detail,[a for a,_ in summary['login']] if summary else [])

SYNC_LINE=re.compile(r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}):\d{2}\s+\[(OK|LOGIN|LEWATI|GAGAL)\] (.*) \(#([^)]+)\): (.*)$')

def _sync_log_lines(limit=4_000_000):
    """Baris laporan sinkron (bagian akhir, maks. 4 MB agar tetap cepat), atau None bila belum ada."""
    try:
        with open(SYNC_LOG,'rb') as f:
            f.seek(0,2);size=f.tell();f.seek(max(0,size-limit));data=f.read()
    except OSError:
        return None
    return data.decode('utf-8','replace').splitlines()

def sync_results():
    """Semua hasil per akun di laporan, urut waktu: [(waktu, STATUS, id, nama, catatan)]."""
    out=[]
    for line in _sync_log_lines() or []:
        m=SYNC_LINE.match(line)
        if m:out.append((m.group(1),m.group(2),m.group(4),m.group(3),m.group(5)))
    return out

def latest_sync_status():
    """Status TERBARU tiap akun dari seluruh laporan: {id: STATUS}. Putaran ulang yang hanya berisi
    beberapa akun tidak menghapus hasil akun lain dari putaran sebelumnya."""
    return {aid:status for _,status,aid,_,_ in sync_results()}

def _retry_from_log():
    """Akun yang status terbarunya belum berhasil menurut sync_log.txt (ditulis semua versi), dengan
    periode dan platform sinkron terakhir. None bila belum pernah sinkron."""
    lines=_sync_log_lines()
    if lines is None:return None
    start=max((i for i,line in enumerate(lines) if 'Mulai sinkron ' in line),default=None)
    if start is None:return None
    m=re.search(r'Mulai sinkron \d+ akun · (.+) · ([^·]+)$',lines[start])
    periods=re.findall(r'(\d{4}-\d{2}-\d{2}) s\.d\. (\d{4}-\d{2}-\d{2})',m.group(1)) if m else []
    return {'ids':[i for i,st in latest_sync_status().items() if st!='OK'],'periods':periods,
            'platform':m.group(2).strip() if m else 'Semua Platform'}

def _pending_retry():
    """(akun, periode, platform) dari sinkron terakhir yang belum berhasil, atau None bila belum
    ada catatan sinkron sama sekali."""
    data=_retry_from_log() or UI.load_settings().get('sync_retry')
    if not data:return None
    ids={str(x) for x in data.get('ids',[])}
    try:periods=[(parse_date(s),parse_date(e)) for s,e in data.get('periods',[])]
    except (TypeError,ValueError):periods=[]
    return [a for a in soundon_list if str(a['id']) in ids],periods,data.get('platform') or 'Semua Platform'

def retry_failed_sync():
    """Sinkron ulang hanya akun yang belum berhasil pada sinkron terakhir (periode yang sama)."""
    pending=_pending_retry()
    if pending is None:
        messagebox.showinfo('Tidak ada yang diulang','Belum ada catatan sinkron. Jalankan sinkron terlebih dahulu.',parent=root);return
    targets,periods,plat=pending
    if not targets:
        messagebox.showinfo('Tidak ada yang diulang','Semua akun berhasil pada sinkron terakhir.',parent=root);return
    start_sync(periods=periods or None,only_ids=[a['id'] for a in targets],plat=plat)

def open_login_accounts(items):
    """Buka Chrome akun yang perlu login (satu jendela per akun) untuk login sekali."""
    for a in items:
        if not debugger_ready(a):open_account(a)

def _sync_done_dialog(text,login_items):
    pending=len((_pending_retry() or ([],))[0])
    if not pending:
        messagebox.showinfo('Sinkron selesai',text+'\n\nLaporan lengkap: Pengaturan > Sinkron Otomatis > Lihat laporan.',parent=root);return
    w=tk.Toplevel(root);w.title('Sinkron selesai');w.configure(bg=PANEL);w.transient(root);w.resizable(False,False)
    body=tk.Frame(w,bg=PANEL);body.pack(padx=22,pady=18,fill='both')
    label(body,'Sinkron selesai',14,bold=True).pack(anchor='w')
    label(body,text,10,justify='left',wraplength=520).pack(anchor='w',pady=(8,0))
    hint=('Login dulu lewat "Buka akun yang perlu login", lalu klik Ulangi.' if login_items else
          'Ulangi membaca lagi hanya akun di atas, dengan periode yang sama.')
    label(body,hint+'\nBisa juga nanti dari menu Sinkron > Ulangi akun yang belum berhasil.',9,DIM,justify='left',wraplength=520).pack(anchor='w',pady=(10,0))
    acts=tk.Frame(body,bg=PANEL);acts.pack(fill='x',pady=(16,0))
    def again():
        w.destroy();retry_failed_sync()
    button(acts,f'Ulangi yang belum berhasil ({pending})',again,True,icon='sync').pack(side='right')
    if login_items:
        button(acts,'Buka akun yang perlu login',lambda:open_login_accounts(login_items)).pack(side='right',padx=6)
    button(acts,'Tutup',w.destroy,variant='ghost').pack(side='right',padx=(0,6))

_login_queue=[]      # akun yang menunggu login otomatis (mis. ditambah saat sinkron berjalan)

def queue_login(ids):
    """Login otomatis akun-akun ini sekarang, atau setelah sinkron/login yang sedang berjalan selesai.
    Mengembalikan teks singkat untuk pesan ke pengguna."""
    ids=[str(i) for i in ids]
    if not ids:return ''
    if not chrome_path():return 'Chrome tidak ditemukan; login otomatis berjalan setelah Google Chrome terpasang.'
    if _sync_state['running']:
        for i in ids:
            if i not in _login_queue:_login_queue.append(i)
        return 'login otomatis dijalankan setelah proses yang sedang berjalan selesai'
    try:start_login(ids)
    except ValueError as exc:return str(exc)
    return 'login otomatis dimulai'

def _run_login_queue():
    if _sync_state['running'] or not _login_queue:return
    ids=list(_login_queue);_login_queue.clear()
    try:start_login(ids)
    except ValueError as exc:_set_sync_status('Login otomatis tidak dimulai: '+str(exc))

def start_login(only_ids=None):
    """Login otomatis (email + kata sandi tersimpan) untuk akun SoundOn, satu per satu, di latar belakang.
    Akun yang sesinya masih aktif tidak diisi ulang. Dipanggil dari tampilan baru (thread Tk)."""
    if _sync_state['running']:raise ValueError('Sinkron/login sedang berjalan: '+_sync_state.get('text',''))
    saved=LS.summary()
    targets=[a for a in soundon_list if str(a['id']) in saved]
    if only_ids is not None:
        wanted={str(x) for x in only_ids}
        targets=[a for a in targets if str(a['id']) in wanted]
    if not targets:raise ValueError('Belum ada akun SoundOn dengan data login. Impor data login lebih dulu.')
    if not chrome_path():raise ValueError('Google Chrome tidak ditemukan.')
    _sync_state.update(running=True,stop=False,web=True,i=0,n=len(targets),cur='',kind='login',
                       started=datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    _set_sync_status(f'Login otomatis dimulai · {len(targets)} akun')
    busy=_upload_busy_accounts()
    today=date.today()
    syncer=auto_sync.Syncer(start=today,end=today,periods=[(today,today)],platform='Semua Platform',open_closed=True,
        chrome_path=chrome_path,profile_dir=profile,port_for=port_for,ready=debugger_ready,read_card=_read_card_any,
        parse_number=parse_streams_display,on_progress=lambda i,n,a:ui_call(lambda:_sync_progress(i,n,a)),
        on_result=lambda a,r:None,should_stop=lambda:_sync_state['stop'],busy_account=lambda a:str(a['id']) in busy,
        log=_sync_log,get_login=lambda a:LS.get(a['id']),on_login=lambda a,ok,msg:LS.record_result(a['id'],ok,msg))
    def worker():
        try:summary=syncer.login_all(targets,wait_manual=120);error=None
        except Exception as exc:
            summary=None;error=str(exc)
            if 'No module named' in error and 'playwright' in error:error='Playwright belum terpasang. Jalankan app\\install_dependencies.bat.'
            _sync_log('ERROR login: '+error)
        ui_call(lambda:_finish_login(summary,error))
    threading.Thread(target=worker,daemon=True).start()
    return len(targets)

def _finish_login(summary,error):
    _schedule_auto_clean()
    _sync_state['running']=False
    stamp=datetime.now().strftime('%d/%m %H:%M')
    if error:text=f'Login otomatis gagal ({stamp}): {error}'
    else:
        text=(f'Login otomatis {stamp}: {len(summary["ok"])} berhasil · {len(summary["sudah"])} sudah login · '
              f'{len(summary["gagal"])} gagal · {len(summary["lewati"])} dilewati'+(' · dihentikan' if _sync_state['stop'] else ''))
    _set_sync_status(text)
    try:UI.save_settings(login_last_summary=text)
    except OSError:pass
    refresh()
    if _login_queue:root.after(1500,_run_login_queue)

def stop_sync():
    if _sync_state['running']:
        _sync_state['stop']=True;_set_sync_status('Menghentikan sinkron setelah akun ini…')

def open_sync_log():
    if not os.path.exists(SYNC_LOG):
        messagebox.showinfo('Belum ada laporan','Sinkron belum pernah dijalankan.',parent=root);return
    try:
        if os.name=='nt':os.startfile(SYNC_LOG)
        else:subprocess.Popen(['xdg-open',SYNC_LOG])
    except OSError as ex:messagebox.showerror('Gagal membuka laporan',str(ex),parent=root)

def _sync_scheduler():
    """Sekali sehari pada jam yang dipilih (atau saat aplikasi dibuka setelah jam itu)."""
    try:
        cfg=sync_settings();now=datetime.now()
        if cfg['enabled'] and not _sync_state['running'] and soundon_list and now.hour>=cfg['hour'] and cfg['last_date']!=date.today().isoformat():
            start_sync(auto=True)
    finally:
        root.after(60000,_sync_scheduler)

# ---------------------------------------------------------------- pembaruan saat aplikasi terbuka
# Selain saat dibuka, aplikasi memeriksa GitHub tiap 20 menit. Versi baru diunduh & diverifikasi
# di latar, lalu dipasang saat aplikasi sedang tidak sinkron/mengunggah (hitung mundur 30 detik,
# bisa ditunda). Data, lisensi, dan profil Chrome tidak disentuh.
UPDATE_CHECK_SECONDS=20*60
_update_state={'checking':False,'last_check':time.time(),'ready':None,'snooze_until':0.0,'dialog':None}

def _app_busy():
    if _sync_state['running']:return True
    um=globals().get('upload_manager_window')
    try:
        if um is not None and um.window.winfo_exists() and (um.busy or um.has_pending_auto()):return True
    except Exception:
        pass
    return False

def _quick_pending(sources=('folder','cepat')):
    try:
        with open(os.path.join(BASE,'upload_queue.json'),encoding='utf-8') as f:
            return any(j.get('source') in sources and j.get('status')=='Menunggu' and not j.get('submit_clicked') for j in json.load(f))
    except (OSError,ValueError):
        return False

def quick_upload(a):
    """Tombol Unggah di baris akun: pilih file lagu -> langsung diunggah ke akun ini."""
    if soundon_only(a,'Unggah lagu'):return
    import upload_quick
    def go():
        artist=upload_quick.choose_artist(root,a)
        if not artist:return
        files=upload_quick.pick_files(root,a)
        if not files:return
        if a.get('upload_artist')!=artist:
            a['upload_artist']=artist
            try:persist()
            except OSError:pass
        d=upload_quick.load_defaults()
        jobs=[upload_quick.build_job(a,artist,f,d) for f in files]
        launch_upload_manager()
        um=globals().get('upload_manager_window')
        if um is None or not um.window.winfo_exists():return
        n=um.add_quick_jobs(jobs,a.get('name',''))
        status_var.set('%d lagu untuk %s masuk antrean unggah.'%(n,a.get('name','')))
    if not upload_quick.defaults_confirmed():
        upload_quick.edit_defaults(root,on_saved=go,first_time=True)
    else:
        go()

def _upload_watch_tick():
    """Folder pantau: buka Studio otomatis bila ada lagu baru atau antrean otomatis yang menunggu."""
    try:
        if UI.load_settings().get('upload_watch') or _quick_pending(('cepat',)):
            um=globals().get('upload_manager_window')
            open_now=um is not None and um.window.winfo_exists()
            if not open_now:
                import upload_folder
                pending=any(p.suffix.lower() in upload_folder.AUDIO_EXT for d in upload_folder.INBOX.glob('*') if d.is_dir() for p in d.iterdir()) \
                    if upload_folder.INBOX.exists() else False
                if not pending:
                    pending=_quick_pending()
                if pending:
                    launch_upload_manager()
                    status_var.set('Folder pantau: lagu baru ditemukan, Studio unggah dibuka otomatis.')
    except Exception:
        pass
    finally:
        root.after(30000,_upload_watch_tick)

def _update_check_worker():
    import updater as upd
    try:
        found=upd.check_while_running(os.path.dirname(os.path.abspath(__file__)),APP_VERSION,BASE)
        if found:ui_call(lambda f=found:_update_state.__setitem__('ready',f))
    except Exception:
        pass
    finally:
        _update_state['checking']=False

def _update_watcher():
    try:
        now=time.time()
        if _update_state['ready'] is None:
            if not _update_state['checking'] and now-_update_state['last_check']>=UPDATE_CHECK_SECONDS:
                _update_state['checking']=True;_update_state['last_check']=now
                threading.Thread(target=_update_check_worker,daemon=True).start()
        elif now>=_update_state['snooze_until'] and _update_state['dialog'] is None and not _app_busy():
            _offer_update()
    finally:
        root.after(60000,_update_watcher)

def _apply_ready_update():
    global _restart_for_update
    import updater as upd
    manifest,(staging,extract)=_update_state['ready']
    if _app_busy():
        _update_state['snooze_until']=time.time()+60;return
    if not upd.register_attempt(BASE,manifest['version'],APP_VERSION):
        _update_state['ready']=None;return
    try:
        upd.launch_installer(staging,extract,os.path.dirname(os.path.abspath(__file__)),sys.executable,BASE,manifest['version'])
    except Exception as exc:
        _update_state['ready']=None
        status_var.set('Pembaruan gagal dijalankan: '+str(exc));return
    _restart_for_update=True
    root.destroy()

def _offer_update(seconds=30):
    manifest=_update_state['ready'][0]
    win=tk.Toplevel(root);_update_state['dialog']=win
    win.title('Pembaruan tersedia');win.configure(bg=PANEL);win.resizable(False,False)
    # Jendela klasik tersembunyi (tampilan baru dipakai): dialog tampil sendiri di atas, bukan menempel ke jendela tersembunyi.
    if root.winfo_viewable():win.transient(root)
    else:win.attributes('-topmost',True)
    body=tk.Frame(win,bg=PANEL,padx=24,pady=20);body.pack(fill='both')
    label(body,'Versi baru tersedia: '+str(manifest['version']),13,bold=True).pack(anchor='w')
    notes=str(manifest.get('notes','')).strip()
    if notes:label(body,notes[:220],9,DIM,wraplength=400,justify='left').pack(anchor='w',pady=(6,0))
    left=tk.IntVar(value=seconds)
    msg=label(body,'',10,GREEN,wraplength=400,justify='left');msg.pack(anchor='w',pady=(12,0))
    label(body,'Aplikasi ditutup, dicadangkan, diperbarui, lalu dibuka kembali otomatis. Data akun tidak berubah.',
          9,DIM,wraplength=400,justify='left').pack(anchor='w',pady=(4,0))
    row=tk.Frame(body,bg=PANEL);row.pack(fill='x',pady=(16,0))
    state={'alive':True}
    def close():
        state['alive']=False;_update_state['dialog']=None
        try:win.destroy()
        except tk.TclError:pass
    def now():
        close();_apply_ready_update()
    def later():
        _update_state['snooze_until']=time.time()+3600;close()
        status_var.set('Pembaruan %s ditunda 1 jam (atau dipasang saat aplikasi dibuka lagi).'%manifest['version'])
    def tick():
        if not state['alive']:return
        if _app_busy():                       # sinkron/unggah baru dimulai: tunda dulu
            _update_state['snooze_until']=time.time()+60;close();return
        n=left.get()
        msg.config(text='Memperbarui otomatis dalam %d detik…'%n)
        if n<=0:now();return
        left.set(n-1);win.after(1000,tick)
    button(row,'Perbarui sekarang',now,True,icon='refresh').pack(side='left')
    button(row,'Nanti (1 jam)',later,variant='ghost').pack(side='right')
    win.protocol('WM_DELETE_WINDOW',later)
    win.update_idletasks()
    try:
        if root.winfo_viewable():
            x=root.winfo_rootx()+(root.winfo_width()-win.winfo_reqwidth())//2
            y=root.winfo_rooty()+max(40,(root.winfo_height()-win.winfo_reqheight())//3)
        else:
            x=(win.winfo_screenwidth()-win.winfo_reqwidth())//2;y=max(40,(win.winfo_screenheight()-win.winfo_reqheight())//3)
        win.geometry(f'+{x}+{y}')
    except tk.TclError:pass
    tick()

def visible_metric_card(page, kind):
    """Match the metric heading, not translated page title or a generic h5."""
    for heading in METRIC_LABELS[kind]:
        cards = page.locator('.so-card').filter(
            has=page.locator('h6').get_by_text(heading, exact=True))
        if cards.count():
            values = cards.first.locator('h5')
            if values.count():
                return values.first.inner_text(timeout=5000).strip()
    return None

# Only reads rendered, already-authenticated Artist Insights charts; no private API.
# ECharts SVG labels can be in separate SVG groups, so pair by rendered Y position.
REGION_SVG_JS = r"""() => {
  const heading = [...document.querySelectorAll('h1,h2,h3,h4,h5,h6')]
    .find(el => /^(streams by region|stream berdasarkan wilayah|stream menurut wilayah|streams berdasarkan wilayah)$/i.test(el.textContent.trim()));
  if (!heading) return {error: 'Judul Streams by region tidak ditemukan.'};
  let node = heading.parentElement, chart = null;
  for (let i=0; node && i<7; i++, node=node.parentElement) {
    chart = node.querySelector('[_echarts_instance_] svg');
    if (chart) break;
  }
  if (!chart) return {error: 'Grafik SVG Streams by region belum tersedia. Tunggu grafik dimuat.'};
  const visible = el => {const r=el.getBoundingClientRect();return r.width>0 && r.height>0};
  const text = [...chart.querySelectorAll('text')].filter(visible).map(el=>{
    const r=el.getBoundingClientRect();
    return {text:el.textContent.trim(), y:(r.top+r.bottom)/2};
  });
  const countries=text.filter(t=>/^(US|USA|ID|IDN|PH|GB|MY)\s*[-–]\s*.+$/i.test(t.text)
    || /^[A-Z]{2,3}\s*[-–]\s*.+$/.test(t.text));
  const percents=text.filter(t=>/^\d+(?:[.,]\d+)?\s*%$/.test(t.text));
  if (!countries.length || !percents.length)
    return {error:'Nama negara atau persentase SVG tidak ditemukan. Pastikan grafik terlihat penuh.'};
  const matches=[];
  for (const country of countries) {
    const nearest=[...percents].sort((a,b)=>Math.abs(a.y-country.y)-Math.abs(b.y-country.y))[0];
    if (Math.abs(nearest.y-country.y)>13) continue;
    const code=country.text.split(/\s*[-–]\s*/)[0].toUpperCase();
    const value=Number(nearest.text.replace('%','').replace(',','.').trim());
    if (Number.isFinite(value) && value>=0 && value<=100)
      matches.push({code,name:country.text,percent:value});
  }
  const unique=[...new Map(matches.map(x=>[x.code,x])).values()];
  if (!unique.length) return {error:'Persentase dan nama negara tidak sejajar; pembacaan dibatalkan.'};
  return {regions:unique};
}"""

def read_regions(a):
    if soundon_only(a,'Baca Asal Streams'):return
    period=check_range()
    if not period:return
    if not messagebox.askyesno('Periksa filter Artist Insights',
        'Buka ARTIST INSIGHTS → Overview pada Chrome akun ini dan tampilkan grafik Streams by region.\n\n'
        f'Samakan tanggal SoundOn dengan {period[0]} s.d. {period[1]} dan platform dengan {platform_var.get()}.\n'
        'Pastikan filter SoundOn bukan Last 7 Days jika dashboard memilih satu bulan.\n\n'
        'Data disimpan PER ARTIS (bukan otomatis untuk seluruh akun). Lanjut membaca?',parent=root):return
    if not debugger_ready(a):
        messagebox.showwarning('Chrome belum terhubung','Buka akun dari tombol Buka aplikasi, lalu buka Artist Insights.',parent=root)
        return
    status_var.set('Membaca asal Streams '+a['name']+'…')
    def work():
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                browser=pw.chromium.connect_over_cdp(f'http://127.0.0.1:{port_for(a)}',timeout=10000)
                pages=[page for ctx in browser.contexts for page in ctx.pages
                       if 'soundon.global' in page.url and '/analytics/artist' in page.url]
                if not pages:raise ValueError('Buka halaman Artist Insights (bukan Analytics seluruh akun) pada Chrome akun ini.')
                matches=[]
                for page in reversed(pages):
                    result=page.evaluate(REGION_SVG_JS)
                    if result.get('regions'):
                        artist_id=urllib.parse.parse_qs(urllib.parse.urlparse(page.url).query).get('id',[''])[0]
                        if not artist_id:raise ValueError('ID artis tidak ditemukan di URL Artist Insights.')
                        matches.append((artist_id,result['regions'],page.url))
                if not matches:raise ValueError('Grafik Streams by region belum terbaca. Buka Artist Insights → Overview, gulir ke grafik, dan tunggu hingga muncul.')
                artist_id,regions,url=matches[0]
                ui_call(lambda:finish_regions(a,period,artist_id,regions,url))
        except Exception as ex:
            msg=str(ex)
            if 'No module named' in msg and 'playwright' in msg:msg='Playwright belum terpasang. Jalankan app\\install_dependencies.bat.'
            ui_call(lambda m=msg:messagebox.showerror('Gagal membaca asal Streams',m,parent=root))
    threading.Thread(target=work,daemon=True).start()

def finish_regions(a,period,artist_id,regions,url):
    name=simpledialog.askstring('Nama artis',
        'Masukkan nama artis yang sedang dibuka pada Artist Insights.\n'
        'Persentase ini milik artis tersebut, bukan otomatis seluruh akun:',parent=root)
    if not name or not name.strip():return
    start,end=period;platform=platform_var.get()
    row={'start':str(start),'end':str(end),'platform':platform,
         'artist_id':artist_id,'artist_name':name.strip(),'regions':regions,
         'updated':datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
         'source':'SVG Artist Insights; filter tanggal/platform dikonfirmasi pengguna'}
    existing=a.setdefault('region_records',[])
    # Replace a previous reading for the same artist, platform and exact period.
    existing[:]=[old for old in existing if not (str(old.get('artist_id'))==str(artist_id) and old.get('start')==row['start'] and old.get('end')==row['end'] and old.get('platform')==platform)]
    existing.append(row)
    persist();refresh()
    if active_page=='Analytics':
        render_active_page()
    us=next((x['percent'] for x in regions if x['code'] in ('US','USA')),None)
    idn=next((x['percent'] for x in regions if x['code'] in ('ID','IDN')),None)
    fmt=lambda x: ('—' if x is None else f'{x:.2f}%'.replace('.',','))
    text=(f'{a["name"]} · {name.strip()}\n🇮🇩 Indonesia: {fmt(idn)}\n🇺🇸 Amerika Serikat: {fmt(us)}\n'
          f'Periode dikonfirmasi: {start} – {end}\n{len(regions)} wilayah terbaca.')
    warn=DC.region_warnings(idn,us)
    if warn:
        messagebox.showwarning('Peringatan Asal Streams',text+'\n\n⚠ '+' dan '.join(warn).replace('AS','Amerika Serikat').replace('ID','Indonesia')
                               +'. Periksa artis ini.',parent=root)
    else:
        messagebox.showinfo('Asal Streams tersimpan',text,parent=root)

# Saldo di "Penghasilan Saya" bisa disembunyikan (****) dengan ikon mata. Cari teks bintang
# yang terlihat lalu kembalikan posisi ikon terdekat di sebelahnya untuk diklik.
REVEAL_BALANCE_JS = r"""() => {
  const vis = e => { const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0; };
  const masked = [...document.querySelectorAll('body *')].filter(e =>
      [...e.childNodes].some(n => n.nodeType === 3 && /^\s*[*•●]{3,}\s*$/.test(n.textContent)) && vis(e));
  for (const m of masked) {
    const mr = m.getBoundingClientRect();
    let box = m.parentElement;
    for (let k = 0; k < 4 && box; k++, box = box.parentElement) {
      const cand = [...box.querySelectorAll('svg, img, i, [class*="eye"], [class*="Eye"], [role="button"], span, button')]
        .filter(e => e !== m && !e.contains(m) && !m.contains(e) && vis(e))
        .filter(e => !/[A-Za-z0-9]/.test((e.textContent || '').replace(/[*•●]/g, '')))
        .filter(e => { const r = e.getBoundingClientRect(); return r.width <= 48 && r.height <= 48 &&
                         Math.abs((r.top + r.bottom) / 2 - (mr.top + mr.bottom) / 2) < 22 && r.left >= mr.left; });
      if (cand.length) {
        const dist = e => { const r = e.getBoundingClientRect();
          return Math.abs((r.top + r.bottom) / 2 - (mr.top + mr.bottom) / 2) * 3 + (r.left - mr.right); };
        cand.sort((a, b) => dist(a) - dist(b));
        const r = cand[0].getBoundingClientRect();
        return [r.left + r.width / 2, r.top + r.height / 2];
      }
    }
  }
  return null;
}"""

def reveal_balance(page):
    """Klik ikon mata bila saldo masih tersembunyi (****). True bila ada yang diklik."""
    try:
        point=page.evaluate(REVEAL_BALANCE_JS)
        if point:
            page.mouse.click(point[0],point[1])
            page.wait_for_timeout(1200)
            return True
    except Exception:
        pass
    return False

def visible_available_balance(page):
    """Read labelled available balance; retain the known legacy primary card."""
    reveal_balance(page)
    labels=re.compile(r'(?i)saldo\s+(?:yang\s+)?(?:tersedia|dapat\s+ditarik)|available\s+(?:balance|earnings|to\s+(?:withdraw|withdrawal)|for\s+withdrawal)|withdrawable\s+(?:balance|amount)|balance\s+available|jumlah\s+yang\s+dapat\s+ditarik|akun\s+(?:IDR|USD)|(?:IDR|USD)\s+account')
    label_currency=re.compile(r'(?i)akun\s+(IDR|USD)|(IDR|USD)\s+account')
    selectors=['[class*="royalty-page"] [class*="top-card"]',
               '[class*="royalty"] [class*="card"]',
               '[class*="earnings"] [class*="card"]']
    for selector in selectors:
        cards=page.locator(selector)
        for i in range(cards.count()):
            card=cards.nth(i)
            if not card.is_visible():continue
            text=card.inner_text(timeout=5000)
            if not labels.search(text):continue
            if re.search(r'[*•●]{3,}',text):continue          # masih tersembunyi
            lc=label_currency.search(text)
            card_currency=(lc.group(1) or lc.group(2)).upper() if lc else None
            values=card.locator('h2, h3, [class*="amount"], [class*="balance-value"]')
            candidates=[values.nth(j).inner_text(timeout=3000) for j in range(values.count())]+[text]
            for value in candidates:
                value=value.strip()
                if not re.search(r'(?i)\b(?:IDR|USD)\b|Rp|\$',value):
                    # Kartu "Akun IDR/USD": angka tanpa simbol mata uang.
                    if card_currency and re.fullmatch(r'[0-9][0-9., ]*',value):value=value+' '+card_currency
                    else:continue
                try:
                    n,currency=parse_balance(value)
                    return n,currency,value
                except ValueError:continue
    # Previous releases read the first primary top-card amount on My Earnings.
    # Restrict this fallback to that exact legacy DOM, never generic page amounts.
    legacy=page.locator('[class*="royalty-page"] [class*="top-card"] h2 span[style*="overflow-wrap"]')
    if legacy.count() and legacy.first.is_visible():
        text=legacy.first.inner_text(timeout=5000).strip()
        try:
            n,currency=parse_balance(text)
            return n,currency,text
        except ValueError:pass
    return None


def read_visible(a,kind):
    if not is_soundon(a):return edit(a)
    """Read only the currently open, already-authenticated SoundOn page via local CDP."""
    period=check_range() if kind!='balance' else None
    if kind!='balance' and not period:return
    if period:period=(period[0],period[1],platform_var.get())
    if kind in ('streams','listeners'):
        if not messagebox.askyesno('Cocokkan periode SoundOn',
            f'Atur filter tanggal di halaman SoundOn menjadi {period[0]} s.d. {period[1]} '
            f'dan platform menjadi {platform_var.get()} terlebih dahulu.\n\n'
            'Apakah angka '+('Streams' if kind=='streams' else 'Pendengar')+' yang sedang tampil sudah sesuai?',parent=root):return
    if not debugger_ready(a):
        messagebox.showwarning('Chrome belum terhubung',
            'Tutup seluruh jendela Chrome untuk akun ini, klik Buka dari aplikasi, '
            'login jika perlu, lalu buka halaman Analytics atau Penghasilan Saya. '
            'Setelah halaman terlihat, ulangi Baca.\n\n'
            'Chrome yang dibuka sebelum upgrade tidak dapat dibaca otomatis.',parent=root)
        return
    status_var.set('Membaca '+kind+' dari halaman Chrome '+a['name']+'…')
    def work():
        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                browser=pw.chromium.connect_over_cdp(f'http://127.0.0.1:{port_for(a)}',timeout=10000)
                pages=[page for context in browser.contexts for page in context.pages if 'soundon.global' in page.url]
                if not pages:raise ValueError('Tab SoundOn tidak ditemukan pada Chrome akun ini.')
                result=None
                for page in reversed(pages):
                    if kind in ('streams','listeners'):
                        text_value=visible_metric_card(page,kind)
                        if text_value is not None:
                            n,approx=parse_streams_display(text_value)
                            result=(n,approx,text_value)
                            break
                    else:
                        result=visible_available_balance(page)
                        if result is None:
                            try:page.wait_for_selector('[class*="royalty"] h2, [class*="earnings"] h2',state='visible',timeout=4000)
                            except Exception:pass
                            result=visible_available_balance(page)
                        if result is not None:break
                if result is None:raise ValueError('Kartu '+({'streams':'Streams','listeners':'Pendengar / Listeners','balance':'saldo'}[kind])+' tidak ditemukan. Buka Analytics untuk Streams/Pendengar, atau My Earnings untuk saldo tersedia. Tunggu sampai angkanya tampil.')
                ui_call(lambda r=result:finish_read(a,kind,period,r))
        except Exception as ex:
            msg=str(ex)
            if 'No module named' in msg and 'playwright' in msg:msg='Playwright belum terpasang. Jalankan app\\install_dependencies.bat satu kali, lalu coba lagi.'
            ui_call(lambda m=msg:messagebox.showerror('Gagal membaca halaman',m,parent=root))
    threading.Thread(target=work,daemon=True).start()

def finish_read(a,kind,period,result):
    n,approx,raw=result
    now=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if kind=='balance':
        a['balance']=n;a['currency']=approx;a['balance_updated']=now
        persist();refresh()
        messagebox.showinfo('Saldo terbaca',f'{a["name"]}: {account_money(a)}',parent=root)
    else:
        start,end,plat=period
        # Preserve the other metric for this exact date range and platform.
        old=latest(a,start,end,plat)
        record={'start':str(start),'end':str(end),'platform':plat,
                'streams':(n if kind=='streams' else old.get('streams',0) if old else 0),
                'listeners':(n if kind=='listeners' else old.get('listeners',0) if old else 0),
                'updated':now,'source':'visible SoundOn page'}
        if old:
            for key in ('streams_display','streams_approx','listeners_display','listeners_approx'):
                if key in old:record[key]=old[key]
        record[kind+'_display']=raw
        record[kind+'_approx']=approx
        upsert_record(a,record)
        persist();refresh()
        note=' (perkiraan karena SoundOn menyingkat angka)' if approx else ''
        title='Streams' if kind=='streams' else 'Pendengar'
        messagebox.showinfo(title+' terbaca',f'{a["name"]}: {raw} → {number(n)}{note}\nPeriode: {start} s.d. {end}',parent=root)

def edit(a):
    period=check_range()
    if not period:return
    start,end=period; plat=platform_var.get(); old=latest(a,start,end,plat)
    dname=D.of(a);manual_income=not is_soundon(a)
    w=tk.Toplevel(root);w.title(f'Data {dname} — '+a['name']);w.geometry('510x'+('720' if manual_income else '600'));w.configure(bg=PANEL);w.transient(root);w.grab_set()
    label(w,f'Input data dari {dname}',15,bold=True).pack(anchor='w',padx=24,pady=(22,5))
    label(w,f'{start} s.d. {end} · {plat}',10,DIM).pack(anchor='w',padx=24,pady=(0,8))
    label(w,'Angka periode harus sesuai filter. Saldo adalah saldo saat ini.',9,DIM,wraplength=450,justify='left').pack(anchor='w',padx=24,pady=(0,14))
    fields={}
    for name,key,value in [('Streams (periode)','streams',old.get('streams',0) if old else 0),('Pendengar (periode)','listeners',old.get('listeners',0) if old else 0),('Saldo tersedia','balance',format_amount(a.get('balance',0),a.get('currency','IDR')))]:
        row=tk.Frame(w,bg=PANEL);row.pack(fill='x',padx=24,pady=7)
        label(row,name,10,DIM).pack(anchor='w')
        v=tk.StringVar(value=str(value)); fields[key]=v
        tk.Entry(row,textvariable=v,bg=CARD,fg=WHITE,insertbackground=WHITE,relief='flat',font=(FONT,11)).pack(fill='x',ipady=8,pady=(5,0))
    currency_row=tk.Frame(w,bg=PANEL);currency_row.pack(fill='x',padx=24,pady=5)
    label(currency_row,'Mata uang saldo',10,DIM).pack(anchor='w')
    currency_var=tk.StringVar(value=a.get('currency','IDR'))
    ttk.Combobox(currency_row,textvariable=currency_var,values=['IDR','USD'],state='readonly',width=15,style='Dark.TCombobox').pack(anchor='w',pady=4)
    if manual_income:
        # Pendapatan bulanan manual: disimpan sebagai transaksi masuk agar rekap Penghasilan ikut terisi.
        inc_row=tk.Frame(w,bg=PANEL);inc_row.pack(fill='x',padx=24,pady=5)
        month_key=f'{end.year:04d}-{end.month:02d}'
        prev=next((t for t in a.get('transactions',[]) if t.get('remark')=='MANUAL' and str(t.get('date',''))[:7]==month_key),None)
        label(inc_row,f'Pendapatan bulan {BULAN[end.month-1]} {end.year}',10,DIM).pack(anchor='w')
        label(inc_row,'Dalam mata uang saldo. Kosongkan bila belum ada. Muncul di rekap Penghasilan.',8,MUTED,wraplength=450,justify='left').pack(anchor='w')
        income_var=tk.StringVar(value=format_amount(prev['amount'],prev.get('currency','IDR')) if prev else '')
        tk.Entry(inc_row,textvariable=income_var,bg=CARD,fg=WHITE,insertbackground=WHITE,relief='flat',font=(FONT,11)).pack(fill='x',ipady=8,pady=(5,0))
    label(w,'Jumlah HP, artis & lagu diatur lewat ⋯ > Atur jumlah HP, artis & lagu.',9,MUTED).pack(anchor='w',padx=24,pady=(6,0))
    def save_data():
        try:
            values={k:int(v.get().strip().replace('.','').replace(',','').replace(' ','')) for k,v in fields.items() if k in ('streams','listeners')}
            values['balance']=parse_amount(fields['balance'].get(),currency_var.get())
            if any(v<0 for v in values.values()):raise ValueError()
        except ValueError:
            messagebox.showerror('Angka tidak valid','Isi angka positif. Contoh saldo IDR: 4.160.229 atau 4160229; USD: 12,50 atau 12.50.',parent=w);return
        now=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        upsert_record(a,{'start':str(start),'end':str(end),'platform':plat,'streams':values['streams'],'listeners':values['listeners'],'updated':now,'source':'input manual'})
        balance_changed=abs(values['balance']-float(a.get('balance') or 0))>0.004 or currency_var.get()!=a.get('currency','IDR')
        if manual_income:
            raw=income_var.get().strip()
            try:income=parse_amount(raw,currency_var.get()) if raw else None
            except ValueError:
                messagebox.showerror('Angka tidak valid','Pendapatan bulan ini harus angka positif.',parent=w);return
            tx=[t for t in a.get('transactions',[]) if not (t.get('remark')=='MANUAL' and str(t.get('date',''))[:7]==month_key)]
            if income:
                tx.append({'date':month_key+'-28 00:00','kind':'in','amount':income,'currency':currency_var.get(),'balance':values['balance'],
                           'type':'Input manual','status':'Berhasil','remark':'MANUAL'})
            a['transactions']=sorted(tx,key=lambda t:str(t.get('date','')),reverse=True)
        a['balance']=values['balance'];a['currency']=currency_var.get()
        if balance_changed or not a.get('balance_updated'):a['balance_updated']=now
        persist();w.destroy();refresh()
    button(w,'Simpan data periode',save_data,True).pack(anchor='e',padx=24,pady=18)

def panel(parent):return RoundedPanel(parent,outer=parent.cget('bg'))
def clear(parent):
    for c in parent.winfo_children():c.destroy()

# Chrome status is checked in a worker thread; the Tk event loop never waits
# on a localhost socket for every account during search, sort or refresh.
_chrome_status={}
_status_busy=False

def poll_chrome_status():
    global _status_busy
    if _status_busy:return
    _status_busy=True
    snapshot=[(str(a['id']),a) for a in ALL_ACCOUNTS]
    def worker():
        result={key:debugger_ready(a) for key,a in snapshot}
        def done():
            global _status_busy
            _status_busy=False
            if result!=_chrome_status:
                _chrome_status.clear();_chrome_status.update(result)
                sidebar_connected.set(str(sum(bool(v) for v in result.values())))
                # Hanya Dashboard yang menampilkan status Chrome; halaman lain tidak dibangun ulang.
                if active_page=='Dashboard':refresh()
        ui_call(done)
    threading.Thread(target=worker,daemon=True).start()

def _page_key():
    return (DATA_VERSION[0],platform_var.get(),start_var.get(),end_var.get())

def _sync_pages():
    # Halaman dirender ulang hanya bila data atau filter berubah (tidak basi, tidak berat).
    if active_page!='Dashboard' and page_rendered.get(active_page)!=_page_key():
        render_active_page();page_rendered[active_page]=_page_key()

def short_name(text,limit=26):
    text=str(text)
    return text if len(text)<=limit else text[:limit-1].rstrip()+'…'

HARI=['Senin','Selasa','Rabu','Kamis','Jumat','Sabtu','Minggu']
BULAN=['Januari','Februari','Maret','April','Mei','Juni','Juli','Agustus','September','Oktober','November','Desember']
def short_time(value):
    try:return datetime.strptime(str(value)[:19],'%Y-%m-%d %H:%M:%S').strftime('%d/%m %H:%M')
    except (TypeError,ValueError):return str(value or '—')[:16]

def refresh():
    try:
        start=parse_date(start_var.get());end=parse_date(end_var.get())
        if end<start:raise ValueError()
    except ValueError:return
    plat=platform_var.get();query=search_var.get().lower().strip();selected_category=category_var.get()
    data=[]
    for a in accounts:
        if query and query not in a['name'].lower() and query not in str(a['id']):continue
        if selected_category!='Semua Kategori' and account_category(a)!=selected_category:continue
        data.append((a,latest(a,start,end,plat)))
    key=sort_var.get()
    if key=='Streams terbanyak':data.sort(key=lambda x:x[1].get('streams',-1) if x[1] else -1,reverse=True)
    elif key=='Streams tersedikit':data.sort(key=lambda x:x[1].get('streams',float('inf')) if x[1] else float('inf'))
    elif key=='Saldo terbesar':data.sort(key=lambda x:(x[0].get('currency','IDR'),float(x[0].get('balance',0))),reverse=True)
    elif key=='Nama A–Z':data.sort(key=lambda x:x[0]['name'].lower())
    total_stream=sum(r.get('streams',0) for a,r in data if r)
    total_listeners=sum(r.get('listeners',0) for a,r in data if r)
    total_balance=grouped_balance([a for a,r in data])
    update_overview(start,end,plat)
    connected=sum(bool(_chrome_status.get(str(a['id']),False)) for a in accounts)
    sidebar_total.set(str(len(accounts)))
    sidebar_connected.set(str(connected))
    last_update.set('Diperbarui lokal: '+datetime.now().strftime('%d/%m/%Y %H:%M'))
    status_var.set(f'{len(data)} akun ditampilkan  ·  {sum(bool(r) for a,r in data)} akun memiliki data periode ini  ·  Streams bertanda ≈ adalah perkiraan')
    now=datetime.now()
    greeting_var.set(f'{UI.greeting(now)}  ·  {HARI[now.weekday()]}, {now.day} {BULAN[now.month-1]} {now.year}')
    if sel_bar.winfo_manager() and not account_table.selected:sel_bar.pack_forget()
    if not account_table.winfo_manager():account_table.pack(fill='both',expand=True,padx=8,pady=8)
    table_rows=[]
    for idx,(a,r) in enumerate(data):
        streams=number(r.get('streams',0)) if r else '—'
        if r and r.get('streams_approx'):streams+=' ≈'
        table_rows.append({'account':a,'idx':str(idx+1),'name':a['name'],'sub':'#'+str(a['id'])+'  ·  '+account_category(a),
            'accent':ACCENTS[idx%len(ACCENTS)],'online':bool(_chrome_status.get(str(a['id']),False)),
            'has_period':bool(r),'streams':streams,'listeners':number(r.get('listeners',0)) if r else '—',
            'hp':number(a.get('phone_count',0)),'artists':number(a.get('artist_count',0)),'songs':number(a.get('song_count',0)),
            'balance':account_money(a) if a.get('balance_updated') else 'Belum dibaca','balance_known':bool(a.get('balance_updated')),
            'chart':r.get('streams',0) if r else None,'updated':short_time(r.get('updated')) if r else '—'})
    account_table.set_rows(table_rows,'Belum ada akun yang cocok. Ubah filter atau klik Tambah Akun.')
    _selection_changed(len(account_table.selected))
    totals_var.set(f'TOTAL  ·  Streams: {number(total_stream)}   ·   Pendengar: {number(total_listeners)}   ·   Saldo: {total_balance}')
    _sync_pages()

def restart_app():
    """Buka ulang aplikasi (dipakai saat mengganti mode tampilan)."""
    app_dir=os.path.dirname(os.path.abspath(__file__))
    bat=_layout.launcher_path(app_dir)
    import updater as _upd
    try:
        if _upd.app_command(app_dir):
            subprocess.Popen(_upd.app_command(app_dir),cwd=app_dir,creationflags=_upd.DETACHED|_upd.CREATE_NO_WINDOW,close_fds=True)
        elif os.name=='nt' and os.path.exists(bat):
            subprocess.Popen(['cmd','/c',bat],cwd=app_dir,creationflags=getattr(subprocess,'CREATE_NEW_CONSOLE',0),close_fds=True)
        else:
            subprocess.Popen([sys.executable,os.path.join(app_dir,'soundon_dashboard.py')],cwd=app_dir)
    except OSError as ex:
        messagebox.showerror('Gagal membuka ulang',str(ex)+'\n\nTutup lalu buka aplikasi secara manual.',parent=root);return
    os._exit(75)

def set_theme(mode):
    if mode==UI.THEME:return
    um=globals().get('upload_manager_window')
    if um is not None and getattr(um,'busy',False):
        messagebox.showinfo('Unggahan berjalan','Tunggu unggahan selesai atau tekan Hentikan sebelum mengganti tampilan.',parent=root);return
    try:UI.save_settings(theme=mode)
    except OSError as ex:
        messagebox.showerror('Gagal menyimpan',str(ex),parent=root);return
    if messagebox.askyesno('Ganti tampilan',('Mode terang' if mode=='light' else 'Mode gelap')+' dipilih.\n\nBuka ulang aplikasi sekarang untuk menerapkannya?',parent=root):
        restart_app()

def move_distributor(a):
    """Pindahkan akun ke distributor lain (profil Chrome & data tetap)."""
    w=tk.Toplevel(root);w.title('Pindahkan distributor');w.configure(bg=PANEL);w.transient(root);w.grab_set();w.resizable(False,False)
    label(w,'Pindahkan '+a['name'],13,bold=True).pack(anchor='w',padx=20,pady=(18,4))
    label(w,'Sekarang: '+D.of(a)+'. Data dan profil Chrome akun tetap; hanya halaman distributornya yang berganti.',9,DIM,wraplength=360,justify='left').pack(anchor='w',padx=20)
    v=tk.StringVar(value=D.of(a))
    ttk.Combobox(w,textvariable=v,values=D.names(),state='readonly',style='Dark.TCombobox').pack(fill='x',padx=20,pady=12,ipady=4)
    def save():
        if v.get()==D.of(a):w.destroy();return
        a['distributor']=v.get();persist();w.destroy();refresh()
        if active_page!='Dashboard':render_active_page()
    acts=tk.Frame(w,bg=PANEL);acts.pack(fill='x',padx=20,pady=(0,16))
    button(acts,'Pindahkan',save,True).pack(side='right')
    button(acts,'Batal',w.destroy,variant='ghost').pack(side='right',padx=6)

def show_actions(a):
    w=tk.Toplevel(root);w.title(a['name']);w.configure(bg=PANEL);w.transient(root);w.resizable(False,False)
    head=tk.Frame(w,bg=PANEL);head.pack(fill='x',padx=20,pady=(20,14))
    avatar(head,a['name'],PURPLE,40,PANEL).pack(side='left',padx=(0,12))
    ht=tk.Frame(head,bg=PANEL);ht.pack(side='left')
    label(ht,a['name'],13,bold=True).pack(anchor='w')
    label(ht,D.of(a)+'  ·  Akun #'+str(a['id'])+'  ·  '+account_category(a),9,DIM).pack(anchor='w')
    first=[('Sinkron akun ini (baca dari SoundOn)','sync',lambda:start_sync(only_ids=[a['id']]),'primary'),
           ('Unggah lagu ke akun ini','music',lambda:quick_upload(a),'secondary')] if is_soundon(a) else \
          [('Isi data (Streams, Saldo, Pendapatan)','edit',lambda:edit(a),'primary'),
           ('Rekam data situs (untuk sinkron otomatis)','sync',lambda:start_discovery(a),'secondary'),
           ('Buka situs '+D.of(a),'external',lambda:open_account(a),'secondary')]
    items=first+[('Ubah nama','edit',lambda:rename(a),'secondary'),
           ('Pindahkan ke distributor lain','music',lambda:move_distributor(a),'secondary'),
           ('Atur jumlah HP, artis & lagu','grid',lambda:edit_account_counts(a),'secondary'),
           ('Pindahkan kategori / negara','tag',lambda:change_category(a),'secondary'),
           ('Hapus akun & profil','trash',lambda:delete(a),'danger')]
    for text,icon_name,fn,variant in items:
        RoundButton(w,text,lambda fn=fn:(w.destroy(),fn()),icon=icon_name,variant=variant,width=320,height=38).pack(padx=20,pady=3)
    tk.Frame(w,bg=PANEL,height=14).pack()
    w.update_idletasks()
    try:w.geometry(f'+{root.winfo_pointerx()-180}+{max(20,root.winfo_pointery()-120)}')
    except tk.TclError:pass

def open_update_settings():
    """Pengaturan pembaruan otomatis dari GitHub Releases + pemeriksaan manual."""
    import updater as upd
    app_dir=os.path.dirname(os.path.abspath(__file__))
    win=tk.Toplevel(root)
    win.title('Pembaruan aplikasi')
    win.configure(bg=PANEL)
    win.transient(root)
    win.resizable(False,False)
    body=tk.Frame(win,bg=PANEL);body.pack(fill='both',expand=True,padx=24,pady=22)
    head=tk.Frame(body,bg=PANEL);head.pack(fill='x')
    icon_badge(head,'cloud',PURPLE,PANEL,40).pack(side='left',padx=(0,12))
    ht=tk.Frame(head,bg=PANEL);ht.pack(side='left')
    label(ht,'Pembaruan Aplikasi',15,bold=True).pack(anchor='w')
    label(ht,'Versi terpasang: '+APP_VERSION,9,DIM).pack(anchor='w')
    cfg=upd.load_config(app_dir)
    label(body,'REPO GITHUB',8,MUTED,bold=True).pack(anchor='w',pady=(20,6))
    repo_var=tk.StringVar(value=cfg.get('github_repo',''))
    UI.styled_entry(body,repo_var,width=52,font_size=10).pack(fill='x',ipady=7)
    label(body,'Format: username/nama-repo',8,MUTED).pack(anchor='w',pady=(4,0))
    auto_var=tk.BooleanVar(value=cfg.get('auto_update',True))
    UI.dark_checkbutton(body,'  Perbarui otomatis setiap kali aplikasi dibuka',auto_var,PANEL).pack(anchor='w',pady=(14,0))
    note_box=UI.RoundedPanel(body,outer=PANEL,color=mix_card(BLUE),radius=10);note_box.pack(fill='x',pady=(14,0))
    note=tk.Frame(note_box,bg=mix_card(BLUE));note.pack(fill='x',padx=14,pady=11)
    UI.icon(note,'info',16,BLUE,mix_card(BLUE)).pack(side='left',anchor='n',padx=(0,9),pady=1)
    label(note,'Aplikasi mencocokkan SHA-256, mencadangkan file lama ke SoundOnAccounts\\update_backups, lalu membuka ulang. '
          'Data akun, antrean, profil Chrome dan soundon.license tidak disentuh.',9,DIM,wraplength=470,justify='left').pack(side='left')
    status=tk.StringVar(value='Belum diperiksa.')
    status_label=tk.Label(body,textvariable=status,bg=PANEL,fg=DIM,font=(FONT,9),wraplength=520,justify='left')
    status_label.pack(anchor='w',pady=(14,0))
    def set_status(text,color=DIM):
        status.set(text);status_label.configure(fg=color)

    def save_source():
        try:repo=upd.normalize_repo(repo_var.get())
        except ValueError as exc:
            messagebox.showerror('Repo tidak valid',str(exc),parent=win);return False
        repo_var.set(repo)
        new_cfg=dict(cfg,github_repo=repo,auto_update=auto_var.get())
        try:upd.save_config(app_dir,new_cfg)
        except OSError as exc:
            messagebox.showerror('Gagal menyimpan',str(exc),parent=win);return False
        cfg.update(new_cfg)
        if active_page=='Pengaturan':render_active_page()
        return True

    def check():
        if not save_source():return
        url=upd.manifest_url_for(cfg)
        if not url:
            messagebox.showinfo('Sumber belum diatur','Isi repo GitHub tempat rilis aplikasi diterbitkan, contoh: username/soundon-update.',parent=win);return
        set_status('Memeriksa pembaruan…',DIM)
        def worker():
            try:
                manifest=upd.read_manifest(url,cfg.get('github_repo',''))
                newer=upd.version_newer(manifest['version'],APP_VERSION)
                def finish():
                    global _restart_for_update
                    if not win.winfo_exists():return
                    if not newer:
                        set_status('✓  Sudah versi terbaru (rilis GitHub: '+manifest['version']+').',GREEN);return
                    set_status('Versi '+manifest['version']+' tersedia. '+str(manifest.get('notes','')),AMBER)
                    if messagebox.askyesno('Pasang pembaruan','Pasang versi '+manifest['version']+' sekarang?\n\nPastikan tidak ada unggahan yang sedang berjalan. '
                                           'Aplikasi akan ditutup, dicadangkan, lalu dibuka kembali.',parent=win):
                        set_status('Mengunduh pembaruan…',DIM);win.update_idletasks()
                        try:upd.begin_update(manifest,app_dir,sys.executable,BASE)
                        except Exception as exc:
                            messagebox.showerror('Pembaruan gagal',str(exc),parent=win);set_status('Pembaruan gagal: '+str(exc),RED);return
                        _restart_for_update=True
                        root.destroy()
                ui_call(finish)
            except Exception as exc:
                msg=str(exc)
                if 'HTTP Error 404' in msg:msg='Belum ada rilis di repo ini (manifest.json tidak ditemukan), atau repo bersifat privat.'
                ui_call(lambda m=msg: set_status('Gagal memeriksa: '+m,RED) if win.winfo_exists() else None)
        threading.Thread(target=worker,daemon=True).start()
    actions=tk.Frame(body,bg=PANEL);actions.pack(fill='x',pady=(18,0))
    button(actions,'Periksa sekarang',check,True,icon='refresh').pack(side='left',padx=(0,8))
    button(actions,'Simpan',lambda:save_source() and set_status('Pengaturan pembaruan tersimpan.',GREEN),icon='check').pack(side='left')
    button(actions,'Tutup',win.destroy,variant='ghost').pack(side='right')
    win.update_idletasks()
    try:
        x=root.winfo_rootx()+(root.winfo_width()-win.winfo_reqwidth())//2
        y=root.winfo_rooty()+max(40,(root.winfo_height()-win.winfo_reqheight())//3)
        win.geometry(f'+{x}+{y}')
    except tk.TclError:pass


# Dedicated sidebar pages. The dashboard remains mounted behind the page overlay;
# switching pages does not destroy browser sessions or rebuild the main window.
active_page='Dashboard'
page_overlay=None
page_body=None
page_window=None
page_bodies={}
page_windows={}
page_rendered={}
page_title=None
page_subtitle=None
nav_controls={}

def _transfer_key(password, salt):
    try:
        from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
        from cryptography.hazmat.primitives import hashes
        from cryptography.fernet import Fernet
    except ImportError:
        raise RuntimeError('Library cryptography belum terpasang. Jalankan app\\install_dependencies.bat.')
    kdf=PBKDF2HMAC(algorithm=hashes.SHA256(),length=32,salt=salt,iterations=390000)
    return Fernet(base64.urlsafe_b64encode(kdf.derive(password.encode('utf-8'))))

def export_transfer_package():
    if not ALL_ACCOUNTS:
        messagebox.showinfo('Transfer Akun','Belum ada akun untuk diekspor.',parent=root);return
    password=simpledialog.askstring('Password Transfer','Buat password transfer (minimal 8 karakter):',show='*',parent=root)
    if password is None:return
    if len(password)<8:
        messagebox.showerror('Password terlalu pendek','Gunakan minimal 8 karakter.',parent=root);return
    confirm=simpledialog.askstring('Konfirmasi Password','Ulangi password transfer:',show='*',parent=root)
    if confirm!=password:
        messagebox.showerror('Tidak cocok','Konfirmasi password tidak cocok.',parent=root);return
    path=filedialog.asksaveasfilename(title='Ekspor Paket Akun',defaultextension='.sndpack',initialfile='SoundOn_Transfer_'+date.today().isoformat()+'.sndpack',filetypes=[('SoundOn Transfer','*.sndpack')],parent=root)
    if not path:return
    try:
        salt=os.urandom(16);fernet=_transfer_key(password,salt)
        payload={'format':'soundon-transfer-v1','created':datetime.now().isoformat(timespec='seconds'),'accounts':ALL_ACCOUNTS,'categories':categories,'phone_inventory':phone_inventory,'owners':owners}
        encrypted=fernet.encrypt(json.dumps(payload,ensure_ascii=False).encode('utf-8'))
        wrapper={'format':'soundon-transfer-encrypted-v1','salt':base64.b64encode(salt).decode('ascii'),'data':encrypted.decode('ascii')}
        with open(path,'w',encoding='utf-8') as f:json.dump(wrapper,f,ensure_ascii=False)
        messagebox.showinfo('Ekspor berhasil','Paket akun berhasil dibuat.\n\nPassword transfer harus diberikan secara terpisah kepada penerima.\nCookies/session Chrome tidak disertakan.',parent=root)
    except Exception as ex:messagebox.showerror('Ekspor gagal',str(ex),parent=root)

def import_transfer_package():
    path=filedialog.askopenfilename(title='Impor Paket Akun',filetypes=[('SoundOn Transfer','*.sndpack'),('Semua file','*.*')],parent=root)
    if not path:return
    password=simpledialog.askstring('Password Transfer','Masukkan password transfer:',show='*',parent=root)
    if password is None:return
    try:
        from cryptography.fernet import InvalidToken
        with open(path,encoding='utf-8') as f:wrapper=json.load(f)
        salt=base64.b64decode(wrapper['salt']);fernet=_transfer_key(password,salt)
        payload=json.loads(fernet.decrypt(wrapper['data'].encode('ascii')).decode('utf-8'))
        incoming=payload.get('accounts',[])
        if not isinstance(incoming,list):raise ValueError('Isi paket tidak valid.')
    except Exception as ex:
        msg='Password transfer salah atau paket rusak.' if ex.__class__.__name__=='InvalidToken' else str(ex)
        messagebox.showerror('Impor gagal',msg,parent=root);return
    choice=messagebox.askyesnocancel('Cara Impor',f'Ditemukan {len(incoming)} akun.\n\nYA = Gabungkan dengan data saat ini\nTIDAK = Ganti seluruh data akun\nBATAL = Batalkan',parent=root)
    if choice is None:return
    # ID akun menentukan folder profil Chrome (Account_<id>). ID yang bentrok dengan
    # profil yang sudah ada diberi ID baru agar akun tidak memakai login akun lain.
    def used_profile_ids():
        ids=set()
        try:
            for name in os.listdir(BASE):
                m=re.fullmatch(r'Account_(\d+)',name)
                if m and os.path.isdir(os.path.join(BASE,name)):ids.add(int(m.group(1)))
        except OSError:pass
        return ids
    if choice is False:
        taken=used_profile_ids()
        kept=[];next_id=max(list(taken)+[int(x.get('id',0) or 0) for x in incoming]+[0])+1
        for src in incoming:
            item=dict(src)
            try:item_id=int(item.get('id'))
            except (TypeError,ValueError):item_id=None
            if item_id is None or item_id in taken or item_id in {k['id'] for k in kept}:
                item_id=next_id;next_id+=1
            item['id']=item_id;kept.append(item)
        ALL_ACCOUNTS.clear();ALL_ACCOUNTS.extend(kept)
    else:
        # Merge as new local accounts; assign fresh IDs so profiles never collide.
        next_id=max([int(a.get('id',0)) for a in ALL_ACCOUNTS]+list(used_profile_ids())+[0])+1
        for src in incoming:
            item=dict(src);item['id']=next_id;next_id+=1
            # Browser session/profile is intentionally recreated locally.
            ALL_ACCOUNTS.append(item)
    for item in ALL_ACCOUNTS:item.setdefault('distributor',D.DEFAULT)
    _chrome_status.clear()
    incoming_owners=payload.get('owners',[])
    if isinstance(incoming_owners,list):
        if choice is False:owners.clear()
        for name in incoming_owners:
            if isinstance(name,str) and name.strip() and name.casefold() not in {x.casefold() for x in owners}:owners.append(name.strip())
        save_owners()
    for c in payload.get('categories',[]):
        if isinstance(c,str) and c.strip() and c.strip() not in categories:categories.append(c.strip())
    inv=payload.get('phone_inventory')
    if isinstance(inv,dict):
        for k in ('tersedia','service','rusak','tidak_terpakai'):
            try: phone_inventory[k]=max(0,int(inv.get(k,phone_inventory.get(k,0))))
            except (TypeError,ValueError): pass
        phone_inventory['catatan']=str(inv.get('catatan',phone_inventory.get('catatan','')))
        save_phone_inventory()
    persist();save_categories();refresh()
    messagebox.showinfo('Impor berhasil',f'{len(incoming)} akun berhasil diimpor.\nProfil Chrome baru akan digunakan di komputer ini; login ulang ke SoundOn bila diperlukan.',parent=root)

def clean_disk_space():
    import disk_cleanup as DCU
    _set_sync_status('Menghitung ukuran folder SoundOnAccounts…')
    def work():
        try:info=DCU.scan(BASE)
        except Exception as exc:
            ui_call(lambda:messagebox.showerror('Ruang disk','Gagal memeriksa folder:\n'+str(exc)[:300],parent=root));return
        ui_call(lambda:ask(info))
    def ask(info):
        _set_sync_status('')
        can=info['chrome']+info['diagnostics']+info['updates']
        lines=['Ukuran folder SoundOnAccounts: '+DCU.human(info['total']),'',
               'Bisa dibersihkan:',
               '•  Cache Chrome ('+str(info['profiles'])+' profil): '+DCU.human(info['chrome']),
               '•  Rekaman diagnostik & salinan data lama: '+DCU.human(info['diagnostics']),
               '•  Cadangan pembaruan lama: '+DCU.human(info['updates'])]
        if info['chrome_running']:
            lines+=['',str(info['chrome_running'])+' profil dilewati karena Chrome-nya masih terbuka.']
        if can<1024*1024:
            messagebox.showinfo('Ruang disk','\n'.join(lines+['','Tidak ada yang perlu dibersihkan.']),parent=root);return
        lines+=['','Total yang dibebaskan: ± '+DCU.human(can),'',
                'Data akun, cadangan akun, dan login SoundOn TIDAK dihapus. Lanjutkan?']
        if not messagebox.askyesno('Bersihkan ruang disk','\n'.join(lines),parent=root):return
        _set_sync_status('Membersihkan…')
        def run():
            try:
                freed,skipped=DCU.clean(BASE)
                msg='Dibebaskan '+DCU.human(freed)+'.'+(('\n'+str(skipped)+' profil dilewati karena Chrome masih terbuka.') if skipped else '')
                ui_call(lambda:(_set_sync_status(''),messagebox.showinfo('Selesai',msg,parent=root)))
            except Exception as exc:
                ui_call(lambda:(_set_sync_status(''),messagebox.showerror('Ruang disk',str(exc)[:300],parent=root)))
        threading.Thread(target=run,daemon=True).start()
    threading.Thread(target=work,daemon=True).start()

_clean_lock=threading.Lock()
def _auto_clean_profiles(force=True):
    """Hemat ruang: hapus cache & data komponen Chrome di profil akun yang Chrome-nya tertutup.
    Login SoundOn (cookie/Local Storage) tidak disentuh. Saat aplikasi dibuka: sekali sehari."""
    if _sync_state.get('running') or not _clean_lock.acquire(blocking=False):return
    try:
        today=date.today().isoformat()
        if not force and UI.load_settings().get('auto_clean_date')==today:return
        import disk_cleanup as DCU
        freed,_skipped=DCU.clean(BASE,chrome=True,diagnostics=True,updates=True)
        try:UI.save_settings(auto_clean_date=today)
        except OSError:pass
        if freed>=10*1024*1024:
            try:_sync_log('Hemat ruang: '+DCU.human(freed)+' cache Chrome dibersihkan otomatis')
            except Exception:pass
    except Exception:
        pass
    finally:
        _clean_lock.release()

def _schedule_auto_clean():
    # beri waktu Chrome akun tertutup sepenuhnya; jalankan di belakang agar tampilan tidak tersendat
    threading.Timer(25,_auto_clean_profiles).start()

def _auto_prune_diagnostics():
    try:
        import disk_cleanup as DCU
        DCU.prune_endpoints(BASE)
        AS.prune_backups(BASE)
    except Exception:
        pass
    _auto_clean_profiles(force=False)
threading.Thread(target=_auto_prune_diagnostics,daemon=True).start()

def backup_account_data():
    path=filedialog.asksaveasfilename(title='Cadangkan data akun',defaultextension='.json',
        initialfile='soundon_accounts_backup_'+date.today().isoformat()+'.json',
        filetypes=[('JSON','*.json')],parent=root)
    if not path:return
    try:
        with open(path,'w',encoding='utf-8') as f:
            json.dump({'accounts':ALL_ACCOUNTS,'categories':categories,'phone_inventory':phone_inventory,'owners':owners},f,ensure_ascii=False,indent=2)
        messagebox.showinfo('Backup berhasil','Data akun, kategori, dan inventaris HP berhasil dicadangkan. Profil Chrome tidak termasuk.',parent=root)
    except OSError as ex:messagebox.showerror('Backup gagal',str(ex),parent=root)

def render_login_settings():
    """Pengaturan > Kata sandi: kunci aplikasi dengan satu kata sandi."""
    data=AL.load() or {'enabled':False}
    sec=page_section(page_body,'Kata sandi','Kunci aplikasi saat dibuka dengan kata sandi. Ini mengunci tampilan aplikasi; '
                     'file data di folder SoundOnAccounts tidak dienkripsi.','key',PURPLE)
    def store(new):
        try:AL.save(new)
        except OSError as ex:messagebox.showerror('Gagal menyimpan',str(ex),parent=root);return False
        render_active_page();return True
    def ask_new():
        pw=simpledialog.askstring('Kata sandi baru','Kata sandi baru (min. %d karakter):'%AL.MIN_LENGTH,show='•',parent=root)
        if pw is None:return False
        if simpledialog.askstring('Ulangi','Ulangi kata sandi:',show='•',parent=root)!=pw:
            messagebox.showerror('Tidak sama','Kata sandi tidak sama.',parent=root);return False
        try:AL.set_password(data,pw)
        except ValueError as ex:messagebox.showerror('Tidak valid',str(ex),parent=root);return False
        return True
    top=tk.Frame(sec,bg=PANEL);top.pack(fill='x')
    on_var=tk.BooleanVar(value=AL.active(data))
    def toggle_on():
        if on_var.get() and not AL.has_password(data) and not ask_new():
            on_var.set(False);return
        data['enabled']=on_var.get();store(data)
    UI.dark_checkbutton(top,'  Minta kata sandi saat aplikasi dibuka',on_var,PANEL,command=toggle_on).pack(side='left')
    pill(top,'Aktif' if AL.active(data) else 'Tidak aktif',GREEN if AL.active(data) else MUTED,PANEL,9).pack(side='left',padx=10)
    button(top,'Kunci sekarang',lambda:AL.lock(root),icon='key',font_size=9,height=30).pack(side='right')
    acts=tk.Frame(sec,bg=PANEL);acts.pack(fill='x',pady=(12,0))
    def change():
        if ask_new() and store(data):messagebox.showinfo('Tersimpan','Kata sandi disimpan.',parent=root)
    button(acts,'Ganti kata sandi' if AL.has_password(data) else 'Buat kata sandi',change,font_size=9,height=30).pack(side='left')
    created=(data.get('password') or {}).get('created','')
    label(acts,('Dibuat '+created) if created else ('Belum ada kata sandi' if not AL.has_password(data) else ''),9,MUTED).pack(side='left',padx=10)
    label(sec,'Lupa kata sandi: tutup aplikasi, hapus file login.json di folder SoundOnAccounts, lalu buka lagi (data akun tidak terhapus).',
          9,DIM,wraplength=900,justify='left').pack(anchor='w',pady=(10,0))

def page_section(parent,title,description='',icon_name=None,accent=PURPLE):
    box=panel(parent);box.pack(fill='x',padx=8,pady=(10,4))
    inner=tk.Frame(box,bg=PANEL);inner.pack(fill='x',padx=18,pady=14)
    head=tk.Frame(inner,bg=PANEL);head.pack(fill='x',pady=(0,10 if not description else 0))
    if icon_name:icon_badge(head,icon_name,accent,PANEL,34).pack(side='left',padx=(0,12))
    texts=tk.Frame(head,bg=PANEL);texts.pack(side='left',fill='x',expand=True)
    label(texts,title,13,bold=True).pack(anchor='w')
    if description:label(texts,description,9,DIM,wraplength=1000,justify='left').pack(anchor='w',pady=(2,12))
    return inner

def page_metric(parent,title,value,color=PURPLE,icon_name=None):
    box=UI.RoundedPanel(parent,outer=bg_of(parent),color=CARD,radius=10)
    col=len(parent.grid_slaves());parent.grid_columnconfigure(col,weight=1,uniform='page_metric')
    box.grid(row=0,column=col,sticky='nsew',padx=4)
    inner=tk.Frame(box,bg=CARD);inner.pack(fill='both',expand=True,padx=14,pady=12)
    if icon_name:icon_badge(inner,icon_name,color,CARD,34).pack(side='left',padx=(0,12))
    texts=tk.Frame(inner,bg=CARD);texts.pack(side='left',fill='x',expand=True)
    label(texts,title,9,DIM).pack(anchor='w')
    label(texts,value,16,WHITE,bold=True).pack(anchor='w')

def page_account_actions(parent,a):
    action=tk.Frame(parent,bg=PANEL);action.pack(side='right',padx=8)
    items=[('Buka',lambda a=a:open_account(a)),
           ('Streams',lambda a=a:read_visible(a,'streams')),
           ('Pendengar',lambda a=a:read_visible(a,'listeners')),
           ('Saldo',lambda a=a:read_visible(a,'balance'))]
    items.append(('Asal Streams',lambda a=a:read_regions(a)))
    items.append(('Data',lambda a=a:edit(a)))
    items.append(('⋯',lambda a=a:show_actions(a)))
    for title,fn in items:
        if title=='⋯':RoundButton(action,'',fn,icon='more',height=30,padx=7).pack(side='left',padx=2)
        else:button(action,title,fn,title=='Buka',font_size=9,padx=10,height=30).pack(side='left',padx=2)

def commit_ownership_change(change):
    import copy
    before=copy.deepcopy(accounts);previous=owners[:]
    try:
        stamp=datetime.now().strftime('%Y%m%d-%H%M%S-%f')
        for path in (FILE,OWNER_FILE):
            if os.path.isfile(path):shutil.copy2(path,path+'.before-ownership-'+stamp+'.bak')
        change();save_owners();persist()
    except (ValueError,OSError) as exc:
        for a,old in zip(accounts,before):a.clear();a.update(old)
        owners[:]=previous
        try:save_owners();persist()
        except OSError:pass
        messagebox.showerror('Tidak dapat menyimpan',str(exc),parent=root);return
    refresh()

def edit_owner_name(owner):
    name=simpledialog.askstring('Ubah Nama Pemilik','Nama pemilik yang benar:',initialvalue=owner,parent=root)
    if name is not None:commit_ownership_change(lambda:rename_owner(accounts,owners,owner,name))

def delete_owner_name(owner):
    if messagebox.askyesno('Hapus Pemilik',f'Hapus pemilik {owner}?\nArtisnya akan masuk Belum ditentukan. Akun tetap tersimpan.',parent=root):
        commit_ownership_change(lambda:remove_owner(accounts,owners,owner))

def artist_options(a,artist):
    menu=tk.Menu(root,tearoff=False,bg=PANEL,fg=WHITE,activebackground=PURPLE,activeforeground=WHITE)
    menu.add_command(label='Atur Artis & Pemilik',command=lambda:edit_artists(a,target_artist=artist['id'] if artist else None))
    menu.add_command(label='Terakhir sinkron: '+(a.get('balance_updated') or 'Belum pernah'),state='disabled')
    if artist:
        def rename_artist():
            name=simpledialog.askstring('Ubah Nama Artis','Nama artis yang benar:',initialvalue=artist['name'],parent=root)
            if name is None:return
            def change():
                value=name.strip()
                if not value:raise ValueError('Nama artis wajib diisi.')
                if any(x is not artist and x['name'].casefold()==value.casefold() for x in a.get('artists',[])):
                    raise ValueError('Nama artis tersebut sudah ada pada akun ini.')
                artist['name']=value
            commit_ownership_change(change)
        def release():
            if messagebox.askyesno('Lepaskan Artis',f'Lepaskan {artist["name"]} dari pemiliknya?\nArtis bisa dipilih oleh pemilik lain.',parent=root):
                commit_ownership_change(lambda:artist.update(owner=''))
        def delete_artist():
            if messagebox.askyesno('Hapus Artis Permanen',f'Hapus {artist["name"]} dari daftar artis? Akun SoundOn tetap ada.',parent=root):
                commit_ownership_change(lambda:a['artists'].remove(artist))
        menu.add_command(label='Ubah Nama Artis',command=rename_artist)
        if artist.get('owner'):menu.add_command(label='Lepaskan dari Pemilik',command=release)
        menu.add_command(label='Hapus Artis Permanen',command=delete_artist)
        menu.add_separator()
    menu.add_command(label='Kelola Akun SoundOn',command=lambda:show_actions(a))
    menu.tk_popup(root.winfo_pointerx(),root.winfo_pointery())


def fixed_area():
    """Panel di atas daftar yang tetap terlihat saat halaman digulir."""
    box=panel(page_fixed);box.pack(fill='x',pady=(0,12))
    inner=tk.Frame(box,bg=PANEL);inner.pack(fill='x',padx=18,pady=14)
    return inner

def clear_traces(variables):
    """Lepas pemantau variabel dari tampilan sebelumnya (widgetnya sudah dihancurkan)."""
    for var in variables:
        for trace in var.trace_info():
            try:var.trace_remove(*trace)
            except tk.TclError:pass

def stat_row(parent,specs,height=110):
    """Deret kartu ringkasan. specs=[(judul, ikon, nilai, keterangan[, chip, warna])]."""
    row=tk.Frame(parent,bg=PANEL);row.pack(fill='x')
    cards=[]
    for i,spec in enumerate(specs):
        title,icon,value,sub=spec[:4]
        card=DC.StatCard(row,title,icon,height=height);card.grid(row=0,column=i,sticky='nsew',padx=(0 if i==0 else 6,0))
        row.grid_columnconfigure(i,weight=1,uniform='stat')
        card.set(value,sub,*(spec[4:6] if len(spec)>4 else ()))
        cards.append(card)
    return cards

def card_frame(parent,color=None):
    """Kartu ringan: satu Frame bergaris tepi (bukan 5 widget seperti RoundedPanel)."""
    return tk.Frame(parent,bg=color or PANEL,highlightthickness=1,highlightbackground=LINE,highlightcolor=LINE)

def render_owner_card(parent,group,index):
    outer=card_frame(parent)
    body=tk.Frame(outer,bg=PANEL);body.pack(fill='x',padx=16,pady=14)
    top=tk.Frame(body,bg=PANEL);top.pack(fill='x')
    unassigned=group['owner']=='Belum ditentukan'
    avatar(top,group['owner'] if not unassigned else '?',MUTED if unassigned else ACCENTS[index%len(ACCENTS)],44,PANEL).pack(side='left',padx=(0,12))
    if not unassigned:
        owner_actions=tk.Frame(top,bg=PANEL);owner_actions.pack(side='right',padx=(8,0))
        RoundButton(owner_actions,'Ubah Nama',lambda:edit_owner_name(group['owner']),icon='edit',variant='ghost',font_size=9,padx=8,height=28).pack(side='left',padx=2)
        RoundButton(owner_actions,'Hapus',lambda:delete_owner_name(group['owner']),icon='trash',variant='ghost',font_size=9,padx=8,height=28,text_color=RED).pack(side='left',padx=2)
    titles=tk.Frame(top,bg=PANEL);titles.pack(side='left',fill='x',expand=True)
    title=label(titles,group['owner'],14,bold=True,anchor='w',justify='left',wraplength=350)
    title.pack(fill='x')
    titles.bind('<Configure>',lambda e:title.configure(wraplength=max(100,e.width-6)))
    artist_count=sum(entry['artist'] is not None for entry in group['entries'])
    label(titles,f'{artist_count} artis  ·  {len(group["accounts"])} akun SoundOn',9,DIM).pack(anchor='w',pady=(2,0))
    summary_box=tk.Frame(body,bg=mix_card(GREEN));summary_box.pack(fill='x',pady=(12,10))
    summary=tk.Frame(summary_box,bg=mix_card(GREEN));summary.pack(fill='x',padx=14,pady=10)
    linked=list(group['accounts'].values())
    synced=[a for a in linked if a.get('balance_updated')]
    label(summary,'Saldo akun terkait',9,DIM).pack(side='left')
    label(summary,grouped_balance(synced) if synced else 'Belum disinkronkan',13,GREEN if synced else MUTED,bold=True).pack(side='right')
    heading=tk.Frame(body,bg=PANEL);heading.pack(fill='x',pady=(2,6))
    label(heading,'ARTIS',8,MUTED,bold=True).pack(side='left')
    if not unassigned:
        button(heading,'＋  Tambah Artis',lambda:add_owner_artist(group['owner']),variant='subtle',height=28,font_size=9,padx=10).pack(side='right')
    if not group['entries']:
        label(body,'Belum ada artis. Klik Tambah Artis.',10,DIM).pack(anchor='w',pady=10)
    for entry in sorted(group['entries'],key=lambda e:(e['artist']['name'] if e['artist'] else e['account']['name']).casefold()):
        a=entry['account'];artist=entry['artist']
        row_box=tk.Frame(body,bg=CARD);row_box.pack(fill='x',pady=2)
        row=tk.Frame(row_box,bg=CARD);row.pack(fill='x',padx=4)
        row.columnconfigure(0,weight=1)
        name=artist['name'] if artist else a['name']
        name_label=label(row,name,10,WHITE,bold=True,anchor='w',justify='left',wraplength=240)
        name_label.grid(row=0,column=0,sticky='ew',padx=(10,6),pady=10)
        name_label.bind('<Configure>',lambda e,l=name_label:l.configure(wraplength=max(60,e.width-4)))
        has_balance=bool(a.get('balance_updated'))
        income=label(row,account_money(a) if has_balance else 'Belum sinkron',10,
                     GREEN if has_balance else DIM,bold=has_balance,anchor='e')
        income.grid(row=0,column=1,sticky='e',padx=(4,8),pady=8)
        actions=tk.Frame(row,bg=CARD);actions.grid(row=0,column=2,sticky='e',padx=(0,7),pady=6)
        RoundButton(actions,'Sinkron' if is_soundon(a) else 'Data',lambda a=a:read_visible(a,'balance'),icon='sync' if is_soundon(a) else 'edit',bg_color=CARD,font_size=9,padx=8,height=28).pack(side='left',padx=2)
        RoundButton(actions,'Buka',lambda a=a:open_balance(a),icon='external',bg_color=CARD,font_size=9,padx=8,height=28).pack(side='left',padx=2)
        RoundButton(actions,'',lambda a=a,artist=artist:artist_options(a,artist),icon='more',bg_color=CARD,height=28,padx=6).pack(side='left',padx=2)
    return outer


_render_token=[0]
def build_in_batches(builders,place,batch=4):
    """Bangun kartu sedikit demi sedikit agar jendela tetap responsif (tidak 'Not Responding')."""
    token=_render_token[0]
    def run(i=0):
        if token!=_render_token[0]:return      # halaman sudah diganti/dirender ulang
        for b in builders[i:i+batch]:
            try:place(b())
            except tk.TclError:return
        if i+batch<len(builders):root.after(1,lambda:run(i+batch))
        else:root.after_idle(_page_region)
    run()

def render_active_page():
    if active_page=='Dashboard' or page_body is None:return
    _render_token[0]+=1
    # Simpan posisi gulir: render ulang (mis. setelah Sinkron) tidak melompat ke atas.
    keep=page_canvas.yview()[0] if page_canvas is not None else 0
    clear(page_body);clear(page_fixed)
    # Frame kosong tidak mengecil sendiri di Tk: tanpa ini halaman tanpa ringkasan tetap (Inventaris,
    # Pengaturan) menyisakan ruang kosong setinggi ringkasan halaman sebelumnya.
    page_fixed.configure(height=1)
    def restore(pos=keep):
        try:
            page_body.update_idletasks()
            _page_region()
            page_canvas.yview_moveto(pos)
        except tk.TclError:pass
    root.after(0,restore)
    try:start=parse_date(start_var.get());end=parse_date(end_var.get())
    except ValueError:start=end=date.today()
    platform=platform_var.get()
    if active_page=='Semua Distributor':
        stats={n:distributor_stats(n,start,end) for n in D.names()}
        used=[n for n in D.names() if stats[n]['count']]
        month=_last_full_month();y,m=map(int,month.split('-'))
        tot=lambda key:sum(stats[n][key] for n in used)
        cur_sum=lambda field,c:sum(stats[n][field].get(c,0) for n in used)
        top=fixed_area()
        stat_row(top,[('Distributor dipakai','grid',str(len(used)),f'dari {len(D.names())} distributor terdaftar'),
                      ('Total akun','users',number(tot('count')),f'{number(tot("phones"))} HP dipakai'),
                      ('Streams periode ini','wave',number(tot('streams')),f'{tot("read")} akun terbaca · {start.strftime("%d/%m")}–{end.strftime("%d/%m")}'),
                      ('Saldo tersedia','wallet',money(cur_sum('saldo','IDR'),'IDR'),'dan '+money(cur_sum('saldo','USD'),'USD')+' (tidak dijumlahkan)'),
                      ('Pendapatan '+BULAN_PENDEK[m-1]+' '+str(y),'chart',money(cur_sum('income','IDR'),'IDR'),
                       'dan '+money(cur_sum('income','USD'),'USD')+' · semua distributor')])
        # ---- Kartu per distributor
        sec=page_section(page_body,'Distributor','Klik Buka untuk melihat Dashboard, Daftar Akun, Analytics, dan Penghasilan distributor itu. '
                         'SoundOn tersinkron otomatis; distributor lain diisi lewat tombol Data.','grid',PURPLE)
        grid=tk.Frame(sec,bg=PANEL);grid.pack(fill='x')
        cols=3
        for c in range(cols):grid.grid_columnconfigure(c,weight=1,uniform='dist')
        shown=used if used else [D.DEFAULT]
        for i,n in enumerate(shown+['＋']):
            shell=UI.RoundedPanel(grid,outer=PANEL,color=CARD,radius=14);shell.grid(row=i//cols,column=i%cols,sticky='nsew',padx=(0 if i%cols==0 else 6,0),pady=(0,8))
            inner=tk.Frame(shell,bg=CARD);inner.pack(fill='both',expand=True,padx=16,pady=14)
            if n=='＋':
                label(inner,'Tambah distributor lain',11,bold=True).pack(anchor='w')
                label(inner,'Pilih dari daftar (DistroKid, TuneCore, CD Baby, …) atau tambahkan nama sendiri.',9,DIM,wraplength=300,justify='left').pack(anchor='w',pady=(4,10))
                others=[x for x in D.names() if x not in shown]
                acts=tk.Frame(inner,bg=CARD);acts.pack(fill='x')
                menu_button(acts,'Pilih distributor',[(x,lambda x=x:set_distributor(x)) for x in others]+[None,('Distributor lain (ketik nama)…',add_distributor)],
                            icon='plus',height=32,font_size=9).pack(side='left')
                continue
            st=stats[n];auto=D.is_auto(n)
            head_r=tk.Frame(inner,bg=CARD);head_r.pack(fill='x')
            avatar(head_r,n[:2].upper(),ACCENTS[i%len(ACCENTS)],34,CARD).pack(side='left',padx=(0,10))
            label(head_r,n,13,bold=True).pack(side='left')
            pill(head_r,'Sinkron otomatis' if auto else 'Input manual',GREEN if auto else AMBER,CARD,8).pack(side='right')
            grid2=tk.Frame(inner,bg=CARD);grid2.pack(fill='x',pady=(12,10))
            for j,(cap,val) in enumerate([('Akun',number(st['count'])),('Streams',number(st['streams'])),
                                          ('Saldo',money_by_currency(st['saldo'])),('Pendapatan '+BULAN_PENDEK[m-1],money_by_currency(st['income']))]):
                cell=tk.Frame(grid2,bg=CARD);cell.grid(row=j//2,column=j%2,sticky='w',pady=3)
                grid2.grid_columnconfigure(j%2,weight=1,uniform='dc')
                label(cell,cap.upper(),7,MUTED,bold=True).pack(anchor='w')
                label(cell,val,10 if len(val)<22 else 9,WHITE,bold=True).pack(anchor='w')
            acts=tk.Frame(inner,bg=CARD);acts.pack(fill='x')
            button(acts,'Buka dashboard',lambda n=n:set_distributor(n),True,height=30,font_size=9).pack(side='left')
            button(acts,'Daftar akun',lambda n=n:set_distributor(n,'Daftar Akun'),height=30,font_size=9).pack(side='left',padx=6)
        # ---- Perbandingan
        cmp_sec=page_section(page_body,'Perbandingan distributor',f'Streams periode {start} s.d. {end} (Semua Platform) dan pendapatan {BULAN[m-1]} {y}.','chart',BLUE)
        table=DC.GroupTable(cmp_sec,[('d','DISTRIBUTOR',30,'w'),('akun','AKUN',10,'e'),('streams','STREAMS',18,'e'),
                                     ('idr','SALDO IDR',20,'e'),('usd','SALDO USD',14,'e'),('inc','PENDAPATAN',22,'e')],actions_width=90)
        table.pack(fill='x')
        best=max((stats[n]['streams'] for n in used),default=0) or 1
        rows=[]
        for i,n in enumerate(sorted(used,key=lambda n:-stats[n]['streams'])):
            st=stats[n]
            rows.append({'kind':'item','name':n,'accent':ACCENTS[i%len(ACCENTS)],
                'cells':{'d':n,'akun':number(st['count']),'streams':(number(st['streams']),WHITE,True),
                         'idr':money(st['saldo']['IDR'],'IDR') if st['saldo']['IDR'] else '—',
                         'usd':money(st['saldo']['USD'],'USD') if st['saldo']['USD'] else '—','inc':money_by_currency(st['income'])},
                'subs':{'d':'Sinkron otomatis' if D.is_auto(n) else 'Input manual','streams':f'{st["read"]}/{st["count"]} akun terbaca'},
                'bars':{'streams':st['streams']/best},
                'actions':[('Buka',lambda n=n:set_distributor(n),True)]})
        table.set(rows)
    elif active_page=='Daftar Akun':
        v=get_list_vars();clear_traces(v.values())
        month=v['month'].get()
        q=v['q'].get().strip().casefold()
        def match(*texts):return not q or any(q in str(t).casefold() for t in texts)
        def acct_income(a):return money_by_currency(accounts_month([a],month,'income'))
        top=fixed_area()
        bar_f=tk.Frame(top,bg=PANEL);bar_f.pack(fill='x',pady=(0,12))
        button(bar_f,'＋  Tambah Pemilik',add_owner,True).pack(side='left',padx=(0,8))
        ttk.Combobox(bar_f,textvariable=v['view'],values=['Per Pemilik','Per Akun'],state='readonly',width=12,style='Dark.TCombobox').pack(side='left',padx=(0,12))
        label(bar_f,'BULAN',8,MUTED,bold=True).pack(side='left',padx=(0,8))
        MonthButton(bar_f,v['month']).pack(side='left')
        search_box=UI.search_entry(bar_f,v['q'],'Cari pemilik, artis, atau akun…',width=24);search_box.pack(side='right')
        if _list_focus[0]:
            # Halaman dibangun ulang saat mengetik: kembalikan kursor ke kolom cari.
            _list_focus[0]=False
            for w in search_box.winfo_children():
                if isinstance(w,tk.Entry):w.focus_set();w.icursor('end')
        rerender=lambda *_:root.after_idle(render_active_page)
        if v['view'].get()=='Per Pemilik':
            groups=[g for g in owner_groups(accounts,owners)
                    if match(g['owner'],*[e['account']['name'] for e in g['entries']],*[(e['artist'] or {}).get('name','') for e in g['entries']])]
            names=[g['owner'] for g in groups]
            if v['owner'].get() not in names:v['owner'].set(names[0] if names else '')
            idx=names.index(v['owner'].get()) if names else 0
            # ---- Halaman per pemilik: ‹ 1 2 3 … ›
            pager=tk.Frame(top,bg=PANEL);pager.pack(fill='x',pady=(0,12))
            label(pager,f'PEMILIK {idx+1 if names else 0} DARI {len(names)}',8,MUTED,bold=True).pack(side='left',padx=(0,10))
            def go(i):
                if names:v['owner'].set(names[max(0,min(len(names)-1,i))]);root.after_idle(render_active_page)
            RoundButton(pager,'‹',lambda:go(idx-1),height=30,padx=10).pack(side='left',padx=(0,4))
            lo=max(0,min(idx-4,len(names)-9));hi=min(len(names),lo+9)
            for i in range(lo,hi):
                text=f'{i+1}  {short_name(names[i],16)}'
                RoundButton(pager,text,lambda i=i:go(i),variant='primary' if i==idx else 'secondary',height=30,font_size=9,padx=10).pack(side='left',padx=2)
            RoundButton(pager,'›',lambda:go(idx+1),height=30,padx=10).pack(side='left',padx=(4,0))
            g=groups[idx] if groups else None
            linked=list(g['accounts'].values()) if g else []
            synced=[a for a in linked if a.get('balance_updated')]
            stat_row(top,[('Artis','music',str(sum(e['artist'] is not None for e in g['entries'])) if g else '0',
                           f'{len(linked)} akun {ACTIVE_DIST[0]}'),
                          ('Saldo','wallet',grouped_balance(synced) if synced else '—','dari sinkron terakhir'),
                          ('Pendapatan '+month,'flag',money_by_currency(accounts_month(linked,month,'income')),
                           f'{sum(1 for a in linked if any(x["income"] for x in TX.month_summary(a.get("transactions"),month).values()))} akun berpendapatan'),
                          ('Ditarik '+month,'export',money_by_currency(accounts_month(linked,month,'out')),'dari riwayat transaksi')])
            if not g:
                label(page_body,'Belum ada pemilik yang cocok. Klik Tambah Pemilik.',11,DIM).pack(pady=24)
            else:
                # Grafik pendapatan 6 bulan pemilik ini (per mata uang yang dimiliki).
                y,mo=map(int,month.split('-'));labels=[]
                for _ in range(6):
                    labels.append('%04d-%02d'%(y,mo));mo-=1
                    if mo==0:y,mo=y-1,12
                labels=labels[::-1]
                currencies=sorted({str(a.get('currency') or 'IDR').upper() for a in linked}) or ['IDR']
                charts=tk.Frame(page_body,bg=PANEL);charts.pack(fill='x',padx=12,pady=(12,0))
                for i,c in enumerate(currencies[:2]):
                    charts.grid_columnconfigure(i,weight=1,uniform='oc')
                    ch=DC.LineChart(charts,f'Pendapatan {g["owner"]} per bulan ({c})',height=200)
                    ch.grid(row=0,column=i,sticky='nsew',padx=(0,6) if i==0 and len(currencies)>1 else (6,0) if i else 0)
                    ch.set(money(accounts_month(linked,month,'income').get(c,0),c)+' · '+month,[BULAN_PENDEK[int(m[5:])-1] for m in labels],
                           [(c,GREEN if c=='IDR' else DC.ACCENT,[accounts_month(linked,m,'income').get(c) for m in labels])])
                table=DC.GroupTable(page_body,[('artis','ARTIS',32,'w'),('akun','AKUN SOUNDON',26,'w'),('saldo','SALDO',20,'e'),('inc','PENDAPATAN '+month,22,'e')],
                                    actions_width=190,empty_text='Belum ada artis. Klik ＋ Artis.')
                table.pack(fill='x',padx=12,pady=12)
                unassigned=g['owner']=='Belum ditentukan'
                rows=[{'kind':'group','title':g['owner'],'sub':f'{len(linked)} akun {ACTIVE_DIST[0]} · pendapatan dihitung per akun',
                       'actions':[] if unassigned else [('＋ Artis',lambda o=g['owner']:add_owner_artist(o),False),
                                                        ('Ubah nama',lambda o=g['owner']:edit_owner_name(o),False),
                                                        ('Hapus',lambda o=g['owner']:delete_owner_name(o),False)]}]
                shown=set()
                for n,e in enumerate(sorted(g['entries'],key=lambda e:(e['account']['name'].casefold(),(e['artist'] or {}).get('name','')))):
                    a=e['account'];art=e['artist'];name=art['name'] if art else a['name']
                    if not match(g['owner'],name,a['name']):continue
                    first=a['id'] not in shown;shown.add(a['id'])
                    inc=accounts_month([a],month,'income');out_=accounts_month([a],month,'out')
                    rows.append({'kind':'item','name':name,'accent':ACCENTS[n%len(ACCENTS)],
                        'cells':{'artis':name,'akun':(a['name'],WHITE,False),
                                 'saldo':((account_money(a),GREEN,True) if a.get('balance_updated') else ('Belum sinkron',MUTED,False)) if first else ('〃',MUTED,False),
                                 'inc':((money_by_currency(inc),WHITE if inc else MUTED,bool(inc)) if first else ('〃',MUTED,False))},
                        'subs':{'artis':'' if art else 'nama akun (belum ada artis)','akun':f'{account_category(a)} · #{a["id"]}',
                                'saldo':short_time(a.get('balance_updated')) if first and a.get('balance_updated') else '',
                                'inc':('ditarik '+money_by_currency(out_)) if first and out_ else ''},
                        'actions':[('Sinkron' if is_soundon(a) else 'Data',lambda a=a:start_sync(only_ids=[a['id']]),True),('Buka',lambda a=a:open_balance(a),False),
                                   ('⋯',lambda a=a,art=art:artist_options(a,art),False)]})
                table.set(rows)
        else:
            synced=[a for a in accounts if a.get('balance_updated')]
            stat_row(top,[('Akun '+ACTIVE_DIST[0],'globe',str(len(accounts)),f'{sum(1 for a in accounts if _chrome_status.get(str(a["id"]),False))} Chrome aktif'),
                          ('Total HP','phone',number(sum(int(a.get('phone_count',0) or 0) for a in accounts)),
                           f'{number(sum(int(a.get("song_count",0) or 0) for a in accounts))} lagu'),
                          ('Saldo akun','wallet',grouped_balance(synced) if synced else '—','dari sinkron terakhir'),
                          ('Pendapatan '+month,'flag',money_by_currency(accounts_month(accounts,month,'income')),'semua akun')])
            table=DC.GroupTable(page_body,[('akun','AKUN',34,'w'),('hp','HP',8,'e'),('artis','ARTIS',8,'e'),('lagu','LAGU',8,'e'),
                                           ('saldo','SALDO',21,'e'),('inc','PENDAPATAN',21,'e')],actions_width=250,
                                empty_text='Belum ada akun yang cocok.')
            table.pack(fill='x',padx=12,pady=12)
            rows=[]
            for cat in categories+sorted({account_category(a) for a in accounts}-set(categories)):
                members=[a for a in accounts if account_category(a)==cat and match(a['name'],a['id'],*[x['name'] for x in a.get('artists',[])])]
                if not members:continue
                linked=[a for a in members if a.get('balance_updated')]
                rows.append({'kind':'group','title':cat,'sub':f'{len(members)} akun · pendapatan {money_by_currency(accounts_month(members,month,"income"))}',
                             'right':grouped_balance(linked) if linked else ''})
                for n,a in enumerate(sorted(members,key=lambda a:a['name'].casefold())):
                    artists=', '.join(x['name'] for x in a.get('artists',[])) or 'belum ada artis'
                    inc=accounts_month([a],month,'income')
                    rows.append({'kind':'item','name':a['name'],'accent':ACCENTS[n%len(ACCENTS)],
                        'cells':{'akun':a['name'],'hp':number(a.get('phone_count',0)),'artis':number(a.get('artist_count',0)),
                                 'lagu':number(a.get('song_count',0)),
                                 'saldo':(account_money(a),GREEN,True) if a.get('balance_updated') else ('Belum sinkron',MUTED,False),
                                 'inc':(money_by_currency(inc),WHITE if inc else MUTED,bool(inc))},
                        'subs':{'akun':f'#{a["id"]} · {artists}','saldo':short_time(a.get('balance_updated')) if a.get('balance_updated') else '',
                                'inc':month},
                        'actions':[('Buka',lambda a=a:open_account(a),True),('Atur',lambda a=a:edit_account_counts(a),False),
                                   ('Artis',lambda a=a:edit_artists(a),False),('⋯',lambda a=a:show_actions(a),False)]})
            table.set(rows)
        # Pilihan berubah → bangun ulang halaman (ringkasan & halaman pemilik ikut berubah).
        _search_job=[None]
        def delayed(*_):
            _list_focus[0]=True
            if _search_job[0]:root.after_cancel(_search_job[0])
            _search_job[0]=root.after(400,render_active_page)
        v['q'].trace_add('write',delayed)
        v['view'].trace_add('write',rerender)
        v['month'].trace_add('write',rerender)
    elif active_page=='Analytics':
        # Periode sama dengan Dashboard (satu periode untuk semua menu).
        analytics_vars=get_analytics_vars()
        try:
            selected_start=parse_date(start_var.get());selected_end=parse_date(end_var.get())
        except ValueError:
            selected_start=selected_end=date.today()
        data=[(a,latest(a,selected_start,selected_end,platform),region_readings(a,selected_start,selected_end,platform)) for a in accounts]
        all_reads=[x for _,_,rs in data for x in rs]
        def mean(key):
            vals=[x[key] for x in all_reads if x[key] is not None]
            return (sum(vals)/len(vals)) if vals else None
        pct=lambda v:'—' if v is None else ('%.1f%%'%v).replace('.',',')
        # Bagian tetap (tidak ikut digulir): periode, filter, ringkasan.
        v=analytics_vars;clear_traces(v.values())
        intro=fixed_area()
        controls=tk.Frame(intro,bg=PANEL);controls.pack(fill='x',pady=(0,12))
        label(controls,'PERIODE',8,MUTED,bold=True).pack(side='left',padx=(0,10))
        PeriodButton(controls,start_var,end_var,refresh).pack(side='left',padx=(0,12))
        for var,values,width in [(v['show'],['Sudah dibaca','Ada peringatan','Belum dibaca','Semua akun'],15),
                                 (v['cat'],['Semua Kategori']+categories,17),
                                 (v['sort'],['Indonesia % tertinggi','Amerika Serikat % tertinggi','Nama A–Z'],24)]:
            ttk.Combobox(controls,textvariable=var,values=values,state='readonly',style='Dark.TCombobox',width=width).pack(side='left',padx=(0,8))
        UI.search_entry(controls,v['q'],'Cari akun atau artis…',width=22).pack(side='right')
        tiles=tk.Frame(intro,bg=PANEL);tiles.pack(fill='x')
        read_accounts=sum(1 for _,_,rs in data if rs)
        warned=[x for x in all_reads if DC.region_warnings(x['id_pct'],x['us_pct'])]
        for i,(title,icon,value,sub) in enumerate([
                ('Akun sudah dibaca','users',f'{read_accounts}/{len(accounts)}',f'{len(accounts)-read_accounts} akun belum dibaca'),
                ('Rata-rata Indonesia','flag',pct(mean('id_pct')),'dari semua artis terbaca'),
                ('Rata-rata AS','globe',pct(mean('us_pct')),'dari semua artis terbaca'),
                ('Artis terbaca','music',str(len(all_reads)),'pada periode ini'),
                ('Peringatan','alert',str(len(warned)),f'AS > {DC.WARN_US}% atau ID > {DC.WARN_ID}%')]):
            card=DC.StatCard(tiles,title,icon,height=110);card.grid(row=0,column=i,sticky='nsew',padx=(0 if i==0 else 6,0))
            tiles.grid_columnconfigure(i,weight=1,uniform='an')
            if title=='Peringatan' and warned:card.set(value,sub,'Periksa',RED)
            else:card.set(value,sub)
        # Daftar per artis (digulir). Hanya tabel yang diperbarui saat filter berubah.
        label(page_body,f'Periode {selected_start} s.d. {selected_end} · {platform}. Persentase milik artis yang dibaca, bukan total akun. '
              'Klik Baca untuk membaca Asal Streams akun itu.',9,MUTED).pack(anchor='w',padx=16,pady=(12,6))
        table=DC.RegionTable(page_body,open_streams,read_regions);table.pack(fill='x',padx=12,pady=(0,12))
        def rows():
            q=v['q'].get().strip().casefold();show=v['show'].get();cat=v['cat'].get();key=v['sort'].get()
            picked=[]
            for idx,(a,r,rs) in enumerate(data):
                if cat!='Semua Kategori' and account_category(a)!=cat:continue
                if show=='Sudah dibaca' and not rs:continue
                if show=='Belum dibaca' and rs:continue
                if show=='Ada peringatan':
                    rs=[x for x in rs if DC.region_warnings(x['id_pct'],x['us_pct'])]
                    if not rs:continue
                if q and q not in a['name'].casefold() and not any(q in x['artist'].casefold() for x in rs):continue
                picked.append((a,r,rs))
            if key=='Nama A–Z':picked.sort(key=lambda x:x[0]['name'].casefold())
            else:
                k='id_pct' if key.startswith('Indonesia') else 'us_pct'
                picked.sort(key=lambda x:max([y[k] for y in x[2] if y[k] is not None] or [-1]),reverse=True)
            out=[]
            for n,(a,r,rs) in enumerate(picked):
                base={'account':a,'name':a['name'],'sub':f'{account_category(a)} · #{a["id"]}','accent':ACCENTS[n%len(ACCENTS)],
                      'streams':number(r.get('streams',0)) if r else '—'}
                if not rs:out.append(dict(base,artist=None,first=True));continue
                k='us_pct' if key.startswith('Amerika') else 'id_pct'
                for j,x in enumerate(sorted(rs,key=lambda y:-(y[k] if y[k] is not None else -1))):
                    out.append(dict(base,first=j==0,**x))
            return out
        def update_table(*_):
            if table.winfo_exists():table.set(rows())
        for var in (v['show'],v['cat'],v['sort'],v['q']):
            var.trace_add('write',update_table)
        update_table()
        if not accounts:label(page_body,'Belum ada akun.',12,DIM).pack(pady=20)
    elif active_page=='Penghasilan':
        # Dua mata uang terpisah (kiri IDR, kanan USD): USD tidak pernah dijumlahkan ke IDR.
        def known(a):return bool(a.get('balance_updated'))
        def amount(a):
            try:return float(a.get('balance') or 0)
            except (ValueError,TypeError):return 0.0
        def cur(a):return str(a.get('currency') or 'IDR').upper()
        v=get_earnings_vars();clear_traces(v.values())
        month=v['month'].get()
        sums={a['id']:TX.month_summary(a.get('transactions'),month) for a in accounts}
        def inc(a,c=None):return (sums[a['id']].get(c or cur(a)) or {}).get('income',0)
        def out(a,c=None):return (sums[a['id']].get(c or cur(a)) or {}).get('out',0)
        total=lambda c,f:sum(f(a,c) for a in accounts)
        saldo=lambda c:sum(amount(a) for a in accounts if cur(a)==c and known(a))
        # ---- Bagian tetap: filter + ringkasan
        top=fixed_area()
        bar_f=tk.Frame(top,bg=PANEL);bar_f.pack(fill='x',pady=(0,12))
        label(bar_f,'BULAN',8,MUTED,bold=True).pack(side='left',padx=(0,8))
        MonthButton(bar_f,v['month']).pack(side='left',padx=(0,12))
        for var,values,width in [(v['show'],['Semua akun','Ada saldo','Ada pendapatan','Saldo 0','Belum dibaca'],14),
                                 (v['sort'],['Saldo terbesar','Pendapatan terbesar','Nama A–Z'],18)]:
            ttk.Combobox(bar_f,textvariable=var,values=values,state='readonly',style='Dark.TCombobox',width=width).pack(side='left',padx=(0,8))
        button(bar_f,'Ekspor CSV',lambda:export_recap_csv(v['month'].get()),icon='export').pack(side='right')
        UI.search_entry(bar_f,v['q'],'Cari akun…',width=20).pack(side='right',padx=(0,8))
        synced=[a.get('balance_updated') for a in accounts if known(a)]
        unread=sum(1 for a in accounts if not known(a))
        stat_row(top,[('Saldo Rupiah','flag',money(saldo('IDR'),'IDR'),('Sinkron '+short_time(max(synced))) if synced else 'Belum disinkronkan'),
                      ('Saldo Dolar AS','globe',money(saldo('USD'),'USD'),f'{unread} akun belum dibaca' if unread else 'Semua akun terbaca'),
                      ('Pendapatan Rupiah','wallet',money(total('IDR',inc),'IDR'),f'{month} · ditarik {money(total("IDR",out),"IDR")}'),
                      ('Pendapatan Dolar AS','wallet',money(total('USD',inc),'USD'),f'{month} · ditarik {money(total("USD",out),"USD")}'),
                      ('Akun berpendapatan','users',f'{sum(1 for a in accounts if inc(a))}/{len(accounts)}',
                       f'{sum(1 for a in accounts if a.get("transactions"))} akun punya riwayat transaksi')])
        # ---- Bagian digulir: grafik 6 bulan + tabel IDR (kiri) & USD (kanan)
        body=tk.Frame(page_body,bg=PANEL);body.pack(fill='x',padx=12,pady=12)
        # Kiri IDR, kanan USD; bila halaman terlalu sempit, ditumpuk atas-bawah.
        side=max(page_canvas.winfo_width(),main.winfo_width()-40)>=1050   # lebar kanvas bisa belum terukur saat pertama dibuka
        body.grid_columnconfigure(0,weight=1,uniform='cur')
        if side:body.grid_columnconfigure(1,weight=1,uniform='cur')
        def months_back(m,n=6):
            y,mo=map(int,m.split('-'));res=[]
            for _ in range(n):
                res.append('%04d-%02d'%(y,mo));mo-=1
                if mo==0:y,mo=y-1,12
            return res[::-1]
        labels=months_back(month);short=[BULAN_PENDEK[int(m[5:])-1] for m in labels]
        series=lambda c:[sum(TX.month_summary(a.get('transactions'),m).get(c,{}).get('income',0) for a in accounts) or None for m in labels]
        tables={}
        for col,(c,title,color) in enumerate([('IDR','Rupiah (IDR)',GREEN),('USD','Dolar AS (USD)',DC.ACCENT)]):
            chart=DC.LineChart(body,f'Pendapatan {title} per bulan',height=210)
            r0,c0=(0,col) if side else (col*2,0)
            pad=((0,6) if col==0 else (6,0)) if side else 0
            chart.grid(row=r0,column=c0,sticky='nsew',padx=pad,pady=(0,12))
            chart.set(money(total(c,inc),c)+' · '+month,short,[(title.split(' (')[0],color,series(c))])
            t=DC.GroupTable(body,[('akun','AKUN',40,'w'),('saldo','SALDO',30,'e'),('inc','PENDAPATAN',30,'e')],actions_width=136,
                            empty_text='Tidak ada akun yang cocok dengan filter.')
            t.grid(row=r0+1,column=c0,sticky='new',padx=pad,pady=(0,12))
            tables[c]=t
        def update_tables(*_):
            q=v['q'].get().strip().casefold();show=v['show'].get();key=v['sort'].get()
            for c,title in (('IDR','Rupiah (IDR)'),('USD','Dolar AS (USD)')):
                t=tables[c]
                if not t.winfo_exists():return
                group=[a for a in accounts if cur(a)==c]
                total_n=len(group)
                group=[a for a in group if (not q or q in a['name'].casefold() or q in str(a['id']))
                       and not (show=='Ada saldo' and not (known(a) and amount(a)>0))
                       and not (show=='Ada pendapatan' and not inc(a,c))
                       and not (show=='Saldo 0' and not (known(a) and amount(a)==0))
                       and not (show=='Belum dibaca' and known(a))]
                if key=='Nama A–Z':group.sort(key=lambda a:a['name'].casefold())
                elif key=='Pendapatan terbesar':group.sort(key=lambda a:inc(a,c),reverse=True)
                else:group.sort(key=lambda a:(known(a),amount(a)),reverse=True)
                hi_s=max([amount(a) for a in group if known(a)] or [0]) or 1
                hi_i=max([inc(a,c) for a in group] or [0]) or 1
                rows=[{'kind':'group','title':title,'sub':f'{len(group)} dari {total_n} akun',
                       'right':'Saldo '+money(saldo(c),c)}]
                for n,a in enumerate(group):
                    i_=inc(a,c);o_=out(a,c)
                    rows.append({'kind':'item',
                        'cells':{'akun':a['name'],'saldo':(account_money(a),GREEN if known(a) and amount(a)>0 else MUTED,True) if known(a) else ('Belum dibaca',MUTED,False),
                                 'inc':(money(i_,c),WHITE if i_ else MUTED,bool(i_))},
                        'subs':{'akun':f'{account_category(a)} · #{a["id"]}',
                                'saldo':short_time(a.get('balance_updated')) if known(a) else '',
                                'inc':('ditarik '+money(o_,c)) if o_ else ('—' if a.get('transactions') else 'belum ada riwayat')},
                        'actions':[('Buka',lambda a=a:open_balance(a),False),('Sinkron' if is_soundon(a) else 'Data',lambda a=a:start_sync(only_ids=[a['id']]),True)]})
                t.set(rows)
        for key in ('show','sort','q'):v[key].trace_add('write',update_tables)
        v['month'].trace_add('write',lambda *_:root.after_idle(render_active_page))
        update_tables()
        if not accounts:label(page_body,'Belum ada akun.',12,DIM).pack(pady=20)
    elif active_page=='Bandingkan':
        # Bandingkan tren Streams harian antar akun dalam satu grafik (pakai daily_streams).
        import math
        v=get_compare_vars();clear_traces(v.values())
        PERIODS=[('7 hari',7),('28 hari',28),('90 hari',90),('180 hari',180)]
        pmap=dict(PERIODS);days=pmap.get(v['period'].get(),28)
        today=date.today()
        dates=[today-timedelta(days=days-1-i) for i in range(days)]
        prevd=[d-timedelta(days=days) for d in dates]
        def win_vals(a,ds):
            store=a.get('daily_streams') or {}
            return [store.get(d.isoformat()) for d in ds]
        have=[]
        for a in accounts:
            vals=win_vals(a,dates)
            if any(x is not None for x in vals):
                cur=sum(x or 0 for x in vals)
                prev=sum(x or 0 for x in win_vals(a,prevd))
                have.append([cur,prev,a,vals])
        have.sort(key=lambda r:r[0],reverse=True)
        grand=sum(r[0] for r in have)
        # ---- Bagian tetap: periode + urut + cari + ringkasan
        top=fixed_area()
        bar_f=tk.Frame(top,bg=PANEL);bar_f.pack(fill='x',pady=(0,12))
        label(bar_f,'PERIODE',8,MUTED,bold=True).pack(side='left',padx=(0,8))
        DC.Segmented(bar_f,[p for p,_ in PERIODS],v['period'].get(),
                     lambda val:(v['period'].set(val),root.after_idle(render_active_page))).pack(side='left')
        ttk.Combobox(bar_f,textvariable=v['sort'],values=['Streams terbanyak','Pertumbuhan tertinggi','Nama A–Z'],
                     state='readonly',style='Dark.TCombobox',width=20).pack(side='left',padx=(12,8))
        UI.search_entry(bar_f,v['q'],'Cari akun…',width=20).pack(side='right')
        avg=round(grand/days) if days else 0
        best=have[0][2]['name'] if have else '—'
        stat_row(top,[('Akun dengan data','users',str(len(have)),f'dari {len(accounts)} akun {ACTIVE_DIST[0]}'),
                      ('Total streams','wave',number(grand),f'{days} hari terakhir · Semua Platform'),
                      ('Rata-rata / hari','pulse',number(avg),'gabungan semua akun'),
                      ('Akun teratas','flag',short_name(best,16),(number(have[0][0])+' streams') if have else '—')])
        # ---- Grafik garis multi-akun (maks. 8 akun teratas; dikelompokkan agar label rapi)
        bucket=max(1,math.ceil(days/14));bidx=[]
        i=0
        while i<days:
            bidx.append((i,min(i+bucket,days)));i+=bucket
        def blabels():
            labs=[];full=[]
            for a,b in bidx:
                d0=dates[a];d1=dates[b-1]
                labs.append(f'{d0.day} {_MONTHS_ID[d0.month-1]}')
                full.append(f'{d0.day}–{d1.day} {_MONTHS_ID[d1.month-1]} {d1.year}' if b-a>1 else f'{d0.day} {_MONTHS_ID[d0.month-1]} {d0.year}')
            return labs,full
        def bucketize(vals):
            out=[]
            for a,b in bidx:
                seg=[x for x in vals[a:b] if x is not None]
                out.append(sum(seg) if seg else None)
            return out
        labs,full=blabels()
        chart=DC.LineChart(page_body,'Tren Streams harian per akun',height=300)
        chart.pack(fill='x',padx=12,pady=(0,12))
        topn=have[:8]
        for rank,r in enumerate(have):
            _account_daily_color[r[2].get('id')]=DC.daily_color(rank)
        series=[(short_name(r[2]['name'],16),DC.daily_color(rank),bucketize(r[3])) for rank,r in enumerate(topn)]
        chart.set(number(grand)+'  ·  '+v['period'].get(),labs,series,
                  empty=('Belum ada data harian untuk dibandingkan.\nData per hari dibaca dari grafik Analytics saat Sinkron berikutnya.'
                         if is_soundon() else f'Perbandingan harian otomatis baru tersedia untuk SoundOn.\nStream harian {ACTIVE_DIST[0]} diisi manual.'))
        if len(have)>len(topn):
            label(page_body,f'Grafik menampilkan 8 akun teratas. Semua {len(have)} akun ada di tabel di bawah.',9,MUTED).pack(anchor='w',padx=24,pady=(0,8))
        # ---- Tabel peringkat: akun · streams (bar) · porsi · perubahan
        tbl=DC.GroupTable(page_body,[('akun','AKUN',40,'w'),('total','STREAMS',26,'e'),('share','PORSI',14,'e'),('chg','vs PERIODE LALU',20,'e')],
                          actions_width=96,empty_text=('Belum ada akun dengan data harian pada periode ini.' if is_soundon()
                                                       else 'Perbandingan harian otomatis baru tersedia untuk SoundOn.'))
        tbl.pack(fill='x',padx=12,pady=(0,12))
        hi=have[0][0] if have else 1
        def fill_cmp(*_):
            if not tbl.winfo_exists():return
            q=v['q'].get().strip().casefold();key=v['sort'].get()
            src=list(have)
            if key=='Nama A–Z':src.sort(key=lambda r:r[2]['name'].casefold())
            elif key=='Pertumbuhan tertinggi':src.sort(key=lambda r:((r[0]-r[1])/r[1]) if r[1] else (9 if r[0] else 0),reverse=True)
            else:src.sort(key=lambda r:r[0],reverse=True)
            vis=[r for r in src if not q or q in r[2]['name'].casefold() or q in str(r[2]['id'])]
            rows=[{'kind':'group','title':'Perbandingan akun','sub':f'{len(vis)} dari {len(have)} akun · {days} hari',
                   'right':number(grand)+' streams'}]
            for cur,prev,a,vals in vis:
                if prev:d=(cur-prev)/prev*100;chg=(f'{d:+.0f}%',GREEN if d>=0 else RED,True)
                elif cur:chg=('baru',GREEN,True)
                else:chg=('—',MUTED,False)
                col=_account_daily_color.get(a.get('id')) or PURPLE
                rows.append({'kind':'item','name':a['name'],'accent':col,
                    'cells':{'akun':(a['name'],WHITE,True),'total':(number(cur),WHITE,True),
                             'share':(_pct(cur,grand),DIM,False),'chg':chg},
                    'subs':{'akun':f'{account_category(a)} · #{a["id"]}','total':f'± {number(round(cur/days))}/hari','chg':(f'{number(prev)} sebelumnya' if prev else 'tanpa pembanding')},
                    'bars':{'total':(cur/hi) if hi else 0},
                    'actions':[('Harian',lambda a=a:open_artist_detail(a),False)]})
            tbl.set(rows)
        for k in ('q','sort'):v[k].trace_add('write',fill_cmp)
        fill_cmp()
        if not accounts:label(page_body,'Belum ada akun.',12,DIM).pack(pady=20)
    elif active_page=='Lagu':
        # Katalog lagu semua akun (dari song/list yang ditangkap saat Sinkron).
        v=get_songs_vars();clear_traces(v.values())
        acct_colors={a['id']:DC.daily_color(i) for i,a in enumerate(accounts)}
        allsongs=[]
        for a in accounts:
            for s in (a.get('songs') or []):
                if isinstance(s,dict):
                    allsongs.append((a,s))
        with_songs=[a for a in accounts if a.get('songs')]
        tot_stream=sum(s.get('stream',0) for _,s in allsongs)
        tot_tt=sum(s.get('tiktok_views',0) for _,s in allsongs)
        tot_save=sum(s.get('saves',0) for _,s in allsongs)
        topsong=max(allsongs,key=lambda x:x[1].get('stream',0),default=None)
        # ---- Bagian tetap: filter + ringkasan
        top=fixed_area()
        bar_f=tk.Frame(top,bg=PANEL);bar_f.pack(fill='x',pady=(0,12))
        label(bar_f,'AKUN',8,MUTED,bold=True).pack(side='left',padx=(0,8))
        ttk.Combobox(bar_f,textvariable=v['acct'],values=['Semua akun']+[a['name'] for a in with_songs],
                     state='readonly',style='Dark.TCombobox',width=22).pack(side='left',padx=(0,8))
        ttk.Combobox(bar_f,textvariable=v['sort'],values=['Streams terbanyak','TikTok terbanyak','Disimpan terbanyak','Terbaru','Nama A–Z'],
                     state='readonly',style='Dark.TCombobox',width=18).pack(side='left',padx=(0,8))
        UI.search_entry(bar_f,v['q'],'Cari lagu / artis…',width=22).pack(side='right')
        stat_row(top,[('Total lagu','headphones',number(len(allsongs)),f'dari {len(with_songs)} akun bersinkron lagu'),
                      ('Total Streams','wave',number(tot_stream),'gabungan semua lagu'),
                      ('TikTok views','pulse',number(tot_tt),f'{number(tot_save)} Disimpan'),
                      ('Lagu teratas','flag',short_name(topsong[1].get('title','—'),16) if topsong else '—',
                       (number(topsong[1].get('stream',0))+' streams') if topsong else '—')])
        # ---- Tabel katalog lagu
        tbl=DC.GroupTable(page_body,[('lagu','LAGU',46,'w'),('stream','STREAMS',18,'e'),('tt','TIKTOK',18,'e'),('save','DISIMPAN',16,'e')],
                          actions_width=18,empty_text=('Belum ada data lagu. Sinkron akun SoundOn sekali lagi untuk membaca daftar lagu.'
                                                       if is_soundon() else f'Katalog lagu otomatis baru tersedia untuk SoundOn.'))
        tbl.pack(fill='x',padx=12,pady=(0,12))
        himax=topsong[1].get('stream',0) if topsong else 1
        def fill_songs(*_):
            if not tbl.winfo_exists():return
            q=v['q'].get().strip().casefold();key=v['sort'].get();pick=v['acct'].get()
            src=[(a,s) for a,s in allsongs if pick=='Semua akun' or a['name']==pick]
            src=[(a,s) for a,s in src if not q or q in str(s.get('title','')).casefold()
                 or q in str(s.get('artist','')).casefold() or q in a['name'].casefold()]
            if key=='Nama A–Z':src.sort(key=lambda x:str(x[1].get('title','')).casefold())
            elif key=='TikTok terbanyak':src.sort(key=lambda x:x[1].get('tiktok_views',0),reverse=True)
            elif key=='Disimpan terbanyak':src.sort(key=lambda x:x[1].get('saves',0),reverse=True)
            elif key=='Terbaru':src.sort(key=lambda x:str(x[1].get('release','')),reverse=True)
            else:src.sort(key=lambda x:x[1].get('stream',0),reverse=True)
            rows=[{'kind':'group','title':'Katalog lagu','sub':f'{len(src)} lagu · Semua Platform',
                   'right':number(sum(s.get('stream',0) for _,s in src))+' streams'}]
            for a,s in src:
                col=acct_colors.get(a['id']) or PURPLE
                ttv=s.get('tiktok_views',0);sv=s.get('saves',0)
                title=s.get('title','(tanpa judul)')
                if s.get('version'):title+=f' ({s["version"]})'
                artist=s.get('artist') or a['name']
                rows.append({'kind':'item','name':title,'accent':col,
                    'cells':{'lagu':(title,WHITE,True),'stream':(number(s.get('stream',0)),WHITE,True),
                             'tt':(number(ttv) if ttv else '—',WHITE if ttv else MUTED,bool(ttv)),
                             'save':(number(sv) if sv else '—',WHITE if sv else MUTED,bool(sv))},
                    'subs':{'lagu':f'{artist}  ·  {a["name"]}','tt':('suka '+number(s.get("tiktok_likes",0))) if s.get('tiktok_likes') else ''},
                    'bars':{'stream':(s.get('stream',0)/himax) if himax else 0}})
            tbl.set(rows)
        for k in ('q','sort','acct'):v[k].trace_add('write',fill_songs)
        fill_songs()
        if not accounts:label(page_body,'Belum ada akun.',12,DIM).pack(pady=20)
        elif not with_songs and is_soundon():
            label(page_body,'Daftar lagu dibaca otomatis saat Sinkron. Sinkron akun SoundOn sekali lagi (versi 4.19.0+) agar katalog lagu terisi.',10,DIM,wraplength=760,justify='left').pack(anchor='w',padx=24,pady=(2,10))
    elif active_page=='Rilisan':
        # Semua album & lagu dari semua akun (dari song/list yang ditangkap saat Sinkron).
        v=get_rilisan_vars();clear_traces(v.values())
        acct_colors={a['id']:DC.daily_color(i) for i,a in enumerate(accounts)}
        allsongs=[(a,s) for a in accounts for s in (a.get('songs') or []) if isinstance(s,dict)]
        with_songs=[a for a in accounts if a.get('songs')]
        def _rel_fmt(rel):
            try:
                if isinstance(rel,dict):
                    f=rel.get('formatted') or ''
                    if len(f)>=10 and f[4]=='-':
                        return '%d %s %s'%(int(f[8:10]),BULAN_PENDEK[int(f[5:7])-1],f[:4])
                    ts=rel.get('timestamp')
                    if ts:
                        dd=datetime.fromtimestamp(int(ts));return '%d %s %d'%(dd.day,BULAN_PENDEK[dd.month-1],dd.year)
            except Exception:pass
            return '—'
        def _rel_key(rel):
            try:
                if isinstance(rel,dict):return str(rel.get('timestamp') or rel.get('formatted') or '')
            except Exception:pass
            return ''
        # Album = grup lagu per (akun, albumId). Judul album diwakili lagu paling banyak stream.
        albums={}
        for a,s in allsongs:
            key=(a['id'],s.get('albumId') or s.get('songId'))
            al=albums.get(key)
            if al is None:
                al=albums[key]={'acct':a,'tracks':0,'stream':0,'rel':s.get('release'),
                                'title':s.get('title'),'artist':s.get('artist') or a['name'],'_top':-1}
            al['tracks']+=1;al['stream']+=s.get('stream',0)
            if s.get('stream',0)>al['_top']:
                al['_top']=s.get('stream',0);al['title']=s.get('title');al['artist']=s.get('artist') or a['name'];al['rel']=s.get('release')
        album_list=list(albums.values())
        n_album,n_lagu=len(album_list),len(allsongs)
        tot_stream=sum(s.get('stream',0) for _,s in allsongs)
        # ---- Bagian tetap: tab Album/Lagu + filter + ringkasan
        top=fixed_area()
        bar_f=tk.Frame(top,bg=PANEL);bar_f.pack(fill='x',pady=(0,12))
        label(bar_f,'TAMPILAN',8,MUTED,bold=True).pack(side='left',padx=(0,8))
        DC.Segmented(bar_f,['Album','Lagu'],v['tab'].get(),
                     lambda val:(v['tab'].set(val),root.after_idle(render_active_page))).pack(side='left')
        ttk.Combobox(bar_f,textvariable=v['acct'],values=['Semua akun']+[a['name'] for a in with_songs],
                     state='readonly',style='Dark.TCombobox',width=20).pack(side='left',padx=(12,8))
        UI.search_entry(bar_f,v['q'],'Cari judul / artis…',width=22).pack(side='right')
        stat_row(top,[('Album','music',number(n_album),f'dari {len(with_songs)} akun'),
                      ('Lagu','headphones',number(n_lagu),'total lagu semua akun'),
                      ('Streams','wave',number(tot_stream),'gabungan semua rilisan'),
                      ('Tampilan','grid',v['tab'].get(),'tab aktif')])
        is_album=(v['tab'].get()=='Album')
        if is_album:
            cols=[('judul','RILISAN',40,'w'),('akun','AKUN',18,'w'),('rilis','RILIS',16,'e'),('lagu','LAGU',10,'e'),('stream','STREAMS',16,'e')]
        else:
            cols=[('judul','LAGU',44,'w'),('akun','AKUN',18,'w'),('rilis','RILIS',16,'e'),('stream','STREAMS',14,'e')]
        tbl=DC.GroupTable(page_body,cols,actions_width=0,
                          empty_text=('Belum ada data rilisan. Sinkron akun SoundOn sekali lagi untuk membaca katalog.'
                                      if is_soundon() else 'Katalog rilisan otomatis baru tersedia untuk SoundOn.'))
        tbl.pack(fill='x',padx=12,pady=(0,12))
        himax=max([al['stream'] for al in album_list]+[s.get('stream',0) for _,s in allsongs]+[1])
        def fill_rel(*_):
            if not tbl.winfo_exists():return
            q=v['q'].get().strip().casefold();pick=v['acct'].get()
            if is_album:
                src=[al for al in album_list if pick=='Semua akun' or al['acct']['name']==pick]
                src=[al for al in src if not q or q in str(al['title']).casefold() or q in str(al['artist']).casefold() or q in al['acct']['name'].casefold()]
                src.sort(key=lambda al:_rel_key(al['rel']),reverse=True)
                rows=[{'kind':'group','title':'Album','sub':f'{len(src)} album · {number(sum(al["stream"] for al in src))} streams','right':''}]
                for al in src:
                    col=acct_colors.get(al['acct']['id']) or PURPLE
                    rows.append({'kind':'item','name':al['title'],'accent':col,
                        'cells':{'judul':(al['title'],WHITE,True),'akun':(al['acct']['name'],col,False),
                                 'rilis':(_rel_fmt(al['rel']),DIM,False),'lagu':(number(al['tracks']),WHITE,False),
                                 'stream':(number(al['stream']),WHITE,True)},
                        'subs':{'judul':al['artist']},'bars':{'stream':(al['stream']/himax) if himax else 0}})
            else:
                src=[(a,s) for a,s in allsongs if pick=='Semua akun' or a['name']==pick]
                src=[(a,s) for a,s in src if not q or q in str(s.get('title','')).casefold() or q in str(s.get('artist','')).casefold() or q in a['name'].casefold()]
                src.sort(key=lambda x:_rel_key(x[1].get('release')),reverse=True)
                rows=[{'kind':'group','title':'Lagu','sub':f'{len(src)} lagu · {number(sum(s.get("stream",0) for _,s in src))} streams','right':''}]
                for a,s in src:
                    col=acct_colors.get(a['id']) or PURPLE
                    title=s.get('title','(tanpa judul)')
                    if s.get('version'):title+=f' ({s["version"]})'
                    rows.append({'kind':'item','name':title,'accent':col,
                        'cells':{'judul':(title,WHITE,True),'akun':(a['name'],col,False),
                                 'rilis':(_rel_fmt(s.get('release')),DIM,False),'stream':(number(s.get('stream',0)),WHITE,True)},
                        'subs':{'judul':s.get('artist') or a['name']},'bars':{'stream':(s.get('stream',0)/himax) if himax else 0}})
            tbl.set(rows)
        for k in ('q','acct'):v[k].trace_add('write',fill_rel)
        fill_rel()
        if not accounts:label(page_body,'Belum ada akun.',12,DIM).pack(pady=20)
        elif not with_songs and is_soundon():
            label(page_body,'Daftar rilisan dibaca otomatis saat Sinkron. Sinkron akun SoundOn sekali lagi agar katalog terisi. (Genre, UPC & Status menyusul.)',10,DIM,wraplength=760,justify='left').pack(anchor='w',padx=24,pady=(2,10))
    elif active_page=='Negara':
        # Perkiraan Streams per negara + estimasi pendapatan (dari Asal Streams per artis).
        v=get_country_vars();clear_traces(v.values())
        rows_all,tot_s,tot_rev,n_acct=country_breakdown(accounts,start,end,platform)
        top=fixed_area()
        bar_f=tk.Frame(top,bg=PANEL);bar_f.pack(fill='x',pady=(0,12))
        label(bar_f,'URUT',8,MUTED,bold=True).pack(side='left',padx=(0,8))
        ttk.Combobox(bar_f,textvariable=v['sort'],values=['Streams terbanyak','Estimasi pendapatan','Nama A–Z'],
                     state='readonly',style='Dark.TCombobox',width=20).pack(side='left',padx=(0,8))
        UI.search_entry(bar_f,v['q'],'Cari negara…',width=20).pack(side='right')
        best=rows_all[0]['name'] if rows_all else '—'
        stat_row(top,[('Negara terbaca','globe',str(len(rows_all)),f'{start.strftime("%d/%m")}–{end.strftime("%d/%m")} · {platform}'),
                      ('Perkiraan Streams','wave',number(tot_s),f'dari {n_acct} akun ber-Asal Streams'),
                      ('Estimasi pendapatan','coins',money(tot_rev,'IDR'),'perkiraan dari pendapatan/stream'),
                      ('Negara teratas','flag',short_name(best,16),(number(rows_all[0]['streams'])+' streams') if rows_all else '—')])
        note=tk.Frame(page_body,bg=PANEL);note.pack(fill='x',padx=12,pady=(0,8))
        label(note,'Perkiraan: Streams akun dibagi rata ke artisnya lalu disebar menurut persentase Asal Streams. '
                   'Estimasi pendapatan memakai rata-rata pendapatan Rupiah per stream (bulan lalu) tiap akun — angka indikatif, bukan laporan resmi.',
              9,MUTED,wraplength=1100,justify='left').pack(anchor='w')
        tbl=DC.GroupTable(page_body,[('negara','NEGARA',40,'w'),('streams','PERKIRAAN STREAMS',24,'e'),('share','PORSI',16,'e'),('rev','ESTIMASI (IDR)',20,'e')],
                          actions_width=18,empty_text=('Belum ada data Asal Streams. Buka Daftar Akun → ⋯ Aksi → "Asal Streams", atau aktifkan "Baca juga Asal Streams" di Pengaturan, lalu Sinkron.'
                                                       if is_soundon() else 'Asal Streams otomatis baru tersedia untuk SoundOn.'))
        tbl.pack(fill='x',padx=12,pady=(0,12))
        hi=rows_all[0]['streams'] if rows_all else 1
        def fill_country(*_):
            if not tbl.winfo_exists():return
            q=v['q'].get().strip().casefold();key=v['sort'].get()
            src=[r for r in rows_all if not q or q in r['name'].casefold() or q in r['code'].casefold()]
            if key=='Nama A–Z':src=sorted(src,key=lambda r:r['name'].casefold())
            elif key=='Estimasi pendapatan':src=sorted(src,key=lambda r:r['revenue'],reverse=True)
            else:src=sorted(src,key=lambda r:r['streams'],reverse=True)
            rows=[{'kind':'group','title':'Negara','sub':f'{len(src)} negara · {platform}','right':number(tot_s)+' streams'}]
            for r in src:
                rev=r['revenue']
                rows.append({'kind':'item','name':r['name'],'accent':PURPLE,
                    'cells':{'negara':(r['name'],WHITE,True),'streams':(number(r['streams']),WHITE,True),
                             'share':(_pct(r['streams'],tot_s),DIM,False),
                             'rev':(money(rev,'IDR') if rev else '—',GREEN if rev else MUTED,bool(rev))},
                    'subs':{'negara':r['code']},
                    'bars':{'streams':(r['streams']/hi) if hi else 0}})
            tbl.set(rows)
        for k in ('q','sort'):v[k].trace_add('write',fill_country)
        fill_country()
        if not accounts:label(page_body,'Belum ada akun.',12,DIM).pack(pady=20)
    elif active_page=='Royalti':
        # Rincian Royalti resmi SoundOn (KPI, tren, saldo per akun, rincian per dimensi,
        # laporan bulanan) — dari a['royalty'] semua akun. Tiru konsol web.
        v=get_royalty_vars();clear_traces(v.values())
        rs=royalty_summary(accounts);cur=rs['currency']
        months=[m for m,_ in rs['trend']]
        top=fixed_area()
        bar_f=tk.Frame(top,bg=PANEL);bar_f.pack(fill='x',pady=(0,12))
        label(bar_f,'GRAFIK',8,MUTED,bold=True).pack(side='left',padx=(0,8))
        DC.Segmented(bar_f,['Per akun','Per toko'],v['mode'].get(),
                     lambda val:(v['mode'].set(val),root.after_idle(render_active_page))).pack(side='left')
        UI.search_entry(bar_f,v['q'],'Cari rincian…',width=20).pack(side='right')
        lm=rs['last_month']
        lm_lbl=(BULAN_PENDEK[int(lm[0][5:7])-1]+' '+lm[0][:4]) if lm else '—'
        stat_row(top,[('Saldo semua akun','wallet',money(rs['balance'],cur),f'{rs["accounts"]} akun'+(' · beberapa mata uang' if rs['mixed'] else '')),
                      (f'Royalti tahun {rs["year"]}','coins',money(rs['year_total'],cur),'tahun berjalan'),
                      ('Bulan penjualan terakhir','calendar',money(lm[1],cur) if lm else '—',lm_lbl),
                      ('Akun bisa tarik dana','flag',f'{rs["withdraw_ok"]} / {rs["accounts"]}','memenuhi minimal')])
        if not rs['accounts']:
            label(page_body,('Belum ada data royalti. Aktifkan "Baca juga Saldo" di Pengaturan lalu Sinkron akun SoundOn (4.29.0+).'
                             if is_soundon() else 'Rincian royalti otomatis baru tersedia untuk SoundOn.'),10,DIM,wraplength=900,justify='left').pack(anchor='w',padx=24,pady=16)
            if not accounts:label(page_body,'Belum ada akun.',12,DIM).pack(pady=20)
        else:
            # ---- Royalti per bulan (Per akun / Per toko), + Saldo per akun di kanan
            rowf=tk.Frame(page_body,bg=BG);rowf.pack(fill='x',padx=12,pady=(0,12))
            leftf=tk.Frame(rowf,bg=BG);leftf.pack(side='left',fill='both',expand=True,padx=(0,6))
            rightf=tk.Frame(rowf,bg=BG);rightf.pack(side='left',fill='both',expand=True,padx=(6,0))
            if len(months)>=2:
                chart=DC.LineChart(leftf,'Royalti per bulan',height=220);chart.pack(fill='both',expand=True)
                labs=[BULAN_PENDEK[int(m[5:7])-1]+' '+m[2:4] for m in months]
                if v['mode'].get()=='Per toko':
                    names=[s['name'] for s in rs['stores'][:8]]
                    series=[(nm,DC.daily_color(i),[rs['trend_stores'].get(m,{}).get(nm,0) for m in months]) for i,nm in enumerate(names)]
                else:
                    names=[p['name'] for p in rs['per_account'][:8]]
                    series=[(nm,DC.daily_color(i),[rs['trend_accounts'].get(m,{}).get(nm,0) for m in months]) for i,nm in enumerate(names)]
                chart.set(money(rs['year_total'],cur),labs,series or [('Royalti',PURPLE,[amt for _,amt in rs['trend']])])
            else:
                UI.RoundedPanel(leftf,outer=BG,color=PANEL,radius=14).pack(fill='both',expand=True)
                label(leftf,'Grafik royalti per bulan tampil setelah ada ≥2 bulan data.',10,DIM).place(relx=0.5,rely=0.5,anchor='center')
            sal=DC.GroupTable(rightf,[('akun','SALDO PER AKUN',52,'w'),('saldo','SALDO',26,'e'),('year','TAHUN INI',22,'e')],
                              actions_width=0,empty_text='Belum ada saldo.')
            sal.pack(fill='both',expand=True)
            acct_colors={a['name']:DC.daily_color(i) for i,a in enumerate(accounts)}
            srows=[{'kind':'group','title':'Saldo per akun','sub':f'{rs["withdraw_ok"]} bisa ditarik','right':money(rs['balance'],cur)}]
            for p in rs['per_account']:
                col=acct_colors.get(p['name']) or PURPLE
                srows.append({'kind':'item','name':p['name'],'accent':col,
                    'cells':{'akun':(p['name'],WHITE,True),
                             'saldo':(money(p['balance'],p['currency']),GREEN if p['withdrawable'] else WHITE,True),
                             'year':(money(p['year'],p['currency']),DIM,False)},
                    'subs':{'akun':'bisa ditarik' if p['withdrawable'] else ''}})
            sal.set(srows)
            # ---- Rincian per dimensi (Toko/Trek/Album/Artis/Wilayah/…)
            order=list(auto_sync.GROUPFIELD_LABELS.values())
            tabs=[t for t in order if t in rs['breakdowns']] or (['Toko'] if rs['stores'] else [])
            if v['bd'].get() not in tabs and tabs:v['bd'].set(tabs[0])
            det=tk.Frame(page_body,bg=PANEL);det.pack(fill='x',padx=12,pady=(0,2))
            label(det,'RINCIAN 12 BULAN TERAKHIR',8,MUTED,bold=True).pack(side='left',padx=(2,10),pady=(2,6))
            if len(tabs)>1:
                DC.Segmented(det,tabs,v['bd'].get(),lambda val:(v['bd'].set(val),root.after_idle(render_active_page))).pack(side='left')
            cur_tab=v['bd'].get() if v['bd'].get() in tabs else (tabs[0] if tabs else 'Toko')
            data=rs['breakdowns'].get(cur_tab) or [{'value':s['name'],'royalty':s['royalty'],'streams':s['streams'],'downloads':s['downloads']} for s in rs['stores']]
            dtot=sum(d['royalty'] for d in data) or rs['total']
            dhi=max([d['royalty'] for d in data]+[1])
            dt=DC.GroupTable(page_body,[('value',cur_tab.upper(),40,'w'),('royalti','ROYALTI',22,'e'),('streams','STREAMS',20,'e'),('unduhan','UNDUHAN',16,'e')],
                             actions_width=0,empty_text='Belum ada rincian. Sinkron akun SoundOn (4.29.0+).')
            dt.pack(fill='x',padx=12,pady=(0,12))
            def fill_det(*_):
                if not dt.winfo_exists():return
                q=v['q'].get().strip().casefold()
                src=[d for d in data if not q or q in str(d['value']).casefold()]
                rows=[{'kind':'group','title':cur_tab,'sub':f'{len(src)} · tahun {rs["year"]}','right':money(dtot,cur)}]
                for d in src:
                    dl=d.get('downloads',0)
                    rows.append({'kind':'item','name':str(d['value']),'accent':PURPLE,
                        'cells':{'value':(str(d['value']),WHITE,True),'royalti':(money(d['royalty'],cur),GREEN if d['royalty'] else MUTED,True),
                                 'streams':(number(d['streams']) if d['streams'] else '—',WHITE if d['streams'] else MUTED,bool(d['streams'])),
                                 'unduhan':(number(dl) if dl else '—',WHITE if dl else MUTED,bool(dl))},
                        'bars':{'royalti':(d['royalty']/dhi) if dhi else 0}})
                dt.set(rows)
            v['q'].trace_add('write',fill_det);fill_det()
            # ---- Laporan bulanan (periode + total, rincian per akun di sub)
            if rs['trend']:
                lt=DC.GroupTable(page_body,[('periode','LAPORAN BULANAN',56,'w'),('total','TOTAL',44,'e')],actions_width=0,empty_text='')
                lt.pack(fill='x',padx=12,pady=(0,12))
                lrows=[{'kind':'group','title':'Laporan bulanan','sub':f'{len(rs["trend"])} bulan','right':money(sum(a for _,a in rs['trend']),cur)}]
                for m,amt in reversed(rs['trend']):
                    per=rs['trend_accounts'].get(m,{})
                    topc=sorted(per.items(),key=lambda x:x[1],reverse=True)[:3]
                    sub='  ·  '.join('%s %s'%(short_name(nm,12),money(val,cur)) for nm,val in topc if val)
                    lrows.append({'kind':'item','name':m,'accent':PURPLE,
                        'cells':{'periode':(BULAN_PENDEK[int(m[5:7])-1]+' '+m[:4],WHITE,True),'total':(money(amt,cur),WHITE,True)},
                        'subs':{'periode':sub}})
                lt.set(lrows)
            label(page_body,'Catatan: royalti '+cur+', nilai kotor sebelum potongan. Dimensi Trek/Album/Artis/Wilayah terisi setelah Sinkron versi 4.29.0+.',
                  9,MUTED,wraplength=1100,justify='left').pack(anchor='w',padx=24,pady=(0,10))
    elif active_page=='Notifikasi':
        # Kotak masuk notifikasi semua akun (dari notice/list yang ditangkap saat Sinkron).
        v=get_notif_vars();clear_traces(v.values())
        acct_colors={a['id']:DC.daily_color(i) for i,a in enumerate(accounts)}
        alln=[]
        with_data=0
        for a in accounts:
            nd=a.get('notices')
            if isinstance(nd,dict):
                with_data+=1
                for it in (nd.get('items') or []):
                    if isinstance(it,dict):alln.append((a,it))
        total=len(alln);unread=sum(1 for _,it in alln if not it.get('read'))
        top=fixed_area()
        bar_f=tk.Frame(top,bg=PANEL);bar_f.pack(fill='x',pady=(0,12))
        label(bar_f,'TAMPILKAN',8,MUTED,bold=True).pack(side='left',padx=(0,8))
        ttk.Combobox(bar_f,textvariable=v['show'],values=['Semua','Belum dibaca'],state='readonly',style='Dark.TCombobox',width=14).pack(side='left',padx=(0,8))
        UI.search_entry(bar_f,v['q'],'Cari notifikasi…',width=22).pack(side='right')
        stat_row(top,[('Total notifikasi','info',number(total),f'dari {with_data} akun bersinkron'),
                      ('Belum dibaca','alert',number(unread),'perlu diperiksa' if unread else 'semua terbaca'),
                      ('Akun dengan notifikasi','users',str(sum(1 for a in accounts if (a.get('notices') or {}).get('items'))),f'dari {len(accounts)} akun'),
                      ('Akun tersinkron','sync',f'{with_data}/{len(accounts)}','notifikasi terbaca saat Sinkron')])
        tbl=DC.GroupTable(page_body,[('notif','NOTIFIKASI',74,'w'),('waktu','WAKTU',26,'e')],
                          actions_width=18,empty_text=('Tidak ada notifikasi. (Notifikasi dibaca otomatis saat Sinkron akun SoundOn 4.25.0+.)'
                                                       if is_soundon() else 'Notifikasi otomatis baru tersedia untuk SoundOn.'))
        tbl.pack(fill='x',padx=12,pady=(0,12))
        def fill_notif(*_):
            if not tbl.winfo_exists():return
            q=v['q'].get().strip().casefold();show=v['show'].get()
            src=[(a,it) for a,it in alln if (show!='Belum dibaca' or not it.get('read'))]
            src=[(a,it) for a,it in src if not q or q in str(it.get('title','')).casefold()
                 or q in str(it.get('body','')).casefold() or q in a['name'].casefold()]
            src.sort(key=lambda x:x[1].get('time',''),reverse=True)
            rows=[{'kind':'group','title':'Kotak masuk','sub':f'{len(src)} notifikasi'+(f' · {unread} belum dibaca' if unread else ''),
                   'right':''}]
            for a,it in src:
                col=acct_colors.get(a['id']) or PURPLE
                rd=it.get('read');title=it.get('title') or 'Notifikasi'
                body=(it.get('body') or '').replace('\n',' ')
                sub=a['name']+(('  ·  '+body[:80]) if body else '')
                rows.append({'kind':'item','name':a['name'],'accent':(MUTED if rd else col),
                    'cells':{'notif':(('' if rd else '● ')+title,WHITE if not rd else DIM,not rd),
                             'waktu':(it.get('time','') or '—',MUTED,False)},
                    'subs':{'notif':sub}})
            tbl.set(rows)
        for k in ('q','show'):v[k].trace_add('write',fill_notif)
        fill_notif()
        if not accounts:label(page_body,'Belum ada akun.',12,DIM).pack(pady=20)
        elif with_data==0 and is_soundon():
            label(page_body,'Notifikasi dibaca otomatis saat Sinkron (versi 4.25.0+). Sinkron akun SoundOn sekali lagi agar kotak masuk terisi.',
                  10,DIM,wraplength=800,justify='left').pack(anchor='w',padx=24,pady=(2,10))
    elif active_page=='Inventaris HP':
        assigned=assigned_phone_count()
        others={k:phone_inventory[k] for k in ('tersedia','service','rusak','tidak_terpakai')}
        total=assigned+sum(others.values())
        with_hp=sum(1 for a in ALL_ACCOUNTS if int(a.get('phone_count',0) or 0)>0)
        # ---- Ringkasan tetap
        top=fixed_area()
        stat_row(top,[('Dipakai akun','phone',number(assigned),f'di {with_hp} dari {len(ALL_ACCOUNTS)} akun'),
                      ('Tersedia','check',number(others['tersedia']),'siap dipakai'),
                      ('Service','wrench',number(others['service']),'sedang diperbaiki'),
                      ('Rusak','alert',number(others['rusak']),'tidak bisa dipakai'),
                      ('Tidak terpakai','circle',number(others['tidak_terpakai']),'disimpan'),
                      ('Total HP','grid',number(total),'semua status')])
        # ---- Komposisi
        comp=page_section(page_body,'Komposisi HP','Perbandingan jumlah HP per status. "Dipakai akun" dihitung otomatis dari jumlah HP setiap akun.','chart',PURPLE)
        bar_c=DC.StackedBar(comp);bar_c.pack(fill='x')
        bar_c.set([('Dipakai akun',assigned,PURPLE),('Tersedia',others['tersedia'],GREEN),('Service',others['service'],BLUE),
                   ('Rusak',others['rusak'],RED),('Tidak terpakai',others['tidak_terpakai'],MUTED)])
        # ---- Ubah jumlah (HP di luar akun)
        edit_sec=page_section(page_body,'Ubah jumlah HP di luar akun',
            'Jangan masukkan HP yang sudah dipakai akun ke status lain. Klik − / + atau ketik angkanya, lalu Simpan.','edit',GREEN)
        form=tk.Frame(edit_sec,bg=PANEL);form.pack(fill='x');values={}
        for i,(title,key,color,hint) in enumerate([('Tersedia','tersedia',GREEN,'siap dipakai'),('Service','service',BLUE,'sedang diperbaiki'),
                                                   ('Rusak','rusak',RED,'tidak bisa dipakai'),('Tidak terpakai','tidak_terpakai',MUTED,'disimpan')]):
            shell=UI.RoundedPanel(form,outer=PANEL,color=CARD,radius=12);shell.grid(row=0,column=i,sticky='nsew',padx=(0 if i==0 else 6,0))
            form.grid_columnconfigure(i,weight=1,uniform='inv')
            item=tk.Frame(shell,bg=CARD);item.pack(fill='both',expand=True,padx=16,pady=14)
            head_row=tk.Frame(item,bg=CARD);head_row.pack(fill='x')
            dot=tk.Canvas(head_row,width=10,height=10,bg=CARD,highlightthickness=0);dot.pack(side='left',padx=(0,8))
            dot.create_oval(1,1,9,9,fill=color,outline='')
            label(head_row,title,10,WHITE,bold=True).pack(side='left')
            label(item,hint,8,MUTED).pack(anchor='w',pady=(2,10))
            row=tk.Frame(item,bg=CARD);row.pack(fill='x')
            var=tk.StringVar(value=str(phone_inventory[key]));values[key]=var
            def step(var=var,d=1):
                try:n=int(var.get().strip() or 0)
                except ValueError:n=0
                var.set(str(max(0,n+d)))
            RoundButton(row,'−',lambda var=var:step(var,-1),height=34,padx=12,font_size=12).pack(side='left')
            tk.Entry(row,textvariable=var,font=(FONT,16,'bold'),fg=WHITE,bg=PANEL,insertbackground=WHITE,relief='flat',justify='center',
                     highlightthickness=1,highlightbackground=LINE,highlightcolor=PURPLE,width=6).pack(side='left',fill='x',expand=True,padx=8,ipady=4)
            RoundButton(row,'+',lambda var=var:step(var,1),height=34,padx=12,font_size=12).pack(side='left')
        label(edit_sec,'CATATAN',8,MUTED,bold=True).pack(anchor='w',pady=(16,6))
        notes=tk.Text(edit_sec,height=3,wrap='word',font=(FONT,10),bg=CARD,fg=WHITE,insertbackground=WHITE,relief='flat',padx=12,pady=10)
        notes.insert('1.0',phone_inventory.get('catatan',''));notes.pack(fill='x',pady=(0,12))
        def save_inventory_form():
            try:
                new_values={k:int(v.get().strip()) for k,v in values.items()}
                if any(n<0 or n>1000000 for n in new_values.values()):raise ValueError()
            except ValueError:
                messagebox.showerror('Jumlah HP tidak valid','Masukkan bilangan bulat 0 sampai 1.000.000.',parent=root);return
            previous=phone_inventory.copy();phone_inventory.update(new_values);phone_inventory['catatan']=notes.get('1.0','end-1c').strip()
            try:save_phone_inventory()
            except OSError as ex:
                phone_inventory.clear();phone_inventory.update(previous);messagebox.showerror('Gagal menyimpan',str(ex),parent=root);return
            render_active_page();messagebox.showinfo('Inventaris tersimpan','Data inventaris HP berhasil disimpan.',parent=root)
        foot=tk.Frame(edit_sec,bg=PANEL);foot.pack(fill='x')
        button(foot,'✓  Simpan Inventaris',save_inventory_form,True).pack(side='left')
        label(foot,'Disimpan di '+INVENTORY_FILE,8,MUTED).pack(side='left',padx=14)
        # ---- HP per akun
        per=page_section(page_body,'HP per akun','Jumlah HP yang dipakai setiap akun (semua distributor). Klik Atur untuk mengubah jumlah HP, artis, dan lagu.','phone',BLUE)
        table=DC.GroupTable(per,[('akun','AKUN',46,'w'),('hp','HP',18,'e'),('artis','ARTIS',18,'e'),('lagu','LAGU',18,'e')],actions_width=90)
        table.pack(fill='x')
        rows=[]
        for cat in categories+sorted({account_category(a) for a in ALL_ACCOUNTS}-set(categories)):
            members=sorted([a for a in ALL_ACCOUNTS if account_category(a)==cat],key=lambda a:-int(a.get('phone_count',0) or 0))
            if not members:continue
            hp_sum=sum(int(a.get('phone_count',0) or 0) for a in members)
            rows.append({'kind':'group','title':cat,'sub':f'{len(members)} akun','right':f'{number(hp_sum)} HP'})
            for n,a in enumerate(members):
                hp=int(a.get('phone_count',0) or 0)
                rows.append({'kind':'item','name':a['name'],'accent':ACCENTS[n%len(ACCENTS)],
                    'cells':{'akun':a['name'],'hp':(number(hp),WHITE if hp else MUTED,bool(hp)),'artis':number(a.get('artist_count',0)),
                             'lagu':number(a.get('song_count',0))},
                    'subs':{'akun':f'{D.of(a)} · #{a["id"]}'+(' · '+a['count_note'][:60] if a.get('count_note') else '')},
                    'actions':[('Atur',lambda a=a:edit_account_counts(a),True)]})
        table.set(rows)
    elif active_page=='Pengaturan':
        import updater as _upd
        _cfg=_upd.load_config(_APP_DIR)
        # Login
        render_login_settings()
        # Distributor
        dsec=page_section(page_body,'Distributor','Alamat situs tiap distributor dipakai tombol Buka akun. SoundOn tersinkron otomatis; '
                          'distributor lain diisi lewat Data. Belum ada distributor yang menyediakan API publik untuk artis.','music',PURPLE)
        drow=tk.Frame(dsec,bg=PANEL);drow.pack(fill='x')
        d_var=tk.StringVar(value=ACTIVE_DIST[0]);u_var=tk.StringVar(value=D.url_for(ACTIVE_DIST[0]))
        dcb=ttk.Combobox(drow,textvariable=d_var,values=D.names(),state='readonly',width=20,style='Dark.TCombobox');dcb.pack(side='left',ipady=3)
        dcb.bind('<<ComboboxSelected>>',lambda e:u_var.set(D.url_for(d_var.get())))
        tk.Entry(drow,textvariable=u_var,bg=CARD,fg=WHITE,insertbackground=WHITE,relief='flat',font=(FONT,10)).pack(side='left',fill='x',expand=True,padx=8,ipady=6)
        def save_url():
            url=u_var.get().strip()
            if url and not re.match(r'https?://',url,re.I):url='https://'+url;u_var.set(url)
            try:D.set_url(d_var.get(),url)
            except OSError as ex:messagebox.showerror('Gagal menyimpan',str(ex),parent=root);return
            messagebox.showinfo('Tersimpan','Alamat '+d_var.get()+' disimpan.',parent=root)
        button(drow,'Simpan alamat',save_url,True,font_size=9,height=30).pack(side='left')
        button(drow,'＋  Tambah distributor',add_distributor,font_size=9,height=30).pack(side='left',padx=(6,0))
        chips=tk.Frame(dsec,bg=PANEL);chips.pack(fill='x',pady=(10,0))
        counts={n:sum(1 for a in ALL_ACCOUNTS if D.of(a)==n) for n in D.names()}
        for n in [n for n in D.names() if counts[n]]:
            pill(chips,f'{n}  ·  {counts[n]} akun',GREEN if D.is_auto(n) else AMBER,PANEL,9).pack(side='left',padx=(0,6),pady=2)
        # Pembaruan
        upd=page_section(page_body,'Pembaruan Aplikasi','Versi baru dipasang otomatis dari GitHub saat aplikasi dibuka, dan diperiksa tiap 20 menit selama aplikasi terbuka.','cloud',PURPLE)
        info_row=tk.Frame(upd,bg=PANEL);info_row.pack(fill='x')
        for cap,val,col in [('Versi terpasang',APP_VERSION,WHITE),
                            ('Pembaruan otomatis','Aktif' if _cfg.get('auto_update') else 'Mati',GREEN if _cfg.get('auto_update') else RED),
                            ('Sumber',_cfg.get('github_repo') or 'Belum diatur',DIM)]:
            cell=tk.Frame(info_row,bg=PANEL);cell.pack(side='left',padx=(0,40))
            label(cell,cap,8,MUTED).pack(anchor='w')
            label(cell,val,11,col,bold=True).pack(anchor='w',pady=(2,0))
        button(info_row,'Periksa Pembaruan',open_update_settings,True,icon='refresh').pack(side='right')
        # Tampilan (mode terang/gelap)
        look=page_section(page_body,'Tampilan','Pilih mode gelap atau terang. Aplikasi dibuka ulang otomatis untuk menerapkannya.','sun',AMBER)
        modes=tk.Frame(look,bg=PANEL);modes.pack(fill='x')
        for col,(mode,title,desc,icon_name) in enumerate([('dark','Mode gelap','Nyaman di ruangan redup.','moon'),
                                                         ('light','Mode terang','Jelas di ruangan terang.','sun')]):
            active=UI.THEME==mode
            preview=UI.PALETTES[mode]
            card=tk.Frame(modes,bg=CARD,highlightthickness=2,highlightbackground=PURPLE if active else LINE,cursor='hand2')
            card.grid(row=0,column=col,sticky='nsew',padx=(0,10));modes.grid_columnconfigure(col,weight=1,uniform='modes')
            sw=tk.Canvas(card,width=120,height=64,bg=CARD,highlightthickness=0);sw.pack(side='left',padx=12,pady=12)
            UI.rounded_rect(sw,0,0,120,64,8,preview['BG']);UI.rounded_rect(sw,0,0,32,64,8,preview['SIDE'])
            UI.rounded_rect(sw,40,10,112,30,5,preview['PANEL']);UI.rounded_rect(sw,40,36,84,54,5,preview['PANEL'])
            UI.rounded_rect(sw,88,38,112,52,4,preview['PURPLE'])
            texts=tk.Frame(card,bg=CARD);texts.pack(side='left',fill='x',expand=True)
            label(texts,title+('  ·  aktif' if active else ''),11,PURPLE if active else WHITE,bold=True).pack(anchor='w')
            label(texts,desc,9,DIM).pack(anchor='w')
            for w in (card,sw,texts)+tuple(texts.winfo_children()):
                w.bind('<ButtonRelease-1>',lambda e,m=mode:set_theme(m))
        # Sinkron otomatis
        cfg=sync_settings()
        syn=page_section(page_body,'Sinkron Otomatis SoundOn','Membaca Streams, Pendengar, Saldo, dan Asal Streams semua akun dari SoundOn sekali sehari. '
                         'Sinkron harian membaca data bulanan: Bulan ini (dan Bulan lalu pada tanggal 1–3).','sync',GREEN)
        en_var=tk.BooleanVar(value=cfg['enabled']);oc_var=tk.BooleanVar(value=cfg['open_closed']);hr_var=tk.StringVar(value='%02d:00'%cfg['hour'])
        bal_var=tk.BooleanVar(value=cfg['balance']);reg_var=tk.BooleanVar(value=cfg['regions'])
        rt_var=tk.BooleanVar(value=cfg['retry_failed']);hid_var=tk.BooleanVar(value=cfg['hidden'])
        tx_var=tk.BooleanVar(value=cfg['transactions'])
        wk_var=tk.StringVar(value=str(cfg['workers']))
        def save_sync(*_):
            try:UI.save_settings(sync_enabled=en_var.get(),sync_open_closed=oc_var.get(),sync_hour=int(hr_var.get()[:2]),
                                 sync_balance=bal_var.get(),sync_regions=reg_var.get(),sync_retry_failed=rt_var.get(),sync_transactions=tx_var.get(),
                                 sync_hidden=hid_var.get(),sync_workers=_sync_workers(wk_var.get()))
            except (OSError,ValueError):pass
        row1=tk.Frame(syn,bg=PANEL);row1.pack(fill='x',pady=(0,6))
        UI.dark_checkbutton(row1,'  Aktifkan sinkron harian pukul',en_var,PANEL,command=save_sync).pack(side='left')
        hr=ttk.Combobox(row1,textvariable=hr_var,values=['%02d:00'%h for h in range(24)],state='readonly',width=7,style='Dark.TCombobox')
        hr.pack(side='left',padx=8);hr.bind('<<ComboboxSelected>>',save_sync)
        UI.dark_checkbutton(syn,'  Buka Chrome akun yang tertutup (diperkecil), lalu tutup lagi setelah dibaca',oc_var,PANEL,command=save_sync).pack(anchor='w')
        UI.dark_checkbutton(syn,'  Baca juga Saldo tersedia (My Earnings)',bal_var,PANEL,command=save_sync).pack(anchor='w')
        UI.dark_checkbutton(syn,'  Baca juga Asal Streams per artis (Indonesia / Amerika Serikat), maks. 12 artis per akun',reg_var,PANEL,command=save_sync).pack(anchor='w')
        UI.dark_checkbutton(syn,'  Baca juga Riwayat Transaksi (untuk Rekap pendapatan bulanan di Penghasilan)',tx_var,PANEL,command=save_sync).pack(anchor='w')
        UI.dark_checkbutton(syn,'  Sembunyikan Chrome sinkron (tanpa jendela; bila SoundOn menolak, akun itu dibaca dengan Chrome diperkecil)',
                            hid_var,PANEL,command=save_sync).pack(anchor='w')
        row_wk=tk.Frame(syn,bg=PANEL);row_wk.pack(fill='x',pady=(2,2))
        label(row_wk,'  Chrome yang berjalan bersamaan',10).pack(side='left')
        wk=ttk.Combobox(row_wk,textvariable=wk_var,values=['1','2','3'],state='readonly',width=4,style='Dark.TCombobox')
        wk.pack(side='left',padx=8);wk.bind('<<ComboboxSelected>>',save_sync)
        label(row_wk,'Lebih banyak = lebih cepat, tetapi komputer lebih berat.',9,MUTED).pack(side='left')
        UI.dark_checkbutton(syn,'  Ulangi otomatis sekali akun yang perlu login, dilewati, atau gagal di akhir sinkron',rt_var,PANEL,command=save_sync).pack(anchor='w')
        label(syn,'Akun yang belum login dilewati dan dicatat di laporan. Platform yang didukung: Semua Platform dan Spotify.',9,MUTED).pack(anchor='w',pady=(6,4))
        info=tk.Frame(syn,bg=PANEL);info.pack(fill='x',pady=(4,0))
        label(info,_sync_state['text'] or cfg['last_summary'] or 'Belum pernah dijalankan.',9,DIM).pack(side='left')
        button(info,'Lihat laporan',open_sync_log,icon='info',font_size=9,height=30).pack(side='right')
        # Menjalankan/menghentikan/mengulang sinkron ada di menu Sinkron (Dashboard).
        label(syn,'Jalankan, hentikan, atau ulangi sinkron dari menu Sinkron di Dashboard.',9,MUTED).pack(anchor='w',pady=(8,0))
        # Data & transfer
        data_sec=page_section(page_body,'Data & Transfer Akun','Cadangkan data atau pindahkan akun ke komputer lain.','database',BLUE)
        for title,desc,fn,icon_name in [('Cadangkan data akun','Simpan akun, kategori, pemilik, dan inventaris ke file JSON.',backup_account_data,'export'),
                                        ('Ekspor paket akun','Buat file .sndpack terenkripsi untuk dipindahkan ke pengguna lain.',export_transfer_package,'export'),
                                        ('Impor paket akun','Tambahkan akun dari file .sndpack.',import_transfer_package,'import')]:
            row_box=UI.RoundedPanel(data_sec,outer=PANEL,color=CARD,radius=10);row_box.pack(fill='x',pady=3)
            row=tk.Frame(row_box,bg=CARD);row.pack(fill='x',padx=14,pady=11)
            icon_badge(row,icon_name,BLUE,CARD,32).pack(side='left',padx=(0,12))
            texts=tk.Frame(row,bg=CARD);texts.pack(side='left',fill='x',expand=True)
            label(texts,title,10,bold=True).pack(anchor='w')
            label(texts,desc,9,DIM).pack(anchor='w')
            button(row,title.split()[0],fn,font_size=9,height=30).pack(side='right')
        # Ruang disk
        disk_sec=page_section(page_body,'Ruang Disk','Hapus cache Chrome dan file sementara di folder SoundOnAccounts. '
                              'Data akun dan login SoundOn tidak dihapus.','database',GREEN)
        drow=tk.Frame(disk_sec,bg=PANEL);drow.pack(fill='x')
        label(drow,'Tutup dulu jendela Chrome akun agar cache-nya ikut dibersihkan.',9,DIM).pack(side='left')
        button(drow,'Periksa & bersihkan',clean_disk_space,True,icon='refresh',font_size=9,height=30).pack(side='right')
        # Kategori
        cat_sec=page_section(page_body,'Kategori Negara','Kategori dipakai untuk mengelompokkan akun dan ringkasan negara.','tag',AMBER)
        chips=tk.Frame(cat_sec,bg=PANEL);chips.pack(fill='x')
        for cat in categories:
            n=sum(1 for a in accounts if account_category(a)==cat)
            pill(chips,f'{cat}  ·  {n}',AMBER if n else MUTED,PANEL,9).pack(side='left',padx=(0,6),pady=2)
        button(chips,'＋  Tambah kategori',add_category,variant='subtle',font_size=9,height=28).pack(side='left',padx=(6,0))
        # Lokasi data
        loc=page_section(page_body,'Lokasi Data','Data akun dan profil Chrome tersimpan terpisah dari folder aplikasi.','folder',GREEN)
        for cap,val in [('Folder data',BASE),('Folder aplikasi',_APP_DIR)]:
            r=tk.Frame(loc,bg=PANEL);r.pack(fill='x',pady=2)
            label(r,cap,9,MUTED,width=16,anchor='w').pack(side='left')
            label(r,val,9,WHITE).pack(side='left')
        label(loc,'Backup JSON tidak mencakup profil Chrome. Pembaruan aplikasi tidak menyentuh folder data.',9,DIM).pack(anchor='w',pady=(8,0))

PER_DISTRIBUTOR_PAGES=('Dashboard','Daftar Akun','Analytics','Penghasilan','Bandingkan','Lagu','Rilisan','Negara','Royalti','Notifikasi')
# Label tampilan menu/judul (kunci internal tetap, agar tak merusak logika halaman).
# Disamakan dengan konsol web: Dashboard->Ringkasan, Daftar Akun->Akun.
PAGE_LABELS={'Dashboard':'Ringkasan','Daftar Akun':'Akun'}
def page_label(name):
    return PAGE_LABELS.get(name,name)
def page_subtitle_text(name):
    d=ACTIVE_DIST[0]
    return {'Semua Distributor':'Ringkasan gabungan semua distributor. Klik kartu distributor untuk membuka halamannya.',
            'Daftar Akun':f'{d}  ·  Kelola pemilik, artis, dan akun {d}.',
            'Analytics':f'{d}  ·  Bandingkan Streams dan Pendengar berdasarkan negara.'+('' if is_soundon() else ' Asal Streams otomatis baru tersedia untuk SoundOn.'),
            'Penghasilan':f'{d}  ·  Pantau saldo tersedia dan pendapatan bulanan seluruh akun.',
            'Bandingkan':f'{d}  ·  Bandingkan tren Streams harian antar akun dalam satu grafik.',
            'Lagu':f'{d}  ·  Katalog lagu semua akun: Streams, TikTok, dan Disimpan per lagu.',
            'Rilisan':f'{d}  ·  Semua album dan lagu dari semua akun.',
            'Negara':f'{d}  ·  Perkiraan Streams per negara & estimasi pendapatan (dari Asal Streams).',
            'Royalti':f'{d}  ·  Rincian royalti per toko, tren bulanan, dan saldo — dari data resmi SoundOn.',
            'Notifikasi':f'{d}  ·  Kotak masuk notifikasi semua akun dari SoundOn.',
            'Inventaris HP':'Pantau HP dipakai akun (semua distributor), tersedia, service, rusak, dan tidak terpakai.',
            'Pengaturan':'Atur distributor, data, transfer akun, dan pembaruan Dashboard Distributor.'}.get(name,'')

def set_distributor(name,page='Dashboard'):
    """Buka halaman distributor `name` (Dashboard, Daftar Akun, Analytics, Penghasilan ikut berganti)."""
    ACTIVE_DIST[0]=name
    try:D.set_active(name)
    except OSError:pass
    _rebuild_views();DATA_VERSION[0]+=1
    try:account_table.clear_selection()
    except NameError:pass
    for k in ('owner',):
        try:get_list_vars()[k].set('')
        except Exception:pass
    update_distributor_chrome();refresh()
    if page==active_page and page!='Dashboard':render_active_page();page_rendered[page]=_page_key()
    switch_page(page)

def add_distributor():
    name=simpledialog.askstring('Tambah distributor','Nama distributor:',parent=root)
    if name is None:return
    try:name=D.add(name)
    except (ValueError,OSError) as ex:
        messagebox.showerror('Tidak dapat menambah',str(ex),parent=root);return
    url=simpledialog.askstring('Alamat '+name,f'Alamat situs {name} untuk login (boleh dikosongkan):',parent=root)
    if url and url.strip():
        url=url.strip()
        if not re.match(r'https?://',url,re.I):url='https://'+url
        D.set_url(name,url)
    set_distributor(name)

def distributor_stats(name,start,end):
    members=[a for a in ALL_ACCOUNTS if D.of(a)==name]
    recs=[latest(a,start,end,'Semua Platform') for a in members]
    month=_last_full_month()
    return {'members':members,'count':len(members),
            'streams':sum(r.get('streams',0) for r in recs if r),'read':sum(1 for r in recs if r),
            'listeners':sum(r.get('listeners',0) for r in recs if r),
            'saldo':{c:sum(float(a.get('balance',0) or 0) for a in members if str(a.get('currency') or 'IDR').upper()==c and a.get('balance_updated'))
                     for c in ('IDR','USD')},
            'income':accounts_month(members,month,'income'),'month':month,
            'phones':sum(int(a.get('phone_count',0) or 0) for a in members)}

def switch_page(name):
    global active_page,page_body,page_window
    previous=active_page
    active_page=name
    for title,widget in nav_controls.items():
        widget.set_active(title==name)
    if name=='Dashboard':
        _render_token[0]+=1
        for other in list(page_bodies):
            try:
                page_canvas.delete(page_windows[other]);page_bodies[other].destroy()
            except tk.TclError:pass
            page_bodies.pop(other,None);page_windows.pop(other,None);page_rendered.pop(other,None)
        if page_overlay is not None:page_overlay.pack_forget()
        if not dash.winfo_manager():dash.pack(fill='both',expand=True)
        refresh()
        return
    page_title.configure(text=page_label(name))
    page_subtitle.configure(text=page_subtitle_text(name))
    # Sembunyikan Dashboard sepenuhnya (bukan ditimpa) agar tidak ada sisa gambar.
    if dash.winfo_manager():dash.pack_forget()
    if not page_overlay.winfo_manager():page_overlay.pack(fill='both',expand=True)
    # Keep each sidebar page alive after its first render. Switching back no longer
    # destroys and rebuilds dozens of widgets, making Analytics/Penghasilan feel instant.
    # Hanya halaman yang sedang dibuka yang hidup. Halaman lain dihapus agar jumlah
    # widget tidak menumpuk (penumpukan ribuan widget membuat aplikasi crash di Windows).
    _render_token[0]+=1
    for other in [n for n in page_bodies if n!=name]:
        try:
            page_canvas.delete(page_windows[other]);page_bodies[other].destroy()
        except tk.TclError:pass
        page_bodies.pop(other,None);page_windows.pop(other,None);page_rendered.pop(other,None)
    if name not in page_bodies:
        body=tk.Frame(page_canvas,bg=PANEL)
        win=page_canvas.create_window((0,0),window=body,anchor='nw',width=max(1,page_canvas.winfo_width()))
        body.bind('<Configure>',lambda e,n=name:_page_region() if n==active_page else None)
        page_bodies[name]=body;page_windows[name]=win
    page_body=page_bodies[name];page_window=page_windows[name]
    page_canvas.itemconfigure(page_window,state='normal')
    scroller.reset(page_canvas)
    _page_region()
    page_canvas.yview_moveto(0)
    if page_rendered.get(name)!=_page_key():
        # Let the header/navigation repaint first, then do the one-time heavy render.
        page_subtitle.configure(text=page_subtitle.cget('text')+'  ·  Memuat…')
        def first_render(target=name):
            if active_page!=target:return
            page_subtitle.configure(text=page_subtitle_text(target))
            render_active_page();page_rendered[target]=_page_key()
        root.after_idle(first_render)

root=tk.Tk();root.title('Dashboard Distributor');root.geometry('1600x910');root.minsize(1280,690);root.configure(bg=BG)
style=UI.setup_styles(root)
root.option_add('*TCombobox.font',(FONT,10))
# Kata sandi aplikasi sebelum data apa pun ditampilkan.
import app_login as AL
root.withdraw()
if not AL.gate(root):
    root.destroy();raise SystemExit(0)
# Sidebar kapsul navy yang mengambang (gaya contoh video, 4.34.0). Warna teks khusus
# sidebar (UI.SIDE_FG/SIDE_DIM/SIDE_MUTED) karena latarnya selalu navy gelap.
_side_wrap=tk.Frame(root,bg=BG);_side_wrap.pack(side='left',fill='y')
sidebar=UI.RoundedPanel(_side_wrap,outer=BG,color=SIDE,radius=22,width=232)
sidebar.pack(side='left',fill='y',padx=(16,0),pady=16);sidebar.pack_propagate(False)
brand=tk.Frame(sidebar,bg=SIDE);brand.pack(fill='x',padx=18,pady=(22,18))
_logo=tk.Canvas(brand,width=40,height=40,bg=SIDE,highlightthickness=0)
UI.rounded_rect(_logo,0,0,40,40,11,PURPLE);UI.draw_icon(_logo,'music',9,9,22,'#ffffff');_logo.pack(side='left')
_brand_text=tk.Frame(brand,bg=SIDE);_brand_text.pack(side='left',padx=(11,0))
label(_brand_text,'Dashboard',15,UI.SIDE_FG,bold=True).pack(anchor='w')
label(_brand_text,'Distributor Musik',9,UI.SIDE_DIM).pack(anchor='w')
nav=tk.Frame(sidebar,bg=SIDE);nav.pack(fill='x',padx=12)
def _nav(parent,title,icon_name):
    control=UI.NavItem(parent,page_label(title),icon_name,lambda title=title:switch_page(title))
    control.pack(fill='x',pady=1)
    control.set_active(title=='Dashboard')
    nav_controls[title]=control
_nav(nav,'Semua Distributor','grid')
# Pemilih distributor: halaman di bawahnya menampilkan distributor ini.
_dist_head=tk.Frame(nav,bg=SIDE);_dist_head.pack(fill='x',pady=(10,3))
label(_dist_head,UI.caps('DISTRIBUTOR'),8,UI.SIDE_MUTED,bold=True).pack(side='left',padx=(12,0))
_dist_holder=tk.Frame(nav,bg=SIDE);_dist_holder.pack(fill='x',pady=(0,4))
def update_distributor_chrome():
    """Sidebar, judul, dan tombol Dashboard mengikuti distributor aktif."""
    d=ACTIVE_DIST[0]
    for w in _dist_holder.winfo_children():w.destroy()
    items=[(('✓  ' if n==d else '     ')+n,lambda n=n:set_distributor(n,active_page if active_page in PER_DISTRIBUTOR_PAGES else 'Dashboard'))
           for n in D.names()]
    menu_button(_dist_holder,short_name(d,18),items+[None,('Tambah distributor…',add_distributor),('Semua distributor',lambda:switch_page('Semua Distributor'))],
                icon='music',height=34,font_size=10,variant='side').pack(fill='x',padx=4)
    root.title('Dashboard Distributor — '+d)
    try:
        _draw_crumb();hero_head.set('Akun '+d)
        for w in hero_actions.winfo_children():w.pack_forget()
        for w in (_hero_soundon if is_soundon() else _hero_manual):w.pack(side='left',padx=(0,8))
    except NameError:pass
# Urutan menu utama disamakan dengan konsol web: Ringkasan, Akun, Lagu, Royalti,
# Notifikasi, Bandingkan. (Rilisan & Log sinkron menyusul di tahap berikutnya.)
for title,icon_name in [('Dashboard','home'),('Daftar Akun','users'),('Lagu','headphones'),('Royalti','coins'),('Rilisan','music'),('Notifikasi','info'),('Bandingkan','pulse')]:
    _nav(nav,title,icon_name)
label(nav,UI.caps('LAINNYA'),8,UI.SIDE_MUTED,bold=True).pack(anchor='w',padx=12,pady=(10,3))
for title,icon_name in [('Analytics','chart'),('Penghasilan','wallet'),('Negara','globe')]:
    _nav(nav,title,icon_name)
label(nav,UI.caps('UMUM'),8,UI.SIDE_MUTED,bold=True).pack(anchor='w',padx=12,pady=(10,3))
for title,icon_name in [('Inventaris HP','phone'),('Pengaturan','gear')]:
    _nav(nav,title,icon_name)
_WEB_PRIMARY=[False]   # True: tampilan baru jadi tampilan utama (Studio klasik disembunyikan)
def _upload_manager_alive():
    um=globals().get('upload_manager_window')
    try:return um if um is not None and hasattr(um,'window') and um.window.winfo_exists() else None
    except Exception:return None

def launch_upload_manager(show=None):
    """show=None: tampilkan jendela klasik kecuali tampilan baru yang jadi tampilan utama."""
    from upload_manager import show_upload_manager
    global upload_manager_window
    if show is None:show=not _WEB_PRIMARY[0]
    um=_upload_manager_alive()
    if um is not None:
        if show:um.show()
        return um
    upload_manager_window=show_upload_manager(root,soundon_list,BASE,open_account,port_for,debugger_ready,hidden=not show)
    if not hasattr(upload_manager_window,'window'):return None      # antrean rusak: pesan sudah ditampilkan
    upload_manager_window.web=_WEB_PRIMARY[0]
    return upload_manager_window

def _web_upload_state():
    """Dibaca dari thread server: hanya membaca salinan yang dibuat Studio di thread Tk."""
    um=_upload_manager_alive()
    snap=getattr(um,'snapshot',None) if um is not None else None
    if snap is None:
        import upload_manager
        snap=upload_manager.file_snapshot(BASE,list(soundon_list))
    return snap
_foot=tk.Frame(sidebar,bg=SIDE);_foot.pack(side='bottom',fill='x',padx=24,pady=(0,16))
label(_foot,'Versi '+APP_VERSION,8,UI.SIDE_MUTED).pack(side='left')
RoundButton(_foot,'Kunci',lambda:AL.lock(root),icon='key',height=26,padx=10,font_size=8,variant='side').pack(side='right')
button(sidebar,'＋  Tambah Akun',add_account,True,height=36).pack(side='bottom',fill='x',padx=16,pady=(8,10))
sidebar_info=UI.RoundedPanel(sidebar,outer=SIDE,color=UI.SIDE_HOVER,radius=14);sidebar_info.pack(side='bottom',fill='x',padx=16,pady=(0,2))
sidebar_total=tk.StringVar(value='0');sidebar_connected=tk.StringVar(value='0')
_si=tk.Frame(sidebar_info,bg=UI.SIDE_HOVER);_si.pack(fill='x',padx=14,pady=9)
for _col_i,(_cap,_var,_col) in enumerate([('Akun',sidebar_total,UI.SIDE_FG),('Chrome aktif',sidebar_connected,'#5ee0a0')]):
    _c=tk.Frame(_si,bg=UI.SIDE_HOVER);_c.grid(row=0,column=_col_i,sticky='w');_si.grid_columnconfigure(_col_i,weight=1)
    tk.Label(_c,textvariable=_var,font=(FONT,13,'bold'),fg=_col,bg=UI.SIDE_HOVER).pack(anchor='w')
    label(_c,_cap,8,UI.SIDE_DIM).pack(anchor='w')
main=tk.Frame(root,bg=BG);main.pack(side='left',fill='both',expand=True,padx=24,pady=20)
# Halaman Dashboard (tata letak seperti 3.12.1). Saat pindah halaman, frame ini
# disembunyikan sepenuhnya, bukan ditimpa, agar tidak ada sisa gambar/bayangan.
dash=tk.Frame(main,bg=BG);dash.pack(fill='both',expand=True)
import dashboard_charts as DC
# ---- Top bar (gaya contoh video): breadcrumb kapsul + titik hijau & tanggal | tombol aksi.
topbar=tk.Frame(dash,bg=BG);topbar.pack(fill='x',pady=(0,6))
crumb=tk.Canvas(topbar,height=38,width=220,bg=BG,highlightthickness=0);crumb.pack(side='left')
def _draw_crumb():
    crumb.delete('all')
    d=ACTIVE_DIST[0];f1=(FONT,10,'bold');f2=(FONT,10,'normal')
    w1=UI.text_width(f1,d);w2=UI.text_width(f2,'Ringkasan')
    W=int(20+w1+28+w2+20)
    crumb.configure(width=W)
    UI.rounded_rect(crumb,0.5,0.5,W-0.5,37.5,19,PANEL if UI.THEME=='light' else UI.CARD_HI)
    crumb.create_text(20,19,text=d,anchor='w',font=f1,fill=WHITE)
    crumb.create_text(20+w1+14,18,text='›',font=(FONT,12),fill=MUTED)
    crumb.create_text(20+w1+28,19,text='Ringkasan',anchor='w',font=f2,fill=DIM)
_draw_crumb()
_live=tk.Canvas(topbar,width=10,height=10,bg=BG,highlightthickness=0);_live.create_oval(1,1,9,9,fill=GREEN,outline='')
_live.pack(side='left',padx=(16,7))
greeting_var=tk.StringVar(value=UI.greeting())
tk.Label(topbar,textvariable=greeting_var,font=(FONT,9),fg=DIM,bg=BG).pack(side='left')
hero_actions=tk.Frame(topbar,bg=BG);hero_actions.pack(side='right')
_hero_soundon=[menu_button(hero_actions,'Sinkron',[('Sinkron semua akun (periode terpilih)',lambda:start_sync()),('Sinkron per bulan…',ask_month_and_sync),
                            ('Ulangi akun yang belum berhasil',retry_failed_sync),('Hentikan sinkron',stop_sync),None,
                            ('Lihat laporan sinkron',open_sync_log),('Pengaturan sinkron…',lambda:switch_page('Pengaturan'))],
            icon='sync',variant='primary'),
               button(hero_actions,'Unggah lagu',lambda:launch_upload_manager(),icon='music'),
               button(hero_actions,'Laporan',open_sync_log,icon='info')]
def _open_dist_site():
    a={'distributor':ACTIVE_DIST[0]}
    url=dist_url(a)
    if url:webbrowser.open(url)
_hero_manual=[button(hero_actions,'＋  Tambah akun',lambda:add_account(),True),
              button(hero_actions,'Buka situs distributor',_open_dist_site,icon='external'),
              button(hero_actions,'Semua distributor',lambda:switch_page('Semua Distributor'),icon='grid')]
for _w in _hero_soundon:_w.pack(side='left',padx=(0,8))
# Tampilan web baru (4.35.0, beta): HTML/CSS di jendela aplikasi Chrome; data tetap dari aplikasi ini.
# ---- Jembatan tampilan baru -> aplikasi ini (4.39.0): tombol Sinkron, Unggah, Tambah/Edit akun.
# Server web berjalan di thread lain; semua perubahan dijalankan di thread Tk lewat ui_call.
def _run_on_tk(fn,timeout=20):
    box={};done=threading.Event()
    def job():
        if box.get('cancelled'):return            # web sudah menyerah menunggu: jangan dijalankan belakangan
        try:box['r']=fn()
        except Exception as exc:box['e']=exc
        finally:done.set()
    ui_call(job)
    if not done.wait(timeout):
        box['cancelled']=True
        raise TimeoutError('Aplikasi utama sedang sibuk (mungkin ada jendela dialog terbuka di sana). Tutup dialognya lalu coba lagi.')
    if 'e' in box:raise box['e']
    return box['r']

_web_retry_cache={}
def _web_retry_count():
    try:st=os.stat(SYNC_LOG);key=(st.st_mtime,st.st_size,len(soundon_list))
    except OSError:key=(None,None,len(soundon_list))
    if _web_retry_cache.get('key')!=key:
        try:pending=_pending_retry()
        except Exception:pending=None
        _web_retry_cache.update(key=key,n=len(pending[0]) if pending else 0)
    return _web_retry_cache['n']

def _web_login_count():
    try:
        saved=LS.summary()
        return sum(1 for a in list(soundon_list) if str(a['id']) in saved)
    except Exception:
        return 0

def _web_status():
    """Dibaca dari thread server (hanya membaca, tidak menyentuh Tk)."""
    cfg=sync_settings();n=len(soundon_list)
    um=globals().get('upload_manager_window')
    per=(35+(25 if cfg['balance'] else 0)+(60 if cfg['regions'] else 0)+(20 if cfg['transactions'] else 0))/60/cfg['workers']
    running=bool(_sync_state['running'])
    return {'connected':True,'running':running,'stopping':running and bool(_sync_state['stop']),
            'text':_sync_state.get('text',''),'i':_sync_state.get('i',0) if running else 0,
            'n':_sync_state.get('n',0) if running else 0,'current':_sync_state.get('cur','') if running else '',
            'started':_sync_state.get('started') if running else None,
            'last_summary':cfg['last_summary'],'last_date':cfg['last_date'],'retry_count':_web_retry_count(),
            'soundon_count':n,'per_account_minutes':round(per,2),'estimate_minutes':max(1,round(n*per)) if n else 0,
            'options':{k:cfg[k] for k in ('balance','regions','transactions','workers','hidden','open_closed','auto_login')},
            'kind':_sync_state.get('kind','sync') if running else None,
            'logins':_web_login_count(),
            'upload_busy':bool(um is not None and getattr(um,'busy',False)),
            'categories':list(categories),'distributors':D.names(),'active_distributor':ACTIVE_DIST[0],
            'chrome':bool(chrome_path())}

_WEB_LABELS={'tersedia':'Tersedia','service':'Service','rusak':'Rusak','tidak_terpakai':'Tidak terpakai','name':'Nama akun','category':'Kategori','phone_count':'Jumlah HP','artist_count':'Jumlah artis','song_count':'Jumlah lagu'}
def _web_int(body,key,lo=0,hi=1_000_000):
    v=body.get(key)
    if isinstance(v,bool) or not isinstance(v,int) or not lo<=v<=hi:raise ValueError(f'{_WEB_LABELS.get(key,key)} harus angka bulat {lo}–{hi}.')
    return v

def _web_text(body,key,limit,label=None):
    v=body.get(key);label=label or _WEB_LABELS.get(key,key)
    if not isinstance(v,str) or not v.strip():raise ValueError(f'{label} wajib diisi.')
    v=' '.join(v.split())
    if len(v)>limit:raise ValueError(f'{label} maksimal {limit} karakter.')
    return v

def _web_account(body):
    aid=str(body.get('id',''))
    a=next((x for x in ALL_ACCOUNTS if str(x['id'])==aid),None)
    if a is None:raise ValueError('Akun tidak ditemukan. Muat ulang halaman.')
    return a

_UPLOAD_CHOICES={'instrumental':('Yes','No'),
    'previously_released':('No, I want to distribute a new release','Yes, I want to move my music from another distributor to SoundOn'),
    'time_mode':('Local release','Global release'),'ownership':('100%','0%','Other'),'publisher':('Yes','No'),'pro':('Yes','No'),
    'cml':('On','Off'),'capcut':('On','Off'),'cover_mode':('Otomatis','File','AI SoundOn (premium)'),
    'cover_style':('3D Animation','Illustration Art','2D Animation','Masterpiece Art','Photographic Style','Cinematic Style','Silhouette Art','Pixel Art'),
    'explicit':('Explicit','Non-Explicit','Clean'),'clip_mode':('SoundOn selected segment','Manual')}

def _web_upload_job_id(body):
    jid=body.get('id')
    if not isinstance(jid,str) or not re.fullmatch(r'[0-9a-zA-Z_-]{1,64}',jid):raise ValueError('Lagu tidak valid.')
    return jid

def _web_upload_action(act,body):
    def manager():
        um=launch_upload_manager(show=False)
        if um is None:raise ValueError('Antrean unggah (upload_queue.json) tidak terbaca. Pulihkan cadangannya lebih dulu.')
        return um
    def done(um,message,**extra):
        um.update_snapshot();return dict(message=message,state=um.snapshot,**extra)
    if act=='upload_save':
        fields=body.get('fields')
        if not isinstance(fields,dict):raise ValueError('Data lagu tidak valid.')
        import upload_manager as U
        clean={}
        for key in U.WEB_FIELDS:
            v=fields.get(key,'')
            if v is None:v=''
            if not isinstance(v,str):raise ValueError('Isian '+key+' tidak valid.')
            limit=5000 if key=='lyrics' else 1000 if key in ('audio','cover') else 200
            if len(v)>limit:raise ValueError('Isian '+key+' terlalu panjang.')
            if key in _UPLOAD_CHOICES and v and v not in _UPLOAD_CHOICES[key]:raise ValueError('Pilihan '+key+' tidak dikenal.')
            clean[key]=v
        if clean['release_date'] and not re.fullmatch(r'\d{4}-\d{2}-\d{2}',clean['release_date']):raise ValueError('Tanggal rilis harus YYYY-MM-DD.')
        clean['account_id']=str(fields.get('account_id',''))
        jid=_web_upload_job_id(body) if body.get('id') else None
        def go():
            um=manager();new_id=um.web_save(clean,jid)
            return done(um,'Lagu disimpan.' if jid else 'Lagu ditambahkan ke antrean.',id=new_id)
        return _run_on_tk(go)
    if act=='upload_template':
        jid=_web_upload_job_id(body) if body.get('id') else None
        def go():
            um=manager();return {'fields':um.web_template(jid)}
        return _run_on_tk(go)
    if act=='upload_pick':
        kind=body.get('kind')
        if kind not in ('audio','cover'):raise ValueError('Jenis file tidak valid.')
        def go():
            types=[('Audio','*.wav *.flac *.mp3 *.aiff *.aif'),('Semua file','*.*')] if kind=='audio' else [('Gambar','*.jpg *.jpeg *.png'),('Semua file','*.*')]
            # Jendela bantu kecil di atas jendela lain agar dialog Windows muncul di depan tampilan baru.
            helper=tk.Toplevel(root);helper.overrideredirect(True);helper.geometry('1x1+200+200')
            helper.attributes('-topmost',True);helper.update_idletasks();helper.lift();helper.focus_force()
            try:path=filedialog.askopenfilename(parent=helper,title='Pilih file lagu' if kind=='audio' else 'Pilih cover',filetypes=types)
            finally:helper.destroy()
            return {'path':path or ''}
        return _run_on_tk(go,timeout=900)
    if act=='upload_cover_preview':
        title=_web_text(body,'title',200,'Judul');artist=str(body.get('artist') or '')[:200]
        def go():
            import cover_art
            path=cover_art.ensure({'title':title,'artist':artist})
            if os.name=='nt':os.startfile(path)
            else:subprocess.Popen(['xdg-open',path])
            return {'message':'Pratinjau cover dibuka.'}
        return _run_on_tk(go,timeout=60)
    if act in ('upload_start','upload_continue','upload_delete','upload_reviewed'):
        jid=_web_upload_job_id(body) if (body.get('id') or act!='upload_start') else None
        def go():
            um=manager()
            if act=='upload_start':
                job=um.web_start(jid);return done(um,'Mengunggah "'+job['title']+'" · Chrome akun dibuka.')
            if act=='upload_continue':
                job=um.web_continue(jid);return done(um,'Melanjutkan "'+job['title']+'" di halaman yang terbuka.')
            if act=='upload_delete':
                job=um.web_delete(jid);return done(um,'"'+job['title']+'" dihapus dari antrean. File dan draf SoundOn tetap ada.')
            job=um.web_reviewed(jid);return done(um,'"'+job['title']+'" ditandai selesai diperiksa.')
        return _run_on_tk(go)
    if act=='upload_stop':
        def go():
            um=manager();busy=um.busy;um.stop()
            return done(um,'Menghentikan unggahan…' if busy else 'Antrean otomatis dijeda. Tekan Mulai unggah untuk melanjutkan.')
        return _run_on_tk(go)
    if act=='upload_settings':
        opts={}
        for key in ('watch','autosubmit','monetize','auto_next'):
            if key in body:
                if not isinstance(body[key],bool):raise ValueError('Pilihan '+key+' tidak valid.')
                opts[key]=body[key]
        if 'date_offset' in body:opts['date_offset']=_web_int(body,'date_offset',1,365)
        if not opts:raise ValueError('Tidak ada yang diubah.')
        def go():
            um=manager();um.web_settings(**opts);return done(um,'Pengaturan unggah disimpan.')
        return _run_on_tk(go)
    if act=='upload_folder':
        def go():
            um=manager();um.open_watch_folder();return {'message':'Folder pantau dibuka.'}
        return _run_on_tk(go)
    if act=='upload_clear_log':
        def go():
            um=manager();um.clear_log();return done(um,'Aktivitas dibersihkan.')
        return _run_on_tk(go)
    raise ValueError('Aksi tidak dikenal.')

def _web_login_action(act,body):
    """Data login SoundOn: impor daftar, ubah per akun, hapus, dan jalankan login otomatis.
    Kata sandi hanya masuk ke sini (dari jendela tampilan baru di PC ini) dan tidak pernah dikirim balik."""
    def accounts():
        return [{'id':str(a['id']),'name':a.get('name','')} for a in soundon_list]
    if act in ('login_preview','login_import'):
        text=body.get('text')
        if not isinstance(text,str) or not text.strip():raise ValueError('Tempel daftar nama akun, email, dan kata sandi lebih dulu.')
        if len(text)>300_000:raise ValueError('Daftar terlalu besar (maksimal 300 KB).')
        def go():
            rows=LS.plan_import(text,accounts())
            if act=='login_preview':
                return {'rows':[{k:r[k] for k in ('line','name','email','account_id','problem')} for r in rows]}
            good=[r for r in rows if not r['problem']]
            if not good:raise ValueError('Belum ada baris yang lengkap (nama akun, email, kata sandi).')
            for r in good:LS.check_fields(r['email'],r['password'])
            new=[r for r in good if not r['account_id']]
            if new:
                cat='Belum dikategorikan'
                if cat not in categories:categories.append(cat);save_categories()
                nid=_next_account_id()-1
                added=[]
                for r in new:
                    nid+=1;r['account_id']=str(nid)
                    added.append({'id':nid,'name':r['name'],'category':cat,'phone_count':0,'artist_count':0,'song_count':0,
                                  'records':[],'balance':0,'balance_updated':'','currency':'IDR','distributor':D.DEFAULT})
                ALL_ACCOUNTS.extend(added)
                try:persist()
                except OSError:
                    for a in added:ALL_ACCOUNTS.remove(a)
                    _rebuild_views();raise
                refresh()
            try:LS.set_many([(r['account_id'],r['email'],r['password']) for r in good])
            except OSError as exc:raise ValueError('Akun ditambahkan, tetapi data login tidak bisa disimpan: '+str(exc))
            parts=[f'{len(new)} akun baru' if new else '',f'{len(good)-len(new)} akun diperbarui' if len(good)>len(new) else '']
            note=queue_login([r['account_id'] for r in good])
            skipped=len(rows)-len(good)
            return {'message':' · '.join(p for p in parts if p)+(f' · {skipped} baris dilewati' if skipped else '')+(' · '+note if note else ''),
                    'saved':len(good),'added':len(new)}
        return _run_on_tk(go)
    if act=='login_set':
        email=body.get('email');pw=body.get('password')
        if not isinstance(email,str) or not isinstance(pw,str):raise ValueError('Isi email dan kata sandi.')
        def go():
            a=_web_account(body)
            if not is_soundon(a):raise ValueError('Login otomatis hanya untuk akun SoundOn.')
            try:LS.set_login(a['id'],email,pw)
            except OSError as exc:raise ValueError('Data login tidak bisa disimpan: '+str(exc))
            note=queue_login([a['id']]) if body.get('login') else ''
            return {'message':f'Data login "{a["name"]}" disimpan'+(' · '+note if note else '.')}
        return _run_on_tk(go)
    if act=='login_get_email':
        def go():
            a=_web_account(body)
            return {'email':LS.email_of(a['id'])}
        return _run_on_tk(go)
    if act=='login_remove':
        def go():
            a=_web_account(body)
            try:gone=LS.remove(a['id'])
            except OSError as exc:raise ValueError('Data login tidak bisa diubah: '+str(exc))
            if not gone:raise ValueError('Akun ini belum punya data login.')
            return {'message':f'Data login "{a["name"]}" dihapus.'}
        return _run_on_tk(go)
    if act=='login_run':
        ids=body.get('ids')
        if ids is not None and (not isinstance(ids,list) or not ids or len(ids)>500):raise ValueError('Daftar akun tidak valid.')
        def go():
            n=start_login([str(x) for x in ids] if ids else None)
            return {'message':f'Login otomatis dimulai · {n} akun'}
        return _run_on_tk(go)
    raise ValueError('Aksi tidak dikenal.')

def _web_data_reset(act,body):
    """Hapus data dashboard. Bagian data (akun, pemilik, inventaris, antrean) diubah di thread Tk;
    penghapusan file besar (profil Chrome, diagnostik, cadangan) di thread server."""
    if act=='data_reset_info':
        if body.get('sizes'):return DR.sizes(BASE)
        info=DR.preview(BASE,list(ALL_ACCOUNTS))
        try:info['logins']=_web_login_count()
        except Exception:info['logins']=0
        info['busy']=bool(_sync_state['running'])
        return info
    mode=body.get('mode')
    if mode not in ('angka','semua'):raise ValueError('Pilihan hapus tidak valid.')
    if str(body.get('confirm','')).strip().upper()!='HAPUS':raise ValueError('Ketik HAPUS untuk mengonfirmasi.')
    def prepare():
        if LOAD_ERROR[0]:raise ValueError('Data akun sedang tidak terbaca; tutup lalu buka lagi aplikasi sebelum menghapus.')
        if _sync_state['running']:raise ValueError('Sinkron/login sedang berjalan. Hentikan atau tunggu sampai selesai.')
        um=_upload_manager_alive()
        if um is not None and getattr(um,'busy',False):raise ValueError('Studio unggah sedang mengunggah. Hentikan dulu.')
        arch=DR.archive(BASE)
        n=len(ALL_ACCOUNTS);_login_queue.clear()
        if mode=='semua':
            ALL_ACCOUNTS[:]=[]
            owners[:]=[];save_owners()
            phone_inventory.clear();phone_inventory.update({'tersedia':0,'rusak':0,'service':0,'tidak_terpakai':0,'catatan':''});save_phone_inventory()
            categories[:]=list(DEFAULT_CATEGORIES);save_categories()
            if um is not None:
                um.jobs=[]
                try:um.persist()
                except Exception:pass
            else:
                try:
                    with open(os.path.join(BASE,'upload_queue.json'),'w',encoding='utf-8') as f:f.write('[]')
                except OSError:pass
            AS.write(FILE,[],BASE);DR.set_marker(BASE)
            DATA_VERSION[0]+=1;_rebuild_views()
        else:
            ALL_ACCOUNTS[:]=[DR.zero_account(a) for a in ALL_ACCOUNTS]
            persist()
        try:UI.save_settings(sync_retry=None,sync_last_date='',sync_last_summary='')
        except OSError:pass
        try:refresh()
        except Exception:pass
        return n,arch
    n,arch=_run_on_tk(prepare)
    freed,skipped=DR.remove_files(BASE,mode)
    msg=(str(n)+' akun dihapus' if mode=='semua' else 'Angka '+str(n)+' akun dikosongkan')+' · '+DR.DC.human(freed)+' dibebaskan'
    if skipped:msg+=' · '+str(skipped)+' profil Chrome dilewati karena masih terbuka'
    return {'message':msg,'archive':os.path.basename(arch),'skipped':skipped}

def _web_action(body):
    """Dipanggil dari thread server; validasi di sini, perubahan dijalankan di thread Tk."""
    act=body.get('action')
    if act=='sync':
        month=body.get('month')
        if month is None:periods=None
        elif isinstance(month,str) and re.fullmatch(r'\d{4}-\d{2}',month):
            y,m=int(month[:4]),int(month[5:])
            if not 1<=m<=12:raise ValueError('Bulan tidak valid.')
            periods=[month_period(y,m)]
            if periods[0][0]>date.today():raise ValueError('Bulan itu belum dimulai.')
        else:raise ValueError('Bulan tidak valid.')
        ids=body.get('ids')
        if ids is not None:
            if not isinstance(ids,list) or not ids or len(ids)>500:raise ValueError('Daftar akun tidak valid.')
            ids=[str(x) for x in ids]
        def go():
            if _sync_state['running']:raise ValueError('Sinkron sedang berjalan: '+_sync_state.get('text',''))
            if not soundon_list:raise ValueError('Belum ada akun SoundOn untuk disinkron.')
            if ids is not None:
                known={str(a['id']) for a in soundon_list}
                if not set(ids)&known:raise ValueError('Sinkron otomatis hanya untuk akun SoundOn.')
            start_sync(periods=periods or daily_periods(),only_ids=[i for i in ids if i in {str(a['id']) for a in soundon_list}] if ids else None,
                       plat='Semua Platform',web=True)
            if not _sync_state['running']:raise ValueError('Sinkron tidak dimulai.')
            return {'message':'Sinkron dimulai · '+str(_sync_state.get('n',0))+' akun'}
        return _run_on_tk(go)
    if act=='sync_retry':
        def go():
            if _sync_state['running']:raise ValueError('Sinkron sedang berjalan.')
            pending=_pending_retry()
            if not pending or not pending[0]:raise ValueError('Tidak ada akun yang perlu diulang.')
            targets,periods,plat=pending
            start_sync(periods=periods or daily_periods(),only_ids=[a['id'] for a in targets],plat=plat,web=True)
            return {'message':f'Mengulang {len(targets)} akun yang belum berhasil'}
        return _run_on_tk(go)
    if act=='sync_stop':
        def go():
            if not _sync_state['running']:raise ValueError('Tidak ada sinkron yang berjalan.')
            stop_sync();return {'message':'Sinkron berhenti setelah akun yang sedang dibaca selesai.'}
        return _run_on_tk(go)
    if act=='upload':
        def go():
            um=launch_upload_manager(show=True)
            if um is None:raise ValueError('Antrean unggah tidak terbaca. Pulihkan upload_queue.json lebih dulu.')
            w=um.window
            w.deiconify();w.lift();w.attributes('-topmost',True);w.after(800,lambda:w.attributes('-topmost',False));w.focus_force()
            return {'message':'Studio klasik dibuka di aplikasi desktop.'}
        return _run_on_tk(go)
    if act.startswith('upload_'):
        return _web_upload_action(act,body)
    if act in ('data_reset_info','data_reset'):return _web_data_reset(act,body)
    if act.startswith('login_'):
        return _web_login_action(act,body)
    if act=='account_add':
        name=_web_text(body,'name',80);cat=_web_text(body,'category',40)
        dist=body.get('distributor') or ACTIVE_DIST[0]
        if dist not in D.names():raise ValueError('Distributor tidak dikenal.')
        email=body.get('email') or '';pw=body.get('password') or ''
        if not isinstance(email,str) or not isinstance(pw,str):raise ValueError('Email/kata sandi tidak valid.')
        email=email.strip()
        with_login=bool(email or pw)
        if with_login:
            if not D.is_auto(dist):raise ValueError('Login otomatis hanya untuk akun SoundOn.')
            email=LS.check_fields(email,pw)
        def go():
            if cat not in categories:categories.append(cat);save_categories()
            nid=_next_account_id()
            ALL_ACCOUNTS.append({'id':nid,'name':name,'category':cat,'phone_count':0,'artist_count':0,'song_count':0,'records':[],
                                 'balance':0,'balance_updated':'','currency':'IDR','distributor':dist})
            try:persist()
            except OSError:
                ALL_ACCOUNTS.pop();_rebuild_views();raise
            ui_call(refresh)      # tabel Tk diperbarui sesudahnya: jawaban ke tampilan baru tidak menunggu
            if with_login:
                try:LS.set_login(nid,email,pw)
                except OSError as exc:return {'message':f'Akun "{name}" ditambahkan (#{nid}), tetapi data login tidak tersimpan: {exc}','id':nid}
                return {'message':f'Akun "{name}" ditambahkan (#{nid}) · '+queue_login([nid]),'id':nid,'login':True}
            return {'message':f'Akun "{name}" ditambahkan (#{nid}).','id':nid}
        return _run_on_tk(go)
    if act=='account_edit':
        changes={}
        if 'name' in body:changes['name']=_web_text(body,'name',80)
        if 'category' in body:changes['category']=_web_text(body,'category',40)
        for k in ('phone_count','artist_count','song_count'):
            if k in body:changes[k]=_web_int(body,k,0,100000)
        if 'balance' in body:
            v=body['balance']
            if isinstance(v,bool) or not isinstance(v,(int,float)) or not 0<=v<=1e12:raise ValueError('Saldo harus angka positif.')
            cur=body.get('currency','IDR')
            if cur not in ('IDR','USD'):raise ValueError('Mata uang harus IDR atau USD.')
            changes['balance']=round(float(v),2);changes['currency']=cur
        unknown=set(body)-{'action','id','name','category','phone_count','artist_count','song_count','balance','currency'}
        if unknown:raise ValueError('Kolom tidak dikenal: '+', '.join(sorted(unknown)))
        if not changes:raise ValueError('Tidak ada perubahan.')
        def go():
            a=_web_account(body)
            old={k:a.get(k) for k in list(changes)+['balance_updated']}
            if changes.get('category') and changes['category'] not in categories:categories.append(changes['category']);save_categories()
            manual_cat='category' in changes and changes['category']!=account_category(a)
            a.update(changes)
            if manual_cat:old['category_auto']=a.pop('category_auto',None)
            if 'balance' in changes:a['balance_updated']=datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            try:persist()
            except OSError:
                a.update(old);_rebuild_views();raise
            refresh()
            return {'message':f'Akun "{a["name"]}" disimpan.'}
        return _run_on_tk(go)
    if act=='account_delete':
        ids=body.get('ids')
        if not isinstance(ids,list) or not ids or len(ids)>1000:raise ValueError('Pilih akun yang akan dihapus.')
        ids=list(dict.fromkeys(str(i) for i in ids))
        if set(body)-{'action','ids'}:raise ValueError('Kolom tidak dikenal.')
        def check():
            if _sync_state['running']:raise ValueError('Sinkron/login sedang berjalan. Tunggu selesai atau Hentikan dulu, lalu hapus akun.')
            busy=_upload_busy_accounts()&set(ids)
            if busy:raise ValueError('Akun sedang dipakai Unggah lagu. Tunggu unggahan selesai.')
            found=[a for a in ALL_ACCOUNTS if str(a['id']) in ids]
            if len(found)!=len(ids):raise ValueError('Sebagian akun tidak ditemukan. Muat ulang halaman.')
            return [(str(a['id']),a.get('name',''),profile(a),json.loads(json.dumps(a,default=str))) for a in found]
        targets=_run_on_tk(check)
        # Arsip kecil data akun (tanpa kata sandi) sebelum dihapus, untuk berjaga-jaga.
        try:
            arch=os.path.join(BASE,'arsip_hapus_akun');os.makedirs(arch,exist_ok=True)
            with open(os.path.join(arch,datetime.now().strftime('akun_%Y%m%d-%H%M%S.json')),'w',encoding='utf-8') as f:
                json.dump([t[3] for t in targets],f,ensure_ascii=False)
        except OSError:pass
        import disk_cleanup as DCU
        gone,skipped,skipped_ids=[],[],[]
        for aid,name,prof,_ in targets:      # di luar thread Tk: menghapus profil bisa lama
            if os.path.isdir(prof):
                if not DCU._chrome_running(prof):DR._rm(prof)
                if os.path.isdir(prof):
                    skipped.append(name);skipped_ids.append(aid);continue
            gone.append(aid)
        def apply():
            keep=set(gone)
            removed=[a for a in ALL_ACCOUNTS if str(a['id']) in keep]
            for a in removed:
                ALL_ACCOUNTS.remove(a);_chrome_status.pop(str(a['id']),None)
                if str(a['id']) in _login_queue:_login_queue.remove(str(a['id']))
            try:persist()
            except OSError:
                ALL_ACCOUNTS.extend(removed);_rebuild_views();raise
            for aid in keep:
                try:LS.remove(aid)
                except Exception:pass
            try:account_table.clear_selection()
            except Exception:pass
            refresh()
            return len(removed)
        n=_run_on_tk(apply) if gone else 0
        msg=(f'{n} akun dihapus.' if n else 'Tidak ada akun yang dihapus.')
        if skipped:msg+=f' {len(skipped)} akun dilewati karena Chrome-nya masih terbuka: '+', '.join(skipped[:5])+('…' if len(skipped)>5 else '')+'. Tutup Chrome-nya lalu hapus lagi.'
        return {'message':msg,'deleted':n,'skipped':skipped,'skipped_ids':skipped_ids}
    if act=='show_classic':
        def go():
            root.deiconify();root.lift();root.attributes('-topmost',True);root.after(800,lambda:root.attributes('-topmost',False))
            root.focus_force()
            return {'message':'Tampilan klasik dibuka di jendela terpisah.'}
        return _run_on_tk(go)
    if act=='account_open':
        def check():
            a=_web_account(body)
            if not chrome_path():raise ValueError('Google Chrome tidak ditemukan.')
            if str(a['id']) in _upload_busy_accounts():raise ValueError('Chrome akun ini sedang dipakai Studio unggah. Tunggu unggahan selesai.')
            return a
        a=_run_on_tk(check)
        info=chrome_info(a)                     # di luar thread Tk: bisa menunggu sampai 1 detik
        if info and chrome_headless(a):
            # Chrome tanpa jendela milik sinkron/login: tidak terlihat sama sekali oleh pengguna.
            if _sync_state['running']:
                raise ValueError(f'Chrome akun "{a["name"]}" sedang dipakai Sinkron/login di latar belakang (tanpa jendela). '
                                 'Tunggu sampai selesai atau klik Hentikan, lalu coba lagi.')
            if not close_account_chrome(a):
                raise ValueError('Chrome akun ini masih berjalan di latar belakang dan tidak bisa ditutup. Coba lagi sebentar.')
            info=None
        def go():
            # Bila Chrome akun sudah berjalan (mis. diperkecil oleh login otomatis), perintah yang sama membuka
            # jendela baru di Chrome itu dan menampilkannya di depan.
            if not open_account(a):raise ValueError('Chrome akun tidak bisa dibuka.')
            if info:return {'message':f'Chrome akun "{a["name"]}" sudah berjalan di latar belakang; jendelanya sekarang ditampilkan.'}
            return {'message':f'Chrome akun "{a["name"]}" dibuka. Login bila diminta, lalu Sinkron akun ini.'}
        return _run_on_tk(go)
    if act=='inventory_save':
        vals={k:_web_int(body,k,0,1000000) for k in ('tersedia','service','rusak','tidak_terpakai')}
        note=str(body.get('catatan','') or '')[:1000]
        def go():
            prev=phone_inventory.copy();phone_inventory.update(vals);phone_inventory['catatan']=note.strip()
            try:save_phone_inventory()
            except OSError:
                phone_inventory.clear();phone_inventory.update(prev);raise
            if active_page=='Inventaris HP':render_active_page()
            return {'message':'Inventaris HP disimpan.'}
        return _run_on_tk(go)
    if act=='category_add':
        name=_web_text(body,'name',40,'Nama kategori')
        def go():
            if name.casefold() in {c.casefold() for c in categories}:raise ValueError('Kategori itu sudah ada.')
            categories.append(name)
            try:save_categories()
            except OSError:
                categories.remove(name);raise
            refresh()
            return {'message':f'Kategori "{name}" ditambahkan.'}
        return _run_on_tk(go)
    if act=='category_rename':
        old=_web_text(body,'old',40,'Kategori');new=_web_text(body,'name',40,'Nama kategori')
        def go():
            if old=='Belum dikategorikan':raise ValueError('Kategori bawaan ini tidak bisa diganti namanya.')
            if new.casefold()!=old.casefold() and new.casefold() in {c.casefold() for c in categories}:raise ValueError('Nama kategori itu sudah dipakai.')
            prev_cats=list(categories);changed=[a for a in ALL_ACCOUNTS if account_category(a)==old]
            categories[:]=[new if c==old else c for c in categories]
            if new not in categories:categories.append(new)
            for a in changed:a['category']=new;a.pop('category_auto',None)
            try:save_categories();persist()
            except OSError:
                categories[:]=prev_cats
                for a in changed:a['category']=old
                _rebuild_views();raise
            refresh()
            return {'message':f'Kategori "{old}" diganti menjadi "{new}" ({len(changed)} akun).'}
        return _run_on_tk(go)
    if act=='category_delete':
        name=_web_text(body,'name',40,'Nama kategori')
        def go():
            if name in DEFAULT_CATEGORIES:raise ValueError('Kategori bawaan tidak bisa dihapus.')
            used=sum(1 for a in ALL_ACCOUNTS if account_category(a)==name)
            if used:raise ValueError(f'Kategori masih dipakai {used} akun. Pindahkan akunnya dulu.')
            if name not in categories:raise ValueError('Kategori tidak ditemukan.')
            categories.remove(name)
            try:save_categories()
            except OSError:
                categories.append(name);raise
            refresh()
            return {'message':f'Kategori "{name}" dihapus.'}
        return _run_on_tk(go)
    if act=='distributor_add':
        name=_web_text(body,'name',60,'Nama distributor');url=str(body.get('url','') or '').strip()[:300]
        if url and not re.match(r'https?://',url,re.I):url='https://'+url
        if url and not re.fullmatch(r'https?://[^\s<>"]+',url):raise ValueError('Alamat situs tidak valid.')
        def go():
            n=D.add(name,url)
            return {'message':f'Distributor "{n}" ditambahkan.'}
        return _run_on_tk(go)
    if act=='distributor_url':
        name=_web_text(body,'name',60,'Nama distributor');url=str(body.get('url','') or '').strip()[:300]
        if url and not re.match(r'https?://',url,re.I):url='https://'+url
        if url and not re.fullmatch(r'https?://[^\s<>"]+',url):raise ValueError('Alamat situs tidak valid.')
        def go():
            if name not in D.names():raise ValueError('Distributor tidak dikenal.')
            D.set_url(name,url)
            return {'message':f'Alamat {name} disimpan.'}
        return _run_on_tk(go)
    if act=='distributor_switch':
        name=_web_text(body,'name',60,'Distributor')
        def go():
            if name not in D.names():raise ValueError('Distributor tidak dikenal.')
            if _sync_state['running']:raise ValueError('Tunggu sinkron selesai sebelum berganti distributor.')
            set_distributor(name,active_page)
            return {'message':f'Distributor aktif: {name}.'}
        return _run_on_tk(go)
    if act=='owner_add':
        name=_web_text(body,'name',60,'Nama pemilik')
        if name.casefold()=='belum ditentukan':raise ValueError('Isi nama pemilik yang valid.')
        def go():
            if name.casefold() in {n.casefold() for n in owner_names()}:raise ValueError('Pemilik itu sudah ada.')
            owners.append(name)
            try:save_owners()
            except OSError:
                owners.remove(name);raise
            return {'message':f'Pemilik "{name}" ditambahkan.'}
        return _run_on_tk(go)
    if act=='owner_assign':
        owner=_web_text(body,'owner',60,'Nama pemilik');picks=body.get('artists')
        if not isinstance(picks,list) or not picks or len(picks)>500:raise ValueError('Pilih minimal satu artis.')
        choices=[]
        for x in picks:
            if not isinstance(x,dict):raise ValueError('Pilihan artis tidak valid.')
            try:aid=int(x.get('account_id'));art=x.get('artist_id');art=None if art is None else int(art)
            except (TypeError,ValueError):raise ValueError('Pilihan artis tidak valid.')
            choices.append({'account_id':aid,'artist_id':art})
        def go():
            pool=[a for a in ALL_ACCOUNTS if D.of(a)==ACTIVE_DIST[0]]
            snap=json.dumps([a.get('artists') for a in pool])
            assign_artists(pool,choices,owner)
            if owner.casefold() not in {n.casefold() for n in owners}:owners.append(owner)
            try:persist();save_owners()
            except OSError:
                for a,arts in zip(pool,json.loads(snap)):
                    if arts is None:a.pop('artists',None)
                    else:a['artists']=arts
                _rebuild_views();raise
            refresh()
            return {'message':f'{len(choices)} artis diberikan ke "{owner}".'}
        return _run_on_tk(go)
    if act=='owner_rename':
        old=_web_text(body,'old',60,'Pemilik');new=_web_text(body,'name',60,'Nama pemilik')
        def go():
            snap=json.dumps([a.get('artists') for a in ALL_ACCOUNTS]);prev=list(owners)
            rename_owner(ALL_ACCOUNTS,owners,old,new)
            try:persist();save_owners()
            except OSError:
                owners[:]=prev
                for a,arts in zip(ALL_ACCOUNTS,json.loads(snap)):
                    if arts is None:a.pop('artists',None)
                    else:a['artists']=arts
                _rebuild_views();raise
            refresh()
            return {'message':f'Pemilik "{old}" diganti menjadi "{new}".'}
        return _run_on_tk(go)
    if act=='owner_remove':
        name=_web_text(body,'name',60,'Pemilik')
        def go():
            snap=json.dumps([a.get('artists') for a in ALL_ACCOUNTS]);prev=list(owners)
            remove_owner(ALL_ACCOUNTS,owners,name)
            try:persist();save_owners()
            except OSError:
                owners[:]=prev
                for a,arts in zip(ALL_ACCOUNTS,json.loads(snap)):
                    if arts is None:a.pop('artists',None)
                    else:a['artists']=arts
                _rebuild_views();raise
            refresh()
            return {'message':f'Pemilik "{name}" dihapus. Artisnya kini "Belum ditentukan".'}
        return _run_on_tk(go)
    if act=='artist_unassign':
        def go():
            a=_web_account({'id':body.get('account_id')})
            try:art=int(body.get('artist_id'))
            except (TypeError,ValueError):raise ValueError('Artis tidak valid.')
            x=next((x for x in a.get('artists',[]) if x.get('id')==art),None)
            if x is None:raise ValueError('Artis tidak ditemukan.')
            old=x.get('owner','');x['owner']=''
            try:persist()
            except OSError:
                x['owner']=old;raise
            refresh()
            return {'message':f'"{x.get("name","")}" dilepas dari pemilik.'}
        return _run_on_tk(go)
    raise ValueError('Aksi tidak dikenal.')

# ---- Tampilan baru sebagai tampilan utama (4.40.0). Jendela Tk (klasik) disembunyikan; aplikasi tetap
# berjalan di belakang untuk sinkron, unggah, dan penyimpanan. Aplikasi keluar bila tidak ada jendela yang
# terbuka lagi: jendela web ditutup (kabar 'bye' atau tidak ada kabar 90 detik) dan jendela klasik tersembunyi.
_web_watch_state={'on':False,'opened':None,'tick':None,'note':False}
def _web_alive(grace=60):
    import webui
    seen,bye=webui.activity()
    now=time.time()
    if seen is None:return False
    if bye and bye>=seen and now-bye>5:return False            # jendela ditutup (bukan dimuat ulang)
    return now-seen<grace

def _upload_window_open():
    um=globals().get('upload_manager_window')
    try:return um is not None and bool(um.window.winfo_exists())
    except Exception:return False

def _web_watch():
    import webui
    now=time.time();st=_web_watch_state
    if st['tick'] and now-st['tick']>30:st['opened']=now          # komputer baru bangun dari tidur: beri waktu lagi
    st['tick']=now
    seen,bye=webui.activity()
    visible=bool(root.winfo_viewable())
    if not visible:
        if seen is None and now-(st['opened'] or now)>150:
            # Jendela web tidak pernah tersambung (Chrome gagal dibuka?): tampilkan jendela klasik.
            root.deiconify();_set_sync_status('Tampilan baru tidak tersambung; tampilan klasik dibuka.')
        elif seen is not None and not _web_alive(90 if not (bye and bye>=seen) else 5) and now-(st['opened'] or 0)>20:
            if _app_busy() or _upload_window_open():
                if not st['note']:
                    _sync_log('Jendela tampilan baru ditutup; aplikasi menunggu sinkron/unggah selesai lalu keluar.');st['note']=True
            else:
                root.destroy();return
    root.after(3000,_web_watch)

def _start_web_watch():
    _web_watch_state['opened']=time.time()
    if not _web_watch_state['on']:
        _web_watch_state['on']=True;root.after(3000,_web_watch)

def _on_root_close():
    # Jendela klasik ditutup: bila tampilan baru masih terbuka, cukup sembunyikan.
    try:
        if _web_watch_state['on'] and _web_alive(60):
            root.withdraw();return
    except Exception:pass
    root.destroy()

def open_new_ui():
    try:
        import webui
        webui.connect_app(_web_status,_web_action,_web_upload_state)
        webui.open_window(APP_VERSION)
        _start_web_watch()
        _set_sync_status('Tampilan baru dibuka di jendela Chrome terpisah.')
    except Exception as exc:
        messagebox.showerror('Tampilan baru','Tampilan baru tidak bisa dibuka:\n'+str(exc)[:300],parent=root)
button(topbar,'Tampilan baru',open_new_ui,icon='external').pack(side='right',padx=(0,8))
# ---- Judul besar gaya "Departments at a glance": kata terakhir miring serif berwarna aksen.
hero=tk.Frame(dash,bg=BG);hero.pack(fill='x',pady=(4,14))
left_head=tk.Frame(hero,bg=BG);left_head.pack(side='left',anchor='sw')
hero_head=tk.StringVar(value='Akun SoundOn')
_title_cv=tk.Canvas(left_head,height=50,width=500,bg=BG,highlightthickness=0);_title_cv.pack(anchor='w')
def _draw_title(*_):
    _title_cv.delete('all')
    t1=hero_head.get();f1=(FONT,30,'bold')
    w1=UI.text_width(f1,t1)
    _title_cv.create_text(0,42,text=t1,anchor='sw',font=f1,fill=WHITE)
    _title_cv.create_text(w1+12,43,text='sekilas',anchor='sw',font=(UI.SERIF_FONT,31,'italic'),fill=UI.SERIF)
    _title_cv.configure(width=int(w1+12+UI.text_width((UI.SERIF_FONT,31,'normal'),'sekilas')+16))
hero_head.trace_add('write',_draw_title);_draw_title()
_sub_row=tk.Frame(left_head,bg=BG);_sub_row.pack(anchor='w',pady=(2,0))
hero_sub=tk.StringVar(value='')
tk.Label(_sub_row,textvariable=hero_sub,font=(FONT,9),fg=MUTED,bg=BG).pack(side='left')
hero_chip=tk.Frame(_sub_row,bg=BG);hero_chip.pack(side='left',padx=(10,0))
hero_title=tk.StringVar(value='Total Streams');hero_value=tk.StringVar(value='—')   # dipakai kode lama (tidak ditampilkan)
right_head=tk.Frame(hero,bg=BG);right_head.pack(side='right',anchor='s',pady=(0,4))
# Satu periode untuk Dashboard dan Analytics.
today=date.today();first=today.replace(day=1)
start_var=tk.StringVar(value=str(first));end_var=tk.StringVar(value=str(today));platform_var=tk.StringVar(value='Semua Platform')
button(right_head,'⟳  Refresh',lambda:(poll_chrome_status(),refresh())).pack(side='right',padx=(8,0))
# Hanya platform yang bisa dibaca sinkron (auto_sync.SUPPORTED_PLATFORMS).
ttk.Combobox(right_head,textvariable=platform_var,values=list(auto_sync.SUPPORTED_PLATFORMS),state='readonly',style='Dark.TCombobox',width=16).pack(side='right',padx=(8,0))
platform_var.trace_add('write',lambda *_:refresh())
period_button=PeriodButton(right_head,start_var,end_var,refresh);period_button.pack(side='right')
US_NAMES=('amerika serikat','united states','usa','us')
def in_country(a,country):
    cat=account_category(a).casefold()
    return cat in US_NAMES if country=='Amerika Serikat' else cat==country.casefold()
# ---- Tab: Ringkasan (grafik) | Daftar Akun (tabel).
tabs_row=tk.Frame(dash,bg=BG);tabs_row.pack(fill='x',pady=(0,12))
last_update=tk.StringVar(value='')
sync_status=tk.StringVar(value=sync_settings()['last_summary'])
tk.Label(tabs_row,textvariable=sync_status,font=(FONT,9),fg=DIM,bg=BG).pack(side='right')
tk.Label(tabs_row,textvariable=last_update,font=(FONT,9),fg=MUTED,bg=BG).pack(side='right',padx=(0,14))
views=tk.Frame(dash,bg=BG);views.pack(fill='both',expand=True)
overview_view=tk.Frame(views,bg=BG)
table_view=tk.Frame(views,bg=BG)
daily_view=tk.Frame(views,bg=BG)
def show_dashboard_tab(name):
    for v in (overview_view,table_view,daily_view):v.pack_forget()
    {'Ringkasan':overview_view,'Stream Harian':daily_view}.get(name,table_view).pack(fill='both',expand=True)
    try:UI.save_settings(dashboard_tab=name)
    except OSError:pass
_tab=UI.load_settings().get('dashboard_tab','Ringkasan')
_tab=_tab if _tab in ('Ringkasan','Stream Harian','Daftar Akun') else 'Ringkasan'
dashboard_tabs=DC.Segmented(tabs_row,['Ringkasan','Stream Harian','Daftar Akun'],_tab,show_dashboard_tab);dashboard_tabs.pack(side='left')
def _daily_range(n):
    try:UI.save_settings(daily_days=n)
    except OSError:pass
    update_daily_chart()
_daily_days=UI.load_settings().get('daily_days',7)
# Tab Stream Harian bisa digulir: header + kartu per akun + grafik harian.
_daily_canvas=tk.Canvas(daily_view,bg=BG,highlightthickness=0,bd=0)
_daily_vsb=ttk.Scrollbar(daily_view,orient='vertical',command=_daily_canvas.yview,style='Dark.Vertical.TScrollbar')
_daily_canvas.configure(yscrollcommand=_daily_vsb.set)
_daily_vsb.pack(side='right',fill='y');_daily_canvas.pack(side='left',fill='both',expand=True)
daily_inner=tk.Frame(_daily_canvas,bg=BG)
_daily_win=_daily_canvas.create_window((0,0),window=daily_inner,anchor='nw')
def _daily_scrollcfg(_=None):
    _daily_canvas.configure(scrollregion=_daily_canvas.bbox('all'))
daily_inner.bind('<Configure>',_daily_scrollcfg)
_daily_reflow_job=[None]
def _daily_set_width(e):
    _daily_canvas.itemconfigure(_daily_win,width=e.width)
    if _daily_reflow_job[0]:root.after_cancel(_daily_reflow_job[0])
    _daily_reflow_job[0]=root.after(120,lambda:_reflow_channel_cards(e.width))
_daily_canvas.bind('<Configure>',_daily_set_width)
daily_head=tk.Frame(daily_inner,bg=BG);daily_head.pack(fill='x',padx=2,pady=(0,10))
daily_head_var=tk.StringVar(value='Stream harian per akun')
label(daily_head,'',14,bold=True).pack_forget()
tk.Label(daily_head,textvariable=daily_head_var,font=(FONT,14,'bold'),fg=WHITE,bg=BG).pack(side='left')
cards_wrap=tk.Frame(daily_inner,bg=BG);cards_wrap.pack(fill='x',pady=(0,12))
_channel_cards=[]            # kumpulan ChannelCard yang sedang dipakai
_channel_cols=[4]
daily_chart=DC.DailyChart(daily_inner,'Stream harian per akun',height=430,days=_daily_days if _daily_days in DC.DailyChart.RANGES else 7,on_range=_daily_range)
daily_chart.pack(fill='x',pady=(2,8))
def _reflow_channel_cards(width=None):
    if not _channel_cards:return
    width=width or _daily_canvas.winfo_width() or 1200
    cols=max(2,min(8,int((width-8)//182)))
    if cols==_channel_cols[0] and all(c.winfo_manager() for c in _channel_cards):
        return
    _channel_cols[0]=cols
    for i in range(cols):cards_wrap.grid_columnconfigure(i,weight=1,uniform='chcard')
    for i in range(cols,8):cards_wrap.grid_columnconfigure(i,weight=0,uniform='')
    for idx,card in enumerate(_channel_cards):
        card.grid(row=idx//cols,column=idx%cols,sticky='nsew',padx=3,pady=3)
# ---- Ringkasan: bergulir, dikelompokkan per bagian (Streaming, TikTok, Penghasilan, Per toko, Sinkron).
_ov_canvas=tk.Canvas(overview_view,bg=BG,highlightthickness=0,bd=0)
_ov_vsb=ttk.Scrollbar(overview_view,orient='vertical',command=_ov_canvas.yview,style='Dark.Vertical.TScrollbar')
_ov_canvas.configure(yscrollcommand=_ov_vsb.set)
_ov_vsb.pack(side='right',fill='y');_ov_canvas.pack(side='left',fill='both',expand=True)
ov_inner=tk.Frame(_ov_canvas,bg=BG)
_ov_win=_ov_canvas.create_window((0,0),window=ov_inner,anchor='nw')
ov_inner.bind('<Configure>',lambda e:_ov_canvas.configure(scrollregion=_ov_canvas.bbox('all')))
_ov_reflow=[None]
def _ov_set_width(e):
    _ov_canvas.itemconfigure(_ov_win,width=e.width)
    if _ov_reflow[0]:root.after_cancel(_ov_reflow[0])
    _ov_reflow[0]=root.after(120,_reflow_overview)
_ov_canvas.bind('<Configure>',_ov_set_width)

def _ov_section(title,icon,sub=''):
    """Judul bagian (ikon + nama) + bingkai isi. Isi tiap bagian sendiri sudah berupa
    kartu, jadi bagian cukup diberi judul ringkas di atasnya."""
    head=tk.Frame(ov_inner,bg=BG);head.pack(fill='x',pady=(6,6))
    badge=tk.Canvas(head,width=24,height=24,bg=BG,highlightthickness=0);badge.pack(side='left')
    UI.draw_icon(badge,icon,4,4,16,PURPLE)
    tk.Label(head,text='  '+title,font=(FONT,15,'bold'),fg=WHITE,bg=BG).pack(side='left')
    if sub:tk.Label(head,text=sub,font=(FONT,9),fg=MUTED,bg=BG).pack(side='left',padx=(10,0),pady=(5,0))
    body=tk.Frame(ov_inner,bg=BG);body.pack(fill='x',pady=(0,10))
    return body

# ---- Strip KPI (gaya contoh: 4 kartu putih) — sekarang di dalam area gulir Ringkasan.
cards=tk.Frame(ov_inner,bg=BG);cards.pack(fill='x',pady=(2,16))
stat_cards={
    'Streams':DC.MetricTile(cards,'Streams','music',height=134),
    'Pendengar':DC.MetricTile(cards,'Pendengar','headphones',height=134,accent=UI.BLUE),
    'Disimpan':DC.MetricTile(cards,'Disimpan','heart',height=134,accent=GREEN),
    'Saldo':DC.MetricTile(cards,'Saldo tersedia','wallet',height=134,accent=AMBER),
}
for i,card in enumerate(stat_cards.values()):
    card.grid(row=0,column=i,sticky='nsew',padx=(0 if i==0 else 14,0))
    cards.grid_columnconfigure(i,weight=1,uniform='cards')
# ---- Grid kartu akun (seperti kartu "Cardiology / Neurology" pada contoh)
acc_grid=tk.Frame(ov_inner,bg=BG);acc_grid.pack(fill='x')
_acc_cards=[]
_acc_more=tk.Frame(ov_inner,bg=BG);_acc_more.pack(fill='x',pady=(2,18))
_acc_show_all=[False]
_acc_more_var=tk.StringVar(value='')
def _toggle_acc_all():
    _acc_show_all[0]=not _acc_show_all[0];refresh()
# Bagian: Streaming (grafik bulanan)
_sec_stream=_ov_section('Streaming','music','Streams per bulan')
line_chart=DC.LineChart(_sec_stream,'Streams per bulan',height=200)
_hidden_secs=tk.Frame(ov_inner,bg=BG)          # tidak ditampilkan (sudah tergantikan kartu akun)
bar_chart=DC.BarChart(_hidden_secs,'Akun teratas · periode ini',height=182)
# Bagian: Per toko (Spotify, Apple Music, dll. — dari data sinkron)
_sec_store=_ov_section('Per toko','store','Porsi streams per toko (Spotify, Apple Music, dll.)')
store_bars=DC.DonutRow(_sec_store,'Streams per toko',height=240)
# Bagian: TikTok
_sec_tt=_ov_section('TikTok','video','Video, tampilan & suka')
tile_tt_video=DC.MetricTile(_sec_tt,'Video','video',height=118)
tile_tt_views=DC.MetricTile(_sec_tt,'Tampilan','eye',height=118,accent=UI.BLUE)
tile_tt_likes=DC.MetricTile(_sec_tt,'Suka','heart',height=118,accent=RED)
for t in (tile_tt_video,tile_tt_views,tile_tt_likes):t.set_unavailable('menunggu sinkron')
# Bagian: Penghasilan (pendapatan + penarikan + saldo per akun)
_sec_pay=_ov_section('Penghasilan','coins','Pendapatan, penarikan & saldo')
tile_income=DC.MetricTile(_sec_pay,'Pendapatan','coins',height=118,accent=GREEN)
tile_royalti=DC.MetricTile(_sec_pay,'Penarikan','export',height=118,accent=AMBER)
balance_list=DC.BarList(_sec_pay,'Saldo tersedia',height=250)
# Bagian: Lagu teratas & Negara teratas (berdampingan)
_sec_songs=_ov_section('Lagu & negara teratas','headphones','Lagu dengan Streams terbanyak · perkiraan Streams per negara')
songs_bars=DC.BarList(_sec_songs,'Lagu teratas',height=270)
_sec_country=_sec_songs
country_bars=DC.BarList(_sec_songs,'Negara teratas',height=270)
# Bagian Sinkron (aktivitas + status) tidak ditampilkan: status kini ada di tiap kartu akun,
# riwayat lengkap tetap di tombol "Laporan".
_sec_sync=_hidden_secs
activity=DC.Activity(_hidden_secs,'Aktivitas sinkron terakhir',on_link=open_sync_log,height=158)
status_grid=DC.StatusGrid(_hidden_secs,'Status sinkron akun',height=158)

def _acc_cols():
    width=_ov_canvas.winfo_width() or 1100
    return 1 if width<700 else (2 if width<1080 else 3)
def _layout_acc_cards():
    cols=_acc_cols()
    for cc in range(3):acc_grid.grid_columnconfigure(cc,weight=1 if cc<cols else 0,uniform='acc' if cc<cols else '')
    shown=[c for c in _acc_cards if c._visible]
    for c in _acc_cards:c.grid_forget()
    for i,c in enumerate(shown):
        c.grid(row=i//cols,column=i%cols,sticky='nsew',padx=(0 if i%cols==0 else 14,0),pady=(0,14))
def _reflow_overview():
    """Tata ulang isi tiap bagian menyesuaikan lebar (responsif)."""
    width=_ov_canvas.winfo_width() or 1100
    narrow=width<880
    for fr in (_sec_stream,_sec_tt,_sec_pay,_sec_store,_sec_songs):
        for ch in fr.winfo_children():ch.grid_forget()
        for cc in range(3):fr.grid_columnconfigure(cc,weight=0,uniform='')
    _layout_acc_cards()
    # Streaming: satu grafik lebar
    line_chart.grid(row=0,column=0,sticky='nsew');_sec_stream.grid_columnconfigure(0,weight=1)
    # TikTok: 3 kartu
    tt=[tile_tt_video,tile_tt_views,tile_tt_likes]
    cols=1 if narrow else 3
    for i,t in enumerate(tt):t.grid(row=i//cols,column=i%cols,sticky='nsew',padx=(0 if i%cols==0 else 14,0),pady=(0,8))
    for cc in range(cols):_sec_tt.grid_columnconfigure(cc,weight=1,uniform='tt')
    # Penghasilan: dua kartu + daftar saldo
    if narrow:
        tile_income.grid(row=0,column=0,sticky='nsew',pady=(0,8));tile_royalti.grid(row=1,column=0,sticky='nsew',pady=(0,8))
        balance_list.grid(row=2,column=0,sticky='nsew')
        _sec_pay.grid_columnconfigure(0,weight=1,uniform='pay')
    else:
        tile_income.grid(row=0,column=0,sticky='nsew',padx=(0,14),pady=(0,8))
        tile_royalti.grid(row=1,column=0,sticky='nsew',padx=(0,14))
        balance_list.grid(row=0,column=1,rowspan=2,sticky='nsew')
        _sec_pay.grid_columnconfigure(0,weight=1,uniform='pay');_sec_pay.grid_columnconfigure(1,weight=2,uniform='pay')
    # Per toko
    store_bars.grid(row=0,column=0,sticky='nsew');_sec_store.grid_columnconfigure(0,weight=1)
    # Lagu teratas + Negara teratas
    if narrow:
        songs_bars.grid(row=0,column=0,sticky='nsew',pady=(0,8));country_bars.grid(row=1,column=0,sticky='nsew')
        _sec_songs.grid_columnconfigure(0,weight=1,uniform='sc')
    else:
        songs_bars.grid(row=0,column=0,sticky='nsew',padx=(0,14));country_bars.grid(row=0,column=1,sticky='nsew')
        for cc in range(2):_sec_songs.grid_columnconfigure(cc,weight=1,uniform='sc')
_reflow_overview()
show_dashboard_tab(_tab)

def monthly_series(members,key,platform,months=6):
    """Total per bulan (6 bulan terakhir, terlama dulu) dari catatan bulanan sinkron; None bila kosong."""
    y,m=date.today().year,date.today().month;seq=[]
    for _ in range(months):
        seq.append('%04d-%02d'%(y,m));m-=1
        if m==0:y,m=y-1,12
    out=[]
    for month in reversed(seq):
        total=None
        for a in members:
            best=None
            for r in a.get('records',[]):
                if (r.get('start')==month+'-01' and str(r.get('end',''))[:7]==month
                        and r.get('platform','Semua Platform')==platform and (best is None or r['end']>best['end'])):best=r
            if best:total=(total or 0)+best.get(key,0)
        out.append(total)
    return out

def region_readings(a,start,end,platform):
    """Pembacaan Asal Streams akun untuk periode & platform (satu per artis, terbaru):
    [{'artist','id_pct','us_pct','updated'}]."""
    unique={}
    for rec in sorted(a.get('region_records',[]),key=lambda x:x.get('updated','')):
        if rec.get('platform')!=platform or rec.get('start')!=str(start) or rec.get('end')!=str(end):continue
        unique[(rec.get('artist_id') or rec.get('artist_name'))]=rec
    out=[]
    for rec in unique.values():
        regions={str(v.get('code','')).upper():v.get('percent') for v in rec.get('regions',[])}
        pick=lambda codes:next((float(regions[c]) for c in codes if regions.get(c) is not None),None)
        out.append({'artist':rec.get('artist_name') or 'Artis','id_pct':pick(('ID','IDN')),'us_pct':pick(('US','USA')),
                    'updated':short_time(rec.get('updated'))})
    return out

_COUNTRY_NAMES={'ID':'Indonesia','IDN':'Indonesia','US':'Amerika Serikat','USA':'Amerika Serikat','GB':'Inggris','UK':'Inggris',
    'MY':'Malaysia','SG':'Singapura','PH':'Filipina','TH':'Thailand','VN':'Vietnam','IN':'India','BR':'Brasil','MX':'Meksiko',
    'JP':'Jepang','KR':'Korea Selatan','DE':'Jerman','FR':'Prancis','NL':'Belanda','AU':'Australia','CA':'Kanada','SA':'Arab Saudi',
    'AE':'Uni Emirat Arab','TR':'Turki','RU':'Rusia','IT':'Italia','ES':'Spanyol','TW':'Taiwan','HK':'Hong Kong','PT':'Portugal',
    'PL':'Polandia','SE':'Swedia','NO':'Norwegia','EG':'Mesir','NG':'Nigeria','ZA':'Afrika Selatan','CL':'Cile','CO':'Kolombia','AR':'Argentina'}
def country_name(code):
    c=str(code or '').upper()
    return _COUNTRY_NAMES.get(c, c or 'Lainnya')

def country_breakdown(accounts,start,end,platform):
    """Perkiraan Streams per negara (Asal Streams per artis × Streams akun) + estimasi
    pendapatan (rata-rata pendapatan IDR/stream akun bulan lalu). Mengembalikan
    (rows terurut [{code,name,streams,revenue}], total_streams, total_revenue_IDR, akun_terbaca)."""
    cstreams={};crev={};accts=set();month=_last_full_month()
    for a in accounts:
        rec=latest(a,start,end,platform)
        a_streams=(rec or {}).get('streams',0) or 0
        regs=[r for r in a.get('region_records',[])
              if r.get('platform')==platform and r.get('start')==str(start) and r.get('end')==str(end)]
        uniq={}
        for r in sorted(regs,key=lambda x:x.get('updated','')):
            uniq[r.get('artist_id') or r.get('artist_name')]=r
        if not uniq or not a_streams:continue
        accts.add(a['id'])
        per_artist=a_streams/len(uniq)
        inc=sum(v.get('income',0) for c,v in TX.month_summary(a.get('transactions'),month).items() if c=='IDR')
        rate=(inc/a_streams) if a_streams else 0
        for r in uniq.values():
            for v in r.get('regions',[]):
                code=str(v.get('code','')).upper()
                try:pct=float(v.get('percent'))
                except (TypeError,ValueError):continue
                st=per_artist*pct/100.0
                cstreams[code]=cstreams.get(code,0)+st
                crev[code]=crev.get(code,0)+st*rate
    rows=[{'code':c,'name':country_name(c),'streams':int(cstreams[c]),'revenue':crev.get(c,0)} for c in cstreams]
    rows.sort(key=lambda x:x['streams'],reverse=True)
    return rows,int(sum(cstreams.values())),sum(crev.values()),len(accts)

_country_vars={}
def get_country_vars():
    """Pilihan halaman Negara (tetap selama aplikasi terbuka)."""
    if not _country_vars:
        _country_vars.update(sort=tk.StringVar(value='Streams terbanyak'),q=tk.StringVar())
    return _country_vars

def royalty_summary(accounts):
    """Gabungkan Rincian Royalti (a['royalty']) semua akun: per toko, tren bulanan,
    tren per toko & per akun, saldo per akun, breakdown per dimensi. Untuk halaman Royalti."""
    stores={};trend={};total=0.0;balance=0.0;cur=None;curs=set();n=0
    tstores={};taccts={};per_account=[];bd={};withdraw_ok=0
    for a in accounts:
        r=a.get('royalty')
        if not isinstance(r,dict):continue
        n+=1
        c=r.get('currency') or 'USD';curs.add(c);cur=cur or c
        total+=r.get('total',0) or 0
        balance+=r.get('balance',0) or 0
        if r.get('withdrawable'):withdraw_ok+=1
        for s in r.get('stores') or []:
            sid=str(s.get('id'))
            g=stores.setdefault(sid,{'id':sid,'name':s.get('name') or auto_sync.store_name(sid),'royalty':0,'streams':0,'downloads':0})
            g['royalty']+=s.get('royalty',0) or 0;g['streams']+=s.get('streams',0) or 0;g['downloads']+=s.get('downloads',0) or 0
        acct_year=0.0
        for m,amt in (r.get('trend') or []):
            trend[m]=trend.get(m,0)+(amt or 0)
            taccts.setdefault(m,{});taccts[m][a['name']]=taccts[m].get(a['name'],0)+(amt or 0)
            acct_year+=amt or 0
        for m,sm in (r.get('trend_stores') or {}).items():
            d=tstores.setdefault(m,{})
            for sn,amt in (sm or {}).items():d[sn]=d.get(sn,0)+(amt or 0)
        for label,rows in (r.get('breakdowns') or {}).items():
            agg=bd.setdefault(label,{})
            for row in rows or []:
                key=str(row.get('value'))
                gg=agg.setdefault(key,{'value':row.get('value'),'royalty':0,'streams':0,'downloads':0})
                gg['royalty']+=row.get('royalty',0) or 0;gg['streams']+=row.get('streams',0) or 0;gg['downloads']+=row.get('downloads',0) or 0
        per_account.append({'name':a['name'],'balance':r.get('balance',0) or 0,'withdrawable':bool(r.get('withdrawable')),
                            'year':acct_year or (r.get('total',0) or 0),'currency':c})
    trend_sorted=sorted(trend.items())
    year=(trend_sorted[-1][0][:4] if trend_sorted else str(datetime.now().year))
    year_total=sum(amt for m,amt in trend_sorted if m[:4]==year) or total
    last_month=trend_sorted[-1] if trend_sorted else None
    breakdowns={lbl:sorted(d.values(),key=lambda x:x['royalty'],reverse=True) for lbl,d in bd.items()}
    return {'stores':sorted(stores.values(),key=lambda x:x['royalty'],reverse=True),
            'trend':trend_sorted,'trend_stores':tstores,'trend_accounts':taccts,
            'per_account':sorted(per_account,key=lambda x:x['balance'],reverse=True),
            'breakdowns':breakdowns,'total':total,'balance':balance,'year':year,
            'year_total':year_total,'last_month':last_month,'withdraw_ok':withdraw_ok,
            'currency':cur or 'USD','accounts':n,'mixed':len(curs)>1}

_royalty_vars={}
def get_royalty_vars():
    """Pilihan halaman Royalti (tetap selama aplikasi terbuka)."""
    if not _royalty_vars:
        _royalty_vars.update(sort=tk.StringVar(value='Royalti terbesar'),q=tk.StringVar(),
                             mode=tk.StringVar(value='Per akun'),bd=tk.StringVar(value='Toko'))
    return _royalty_vars

_notif_vars={}
def get_notif_vars():
    """Pilihan halaman Notifikasi (tetap selama aplikasi terbuka)."""
    if not _notif_vars:
        _notif_vars.update(show=tk.StringVar(value='Semua'),q=tk.StringVar())
    return _notif_vars

_analytics_vars={}
def get_analytics_vars():
    """Filter halaman Analytics (tetap selama aplikasi terbuka)."""
    if not _analytics_vars:
        _analytics_vars.update(show=tk.StringVar(value='Sudah dibaca'),cat=tk.StringVar(value='Semua Kategori'),
                               sort=tk.StringVar(value='Indonesia % tertinggi'),q=tk.StringVar())
    return _analytics_vars

def _last_full_month():
    """Bulan lalu (YYYY-MM): pendapatan SoundOn masuk sekitar tanggal 24-25 untuk bulan sebelumnya."""
    t=date.today().replace(day=1)-timedelta(days=1)
    return t.strftime('%Y-%m')

def export_recap_csv(month):
    """Simpan rekap pendapatan satu bulan ke CSV (bisa dibuka di Excel)."""
    import csv
    path=filedialog.asksaveasfilename(title='Ekspor rekap pendapatan',defaultextension='.csv',
                                      initialfile=f'Rekap_Pendapatan_{ACTIVE_DIST[0].replace(" ","_")}_{month}.csv',filetypes=[('CSV','*.csv')],parent=root)
    if not path:return
    try:
        with open(path,'w',newline='',encoding='utf-8-sig') as f:
            w=csv.writer(f,delimiter=';')
            w.writerow(['Bulan','ID akun','Akun','Kategori','Mata uang','Pendapatan','Ditarik','Jumlah transaksi'])
            for a in sorted(accounts,key=lambda a:a['name'].casefold()):
                for c,v in TX.month_summary(a.get('transactions'),month).items():
                    w.writerow([month,a['id'],a['name'],account_category(a),c,f'{v["income"]:.2f}'.replace('.',','),
                                f'{v["out"]:.2f}'.replace('.',','),v['count']])
    except OSError as ex:
        messagebox.showerror('Gagal menyimpan',str(ex),parent=root);return
    messagebox.showinfo('Rekap tersimpan','Rekap '+month+' disimpan ke:\n'+path,parent=root)

def money_by_currency(totals):
    """{'IDR': x, 'USD': y} -> 'Rp x · $y' (mata uang tidak dijumlahkan)."""
    parts=[money(v,c) for c,v in sorted(totals.items()) if v]
    return '  ·  '.join(parts) if parts else '—'

def accounts_month(members,month,key):
    """Total pendapatan ('income') atau penarikan ('out') beberapa akun pada satu bulan, per mata uang."""
    out={}
    for a in members:
        for c,v in TX.month_summary(a.get('transactions'),month).items():
            out[c]=out.get(c,0)+v[key]
    return out

_list_vars={}
_list_focus=[False]
def get_list_vars():
    """Pilihan halaman Daftar Akun (tetap selama aplikasi terbuka)."""
    if not _list_vars:
        _list_vars.update(view=tk.StringVar(value='Per Pemilik'),q=tk.StringVar(),owner=tk.StringVar(),
                          month=tk.StringVar(value=_last_full_month()))
    return _list_vars

_earnings_vars={}
def get_earnings_vars():
    """Filter halaman Penghasilan (tetap selama aplikasi terbuka)."""
    if not _earnings_vars:
        _earnings_vars.update(country=tk.StringVar(value='Semua negara'),show=tk.StringVar(value='Semua akun'),
                              sort=tk.StringVar(value='Saldo terbesar'),q=tk.StringVar(),
                              month=tk.StringVar(value=_last_full_month()))
    return _earnings_vars

_songs_vars={}
def get_songs_vars():
    """Pilihan halaman Lagu (tetap selama aplikasi terbuka)."""
    if not _songs_vars:
        _songs_vars.update(sort=tk.StringVar(value='Streams terbanyak'),q=tk.StringVar(),acct=tk.StringVar(value='Semua akun'))
    return _songs_vars

_rilisan_vars={}
def get_rilisan_vars():
    """Pilihan halaman Rilisan (tetap selama aplikasi terbuka)."""
    if not _rilisan_vars:
        _rilisan_vars.update(tab=tk.StringVar(value='Album'),q=tk.StringVar(),acct=tk.StringVar(value='Semua akun'))
    return _rilisan_vars

_compare_vars={}
def get_compare_vars():
    """Pilihan halaman Bandingkan (tetap selama aplikasi terbuka)."""
    if not _compare_vars:
        _compare_vars.update(period=tk.StringVar(value='28 hari'),sort=tk.StringVar(value='Streams terbanyak'),
                             q=tk.StringVar())
    return _compare_vars

def open_region_warnings():
    """Buka Analytics dengan filter "Ada peringatan"."""
    v=get_analytics_vars();v['q'].set('');v['show'].set('Ada peringatan')
    switch_page('Analytics')

BULAN_PENDEK=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
def _last_months(n=6):
    y,m=date.today().year,date.today().month;out=[]
    for _ in range(n):
        out.append(BULAN_PENDEK[m-1]);m-=1
        if m==0:y,m=y-1,12
    return out[::-1]

def _change(series):
    """(teks chip, warna) bulan lalu dibanding bulan sebelumnya, atau ('', None)."""
    if len(series)>=3 and series[-2] and series[-3]:
        pct=(series[-2]-series[-3])/series[-3]*100
        return ('%+.0f%%'%pct,GREEN if pct>=0 else RED)
    return ('',None)

_MONTHS_ID=['Jan','Feb','Mar','Apr','Mei','Jun','Jul','Agu','Sep','Okt','Nov','Des']
_account_daily_color={}       # id akun -> warna kartu (agar jendela rincian serasi)
def _hide_channel_cards(from_i=0):
    for card in _channel_cards[from_i:]:
        if card.winfo_manager():card.grid_remove()

def open_artist_detail(a):
    """Jendela rincian: streams per hari per artis untuk satu akun (klik kartu akun)."""
    days=daily_chart.days;today=date.today()
    dates=[today-timedelta(days=i) for i in range(days)]          # terbaru di atas
    store=a.get('daily_streams') or {}
    artists=a.get('daily_artists') or {}
    # susun artis menurut total (terbesar dulu); kolom Total selalu di kanan
    art_total={k:sum((artists[k].get(d.isoformat()) or 0) for d in dates) for k in artists}
    arts=sorted(art_total, key=lambda k:art_total[k], reverse=True)
    has_art=bool(arts)
    cols=(['Tanggal']+arts+['Total']) if has_art else ['Tanggal','Streams']
    def day_total(d):                                            # total hari dari daily_streams (lebih tepat), fallback jumlah artis
        iso=d.isoformat()
        if iso in store:return store[iso]
        return sum((artists[k].get(iso) or 0) for k in arts) if has_art else None
    day_tot={d:day_total(d) for d in dates}
    grand=sum(v or 0 for v in day_tot.values())
    active=[v for v in day_tot.values() if v]
    avg=round(grand/len(active)) if active else 0
    best=max(dates,key=lambda d:day_tot[d] or 0) if active else None

    w=tk.Toplevel(root);w.title('Data per hari — '+a['name'])
    w.configure(bg=BG);w.transient(root)
    ncol=len(cols)
    ww=min(1120,max(460,150+150*(ncol-1)));wh=min(680,210+28*min(len(dates)+1,20))
    w.geometry(f'{ww}x{wh}');w.minsize(440,340)
    try:
        w.update_idletasks()
        x=root.winfo_rootx()+(root.winfo_width()-ww)//2;y=root.winfo_rooty()+(root.winfo_height()-wh)//2
        w.geometry(f'{ww}x{wh}+{max(0,x)}+{max(0,y)}')
    except Exception:pass
    acc=_account_daily_color.get(a.get('id')) or PURPLE

    # ---- header: titik warna akun + nama + kartu ringkasan
    head=tk.Frame(w,bg=BG);head.pack(fill='x',padx=22,pady=(18,4))
    title=tk.Frame(head,bg=BG);title.pack(fill='x')
    dot=tk.Canvas(title,width=14,height=16,bg=BG,highlightthickness=0);dot.pack(side='left',pady=(4,0))
    dot.create_oval(2,4,13,15,fill=acc,outline='')
    label(title,'  '+a['name'],16,bold=True).pack(side='left')
    sub=(f'{days} hari terakhir · Semua Platform' if has_art
         else f'{days} hari terakhir · rincian per-artis belum terbaca — Sinkron ulang untuk mengisinya')
    label(head,sub,10,MUTED,wraplength=max(300,ww-50),justify='left').pack(anchor='w',pady=(2,0))

    stats=tk.Frame(w,bg=BG);stats.pack(fill='x',padx=22,pady=(10,2))
    def stat(parent,val,cap,color=WHITE):
        c=RoundedPanel(parent,radius=14,color=CARD,height=66)
        c.grid_propagate(False)
        tk.Label(c,text=val,font=(FONT,15,'bold'),fg=color,bg=CARD).place(x=16,y=13)
        tk.Label(c,text=cap,font=(FONT,9),fg=MUTED,bg=CARD).place(x=16,y=41)
        return c
    cards=[(number(grand),'Total streams',GREEN),
           (number(avg),f'Rata-rata / hari',WHITE)]
    if has_art:cards.insert(1,(str(len(arts)),'Artis',WHITE))
    if best:cards.append((f'{best.day} {_MONTHS_ID[best.month-1]}','Hari tertinggi',acc))
    for i,(v,cap,cl) in enumerate(cards):
        stats.grid_columnconfigure(i,weight=1,uniform='s')
        stat(stats,v,cap,cl).grid(row=0,column=i,sticky='ew',padx=(0 if i==0 else 8,0))

    # ---- tabel (dalam kanvas yang bisa digulir; WheelScroller global menangani roda)
    area=tk.Frame(w,bg=BG);area.pack(fill='both',expand=True,padx=22,pady=(12,6))
    vsb=ttk.Scrollbar(area,orient='vertical',style='Dark.Vertical.TScrollbar');vsb.pack(side='right',fill='y')
    canvas=tk.Canvas(area,bg=BG,highlightthickness=0,yscrollcommand=vsb.set)
    canvas.pack(side='left',fill='both',expand=True)
    vsb.config(command=canvas.yview)
    grid=tk.Frame(canvas,bg=BG);gwin=canvas.create_window((0,0),window=grid,anchor='nw')
    grid.bind('<Configure>',lambda e:canvas.configure(scrollregion=canvas.bbox('all')))
    canvas.bind('<Configure>',lambda e:canvas.itemconfigure(gwin,width=e.width))  # isi tabel selebar kanvas
    def cell(r,cc,text,color=WHITE,bold=False,anchor='e',head=False,total=False):
        if head:bgc=mix_card(acc,0.14)
        elif total:bgc=mix_card(WHITE,0.08)
        else:bgc=mix_card(WHITE,0.035) if r%2 else BG
        f=tk.Frame(grid,bg=bgc);f.grid(row=r,column=cc,sticky='nsew')
        tk.Label(f,text=text,font=(FONT,10,'bold' if bold else 'normal'),fg=color,bg=bgc,
                 anchor=anchor,padx=12,pady=7).pack(fill='both',expand=True)
    for cc,name in enumerate(cols):                              # baris judul
        col_color=(DC.daily_color(cc-1) if has_art and 0<cc<ncol-1 else WHITE)
        cell(0,cc,name,col_color,True,'w' if cc==0 else 'e',head=True)
    grid.grid_columnconfigure(0,weight=1,minsize=150)
    for cc in range(1,ncol):grid.grid_columnconfigure(cc,weight=0,minsize=110)
    for ri,d in enumerate(dates,start=1):                        # satu baris per tanggal
        iso=d.isoformat();wd=['Sen','Sel','Rab','Kam','Jum','Sab','Min'][d.weekday()]
        cell(ri,0,f'{wd}, {d.day} {_MONTHS_ID[d.month-1]} {d.year}',WHITE,False,'w')
        if has_art:
            for cc,k in enumerate(arts,start=1):
                v=artists[k].get(iso)
                cell(ri,cc,number(v) if v else '·',WHITE if v else DIM)
            t=day_tot[d]
            cell(ri,ncol-1,number(t) if t else '·',WHITE if t else DIM,True)
        else:
            v=store.get(iso)
            cell(ri,1,number(v) if v else '·',WHITE if v else DIM)
    rt=len(dates)+1                                             # baris total
    cell(rt,0,'Total',WHITE,True,'w',total=True)
    if has_art:
        for cc,k in enumerate(arts,start=1):
            cell(rt,cc,number(art_total[k]),WHITE,True,total=True)
        cell(rt,ncol-1,number(grand),GREEN,True,total=True)
    else:
        cell(rt,1,number(grand),GREEN,True,total=True)

    acts=tk.Frame(w,bg=BG);acts.pack(fill='x',padx=22,pady=(2,16))
    button(acts,'Ekspor CSV',lambda:_export_artist_csv(a,dates,arts,artists,store,day_total,has_art,w)).pack(side='left')
    button(acts,'Tutup',w.destroy,True).pack(side='right')
    w.bind('<Escape>',lambda e:w.destroy())

def _export_artist_csv(a,dates,arts,artists,store,day_total,has_art,parent):
    import csv
    safe=re.sub(r'[^\w.-]+','_',a['name']).strip('_') or 'akun'
    path=filedialog.asksaveasfilename(parent=parent,defaultextension='.csv',
        initialfile=f'data_harian_{safe}.csv',filetypes=[('CSV','*.csv')])
    if not path:return
    try:
        with open(path,'w',newline='',encoding='utf-8-sig') as fh:
            wr=csv.writer(fh)
            wr.writerow((['Tanggal']+arts+['Total']) if has_art else ['Tanggal','Streams'])
            for d in dates:
                iso=d.isoformat()
                if has_art:
                    wr.writerow([iso]+[(artists[k].get(iso) or 0) for k in arts]+[day_total(d) or 0])
                else:
                    wr.writerow([iso,store.get(iso) or 0])
    except OSError as exc:
        messagebox.showerror('Gagal menyimpan',str(exc),parent=parent);return
    messagebox.showinfo('Tersimpan','CSV disimpan:\n'+path,parent=parent)

def update_daily_chart():
    """Tab Stream Harian: kartu ringkasan per akun + grafik streams per hari (Semua Platform)."""
    days=daily_chart.days;today=date.today()
    dates=[today-timedelta(days=days-1-i) for i in range(days)]
    prev=[d-timedelta(days=days) for d in dates]        # jendela sebelumnya (untuk % perubahan)
    labels=[f'{d.day} {_MONTHS_ID[d.month-1]}' for d in dates]
    full=[f'{d.day} {_MONTHS_ID[d.month-1]} {d.year}' for d in dates]
    if not is_soundon():
        daily_head_var.set(f'Stream harian — {ACTIVE_DIST[0]}')
        _hide_channel_cards(0)
        daily_chart.set(labels,full,[],empty=f'Stream harian {ACTIVE_DIST[0]} diisi manual per periode.\nPembacaan otomatis per hari menyusul saat sinkron {ACTIVE_DIST[0]} didukung.')
        return
    per=[]
    for a in accounts:
        store=a.get('daily_streams') or {}
        vals=[store.get(d.isoformat()) for d in dates]
        if any(v is not None for v in vals):
            prev_tot=sum((store.get(d.isoformat()) or 0) for d in prev)
            per.append((sum(v or 0 for v in vals),a,vals,prev_tot))
    per.sort(key=lambda x:x[0],reverse=True)
    series=[(a['name'],DC.daily_color(i),vals) for i,(_,a,vals,_) in enumerate(per)]   # semua akun ditampilkan
    total=sum(x[0] for x in per)
    # skala batang mini = nilai harian tertinggi antar semua akun ("porsi dibanding akun tertinggi")
    top_day=max([v or 0 for _,_,vals,_ in per for v in vals] or [1]) or 1
    daily_head_var.set(f'{number(total)} streams dari {len(per)} akun · {days} hari terakhir')
    # ---- kartu: Total + tiap akun
    def pct(cur,old):
        if not old:return ('baru',GREEN) if cur else ('',MUTED)
        d=(cur-old)/old*100
        return (f'{d:+.0f}%',GREEN if d>=0 else RED)
    rows=[('Total',UI.INK,total,sum((p[3]) for p in per),[sum((v or 0) for _,_,vs,_ in per for v in [vs[i]]) for i in range(days)],None)]
    for i,(cur,a,vals,prev_tot) in enumerate(per):
        _account_daily_color[a.get('id')]=DC.daily_color(i)
        rows.append((a['name'],DC.daily_color(i),cur,prev_tot,[v or 0 for v in vals],a))
    while len(_channel_cards)<len(rows):
        _channel_cards.append(DC.ChannelCard(cards_wrap))
    for ci,(name,color,cur,old,bars,acc) in enumerate(rows):
        t,tc=pct(cur,old)
        _channel_cards[ci].set(name,color,number(cur),t,tc,'',bars,top_day)
        _channel_cards[ci].set_click((lambda a=acc:open_artist_detail(a)) if acc else None)
    _hide_channel_cards(len(rows))
    _channel_cols[0]=-1;_reflow_channel_cards()
    note=(f'{days} hari terakhir · {len(per)} akun · Semua Platform' if per else '')
    daily_chart.set(labels,full,series,note=note,
                    empty='Belum ada data harian.\nData per hari dibaca dari grafik Analytics saat Sinkron berikutnya.')

def _update_acc_cards(recs,all_streams):
    """Grid kartu akun di Ringkasan: porsi streams (ring), statistik, status sinkron, tren 14 hari."""
    ids={str(a['id']) for a in accounts}
    by_id={aid:st for _,st,aid,_,_ in sync_results() if aid in ids} if is_soundon() else {}
    style={'OK':('Berhasil',GREEN,PURPLE),'LOGIN':('Perlu login',AMBER,AMBER),'GAGAL':('Gagal',RED,RED),
           'LEWATI':('Dilewati',MUTED,UI.BLUE)}
    ranked=sorted(accounts,key=lambda a:(recs[str(a['id'])] or {}).get('streams',0) or 0,reverse=True)
    limit=len(ranked) if _acc_show_all[0] else 6
    while len(_acc_cards)<min(len(ranked),limit):
        c=DC.AccountCard(acc_grid);c._visible=False;_acc_cards.append(c)
    today=date.today();days=[today-timedelta(days=13-i) for i in range(14)]
    for i,c in enumerate(_acc_cards):
        if i>=len(ranked) or i>=limit:
            c._visible=False;continue
        a=ranked[i];r=recs[str(a['id'])] or {}
        st=r.get('streams',0) or 0
        if is_soundon():
            lab,scol,ring=style.get(by_id.get(str(a['id'])),('Belum sinkron',MUTED,UI.BLUE))
        else:
            lab,scol,ring=('Terisi',GREEN,PURPLE) if r else ('Belum diisi',MUTED,UI.BLUE)
        bal=money(float(a.get('balance',0) or 0),a.get('currency','IDR')) if a.get('balance_updated') else '—'
        ds=a.get('daily_streams') or {}
        when=a.get('balance_updated') or r.get('updated') or ''
        c.set(a['name'][:1],a['name'],f"{account_category(a) or '—'}  ·  #{a['id']}",
              (st/all_streams*100) if all_streams else 0,ring,
              [('music','Streams',number(st)),('headphones','Pendengar',number(r.get('listeners',0) or 0) if r else '—'),
               ('wallet','Saldo',bal)],
              lab,scol,'Sinkron terakhir',short_time(when) if when else 'belum pernah',
              [ds.get(d.isoformat()) for d in days],on_click=lambda a=a:open_artist_detail(a))
        c._visible=True
    _layout_acc_cards()
    for w in _acc_more.winfo_children():w.destroy()
    if len(ranked)>6:
        txt=('Tampilkan lebih sedikit' if _acc_show_all[0] else f'Tampilkan semua {len(ranked)} akun')
        button(_acc_more,txt,_toggle_acc_all,icon='chevron-down').pack(anchor='center')

def update_overview(start,end,platform):
    """Kepala, kartu, dan tab Ringkasan. Semua akun dihitung (tidak terpengaruh filter tabel)."""
    recs={str(a['id']):latest(a,start,end,platform) for a in accounts}
    def total(members,key):return sum((recs[str(a['id'])] or {}).get(key,0) for a in members)
    ind=[a for a in accounts if in_country(a,'Indonesia')];usa=[a for a in accounts if in_country(a,'Amerika Serikat')]
    all_streams=total(accounts,'streams')
    hero_title.set(f'{ACTIVE_DIST[0]}  ·  Total Streams  ·  {start} s.d. {end}')
    hero_value.set(number(all_streams))
    for w in hero_chip.winfo_children():w.destroy()
    series_all=monthly_series(accounts,'streams',platform)
    text,col=_change(series_all)
    if text:UI.pill(hero_chip,text+' '+_last_months()[-2],col,BG).pack(side='left')
    warned=sum(1 for a in accounts for x in region_readings(a,start,end,platform) if DC.region_warnings(x['id_pct'],x['us_pct']))
    if warned:
        chip=UI.pill(hero_chip,f'⚠ {warned} artis perlu dicek (AS > {DC.WARN_US}% / ID > {DC.WARN_ID}%)',RED,BG)
        chip.configure(cursor='hand2');chip.bind('<ButtonRelease-1>',lambda e:open_region_warnings())
        chip.pack(side='left',padx=(8,0))
    hero_head.set('Akun '+ACTIVE_DIST[0])
    hero_sub.set(f'{len(accounts)} akun  ·  {number(all_streams)} streams  ·  Indonesia {number(total(ind,"streams"))}  ·  Amerika Serikat {number(total(usa,"streams"))}')
    months=_last_months()
    # ---- Strip KPI: Streams, Pendengar, Disimpan, Saldo
    s_text,s_col=_change(series_all)
    stat_cards['Streams'].set(number(all_streams),f'ID {number(total(ind,"streams"))} · AS {number(total(usa,"streams"))}',
                              s_text,s_col or GREEN,series_all)
    listeners=monthly_series(accounts,'listeners',platform)
    l_text,l_col=_change(listeners)
    stat_cards['Pendengar'].set(number(total(accounts,'listeners')),f'ID {number(total(ind,"listeners"))} · AS {number(total(usa,"listeners"))}',
                                l_text,l_col or GREEN,listeners)
    def have(key):return any((recs[str(a['id'])] or {}).get(key) is not None for a in accounts)
    if have('saves'):
        stat_cards['Disimpan'].set(number(total(accounts,'saves')),'disimpan ke pustaka · periode ini')
    else:
        stat_cards['Disimpan'].set_unavailable('menunggu sinkron')
    # TikTok: Video / Tampilan / Suka
    for tile,key in ((tile_tt_video,'tiktok_videos'),(tile_tt_views,'tiktok_views'),(tile_tt_likes,'tiktok_likes')):
        if have(key):tile.set(number(total(accounts,key)),'periode ini')
        else:tile.set_unavailable('menunggu sinkron')
    idr=[a for a in accounts if a.get('currency','IDR')=='IDR' and a.get('balance_updated')]
    usd=[a for a in accounts if a.get('currency')=='USD' and a.get('balance_updated')]
    idr_total=sum(float(a.get('balance',0)) for a in idr);usd_total=sum(float(a.get('balance',0)) for a in usd)
    synced=[a.get('balance_updated') for a in accounts if a.get('balance_updated')]
    stat_cards['Saldo'].set(money(idr_total,'IDR'),(money(usd_total,'USD')+'  ·  ' if usd else '')+('Sinkron '+short_time(max(synced)) if synced else 'Belum disinkronkan'))
    # Penghasilan: Pendapatan & Penarikan bulan lalu (dari riwayat transaksi)
    if any(a.get('transactions') for a in accounts):
        m=_last_full_month();mlabel=BULAN_PENDEK[int(m[5:])-1]+' '+m[:4]
        tile_income.set(money_by_currency(accounts_month(accounts,m,'income')),'pendapatan '+mlabel)
        tile_royalti.set(money_by_currency(accounts_month(accounts,m,'out')),'penarikan '+mlabel)
    else:
        tile_income.set_unavailable('menunggu sinkron');tile_royalti.set_unavailable('menunggu sinkron')
    update_daily_chart()
    # Ringkasan
    line_chart.set(number(series_all[-1] or 0)+' bulan ini',months,
                   [('Indonesia',DC.ACCENT,monthly_series(ind,'streams',platform)),('Amerika Serikat',DC.SECOND,monthly_series(usa,'streams',platform))])
    top=sorted(((a,(recs[str(a['id'])] or {}).get('streams',0)) for a in accounts if recs[str(a['id'])]),key=lambda x:x[1],reverse=True)[:7]
    bar_chart.set(number(top[0][1]) if top else '—',[(a['name'].split()[0][:8],a['name'],v) for a,v in top])
    _update_acc_cards(recs,all_streams)
    ranked=sorted(idr,key=lambda a:float(a.get('balance',0)),reverse=True)[:5]
    hi=max([float(a.get('balance',0)) for a in ranked] or [1]) or 1
    balance_list.set(money(idr_total,'IDR'),[(a['name'],money(float(a.get('balance',0)),'IDR'),float(a.get('balance',0))/hi,DC.ACCENT if i==0 else UI.mix(PANEL,PURPLE,0.32))
                                             for i,a in enumerate(ranked)],sub=(money(usd_total,'USD')+' dari akun USD') if usd else '')
    # ---- Per toko: jumlahkan streams per ID toko dari semua akun (data dsp/trend)
    store_tot={}
    for a in accounts:
        ps=(recs[str(a['id'])] or {}).get('per_store') or {}
        if isinstance(ps,dict):
            for sid,v in ps.items():
                try:store_tot[str(sid)]=store_tot.get(str(sid),0)+int(v)
                except Exception:pass
    if store_tot:
        ordered=sorted(store_tot.items(),key=lambda x:x[1],reverse=True)
        shi=max([v for _,v in ordered] or [1]) or 1
        store_sum=sum(v for _,v in ordered)
        _store_cols=[DC.ACCENT,UI.BLUE,UI.GREEN,UI.mix(DC.ACCENT,UI.WHITE,0.3),UI.mix(UI.BLUE,UI.WHITE,0.3),UI.RED]
        store_bars.set(number(store_sum),
                       [(auto_sync.store_name(sid),number(v)+' streams',(v/store_sum if store_sum else 0),_store_cols[i%len(_store_cols)])
                        for i,(sid,v) in enumerate(ordered[:8])],
                       sub='%d toko · periode ini'%len(ordered))
    else:
        store_bars.set('—',[],empty=('Belum tersedia — Sinkron untuk mengisi (Spotify, Apple Music, dll.).' if is_soundon()
                                      else 'Belum tersedia — isi lewat Data, atau rincian per toko akan terisi saat sinkron %s didukung.'%ACTIVE_DIST[0]))
    # ---- Lagu teratas (katalog lagu semua akun)
    allsongs=[(a,s) for a in accounts for s in (a.get('songs') or []) if isinstance(s,dict)]
    if allsongs:
        allsongs.sort(key=lambda x:x[1].get('stream',0),reverse=True)
        shi=allsongs[0][1].get('stream',0) or 1
        s_sum=sum(s.get('stream',0) for _,s in allsongs)
        songs_bars.set(number(len(allsongs))+' lagu',
                       [((s.get('title','(tanpa judul)') or '(tanpa judul)')+'  ·  '+short_name(a['name'],14),
                         number(s.get('stream',0)),s.get('stream',0)/shi,DC.ACCENT if i==0 else UI.mix(PANEL,PURPLE,0.32))
                        for i,(a,s) in enumerate(allsongs[:6])],
                       sub='%d lagu dari %d akun'%(len(allsongs),sum(1 for a in accounts if a.get('songs'))))
    else:
        songs_bars.set('—',[],empty=('Belum ada data lagu — Sinkron akun SoundOn (4.19.0+) untuk membaca daftar lagu. Lihat semua di menu Lagu.'
                                     if is_soundon() else 'Katalog lagu otomatis baru tersedia untuk SoundOn.'))
    # ---- Negara teratas (ringkas; detail lengkap di menu Negara)
    if is_soundon():
        c_rows,c_tot,_c_rev,_c_n=country_breakdown(accounts,start,end,platform)
        if c_rows:
            chi=c_rows[0]['streams'] or 1
            country_bars.set(number(c_tot)+' streams',
                             [(r['name']+'  ·  '+_pct(r['streams'],c_tot),number(r['streams']),
                               (r['streams']/chi) if chi else 0,DC.ACCENT if i==0 else UI.mix(PANEL,PURPLE,0.32))
                              for i,r in enumerate(c_rows[:6])],
                             sub='%d negara · perkiraan · lihat semua di menu Negara'%len(c_rows))
        else:
            country_bars.set('—',[],empty='Belum ada data Asal Streams — aktifkan "Baca juga Asal Streams" di Pengaturan lalu Sinkron. Detail di menu Negara.')
    else:
        country_bars.set('—',[],empty='Perkiraan negara otomatis baru tersedia untuk SoundOn.')
    if not is_soundon():
        # Distributor tanpa sinkron: aktivitas = input manual terbaru, status = akun yang sudah diisi periode ini.
        activity.title,status_grid.title='Input data terbaru','Data periode ini'
        entries=sorted(((r.get('updated',''),a,r) for a in accounts for r in a.get('records',[])),key=lambda x:x[0],reverse=True)[:5]
        activity.set([('OK',a['name'],f'{number(r.get("streams",0))} streams · {r.get("start","")[5:]}–{r.get("end","")[5:]}',short_time(when))
                      for when,a,r in entries])
        filled=sum(1 for a in accounts if recs[str(a['id'])])
        status_grid.set(f'{filled}/{len(accounts)} terisi',[(a['name'],'OK' if recs[str(a['id'])] else None)
                                                           for a in sorted(accounts,key=lambda a:int(a['id']))])
        return
    activity.title,status_grid.title='Aktivitas sinkron terakhir','Status sinkron akun'
    ids={str(a['id']) for a in accounts}
    run=[x for x in sync_results() if x[2] in ids]
    rows=[]
    for when,status,aid,name,note in reversed(run[-5:]):
        short=note.split(' · ')[0] if status=='OK' else note
        rows.append((status,name,short[:40],short_time(when+':00')))
    activity.set(rows)
    by_id={aid:status for _,status,aid,_,_ in run}                      # status terbaru tiap akun
    ok=sum(1 for aid,s in by_id.items() if s=='OK' and aid in ids)
    status_grid.set(f'{ok}/{len(accounts)} berhasil' if by_id else 'Belum ada sinkron',
                    [(a['name'],by_id.get(str(a['id']))) for a in sorted(accounts,key=lambda a:int(a['id']))])
bar=tk.Frame(table_view,bg=BG);bar.pack(fill='x',pady=(0,10))
label(bar,'Daftar Akun',14,bold=True).pack(side='left',padx=(0,6))
category_var=tk.StringVar(value='Semua Kategori')
category_filter=ttk.Combobox(bar,textvariable=category_var,values=['Semua Kategori']+categories,state='readonly',style='Dark.TCombobox',width=17)
category_filter.pack(side='left',padx=6)
category_var.trace_add('write',lambda *_:refresh())
search_var=tk.StringVar();sort_var=tk.StringVar(value='Streams terbanyak')
search=UI.search_entry(bar,search_var,'Cari nama atau ID akun…',width=22)
search.pack(side='right',padx=(8,0))
_search_job=None
def delayed_search(*_):
    global _search_job
    if _search_job is not None:root.after_cancel(_search_job)
    _search_job=root.after(180,refresh)
search_var.trace_add('write',delayed_search)
ttk.Combobox(bar,textvariable=sort_var,values=['Streams terbanyak','Streams tersedikit','Saldo terbesar','Nama A–Z'],state='readonly',style='Dark.TCombobox',width=17).pack(side='right',padx=6)
sort_var.trace_add('write',lambda *_:refresh())
label(bar,'Urutkan',9,DIM).pack(side='right')
status_var=tk.StringVar();tk.Label(table_view,textvariable=status_var,font=(FONT,9),fg=MUTED,bg=BG,anchor='w').pack(side='bottom',fill='x',pady=(4,0))
total_line=tk.Frame(table_view,bg=BG);total_line.pack(side='bottom',fill='x',pady=(10,0))
totals_var=tk.StringVar();tk.Label(total_line,textvariable=totals_var,font=(FONT,10,'bold'),fg=GREEN,bg=BG,anchor='w').pack(side='left')
wrap=panel(table_view);wrap.pack(fill='both',expand=True)
from account_table import AccountTable
def _row_menu(r):
    a=r['account']
    items=[]
    if is_soundon(a):
        items.append(('Sinkron akun ini',lambda:start_sync(only_ids=[a['id']])))
    items+=[('Baca Streams',lambda:read_visible(a,'streams')),('Baca Pendengar',lambda:read_visible(a,'listeners')),
            ('Baca Saldo',lambda:read_visible(a,'balance'))]
    return items
# Bilah pilihan: muncul saat ada akun yang dicentang (untuk hapus sekaligus).
sel_bar=tk.Frame(wrap,bg=UI.mix(PANEL,RED,0.08))
sel_text=tk.StringVar()
UI.icon(sel_bar,'box-check',16,PURPLE,UI.mix(PANEL,RED,0.08)).pack(side='left',padx=(14,8),pady=10)
tk.Label(sel_bar,textvariable=sel_text,bg=UI.mix(PANEL,RED,0.08),fg=WHITE,font=(FONT,10,'bold')).pack(side='left')
RoundButton(sel_bar,'Batal',lambda:account_table.clear_selection(),variant='ghost',height=30,font_size=9).pack(side='right',padx=(4,10))
RoundButton(sel_bar,'Hapus akun terpilih',lambda:delete_accounts([r['account'] for r in account_table.selected_rows()]),
            icon='trash',variant='danger',height=30,font_size=9).pack(side='right')
def _selection_changed(count):
    if count:
        sel_text.set(f'{count} akun dipilih')
        if not sel_bar.winfo_manager() and account_table.winfo_manager():sel_bar.pack(fill='x',padx=8,pady=(8,0),before=account_table)
    elif sel_bar.winfo_manager():sel_bar.pack_forget()
account_table=AccountTable(wrap,{'open':lambda r:open_streams(r['account']),'data':lambda r:edit(r['account']),'upload':lambda r:quick_upload(r['account']),
                                 'more':lambda r:show_actions(r['account']),'delete':lambda r:delete_accounts([r['account']])},_row_menu)
account_table.on_selection=_selection_changed
account_table.pack(fill='both',expand=True,padx=8,pady=8)
# Full-size independent content surface for sidebar pages; dashboard widgets stay intact.
page_overlay=tk.Frame(main,bg=BG)
page_header=tk.Frame(page_overlay,bg=BG);page_header.pack(fill='x',pady=(0,16))
# Judul halaman gaya contoh video: kata utama tebal + kata kedua miring serif berwarna aksen.
_PAGE_TITLES={'Akun':('Akun','Anda'),'Lagu':('Katalog','lagu'),'Royalti':('Rincian','royalti'),'Rilisan':('Semua','rilisan'),
              'Notifikasi':('Kotak','masuk'),'Bandingkan':('Bandingkan','akun'),'Analytics':('Analytics','wilayah'),
              'Penghasilan':('Penghasilan','bulanan'),'Negara':('Streams per','negara'),'Inventaris HP':('Inventaris','HP'),
              'Pengaturan':('Pengaturan','aplikasi'),'Semua Distributor':('Semua','distributor')}
class _TitleCanvas(tk.Canvas):
    """Judul halaman; configure(text=...) tetap didukung seperti Label biasa."""
    def configure(self,cnf=None,**kw):
        if 'text' in kw:self._draw(kw.pop('text'))
        if cnf or kw:return super().configure(cnf,**kw)
    config=configure
    def _draw(self,text):
        self.delete('all')
        main_t,it=_PAGE_TITLES.get(text,(text,''))
        f1=(FONT,28,'bold');w1=UI.text_width(f1,main_t)
        self.create_text(0,42,text=main_t,anchor='sw',font=f1,fill=WHITE)
        w=w1
        if it:
            self.create_text(w1+11,43,text=it,anchor='sw',font=(UI.SERIF_FONT,29,'italic'),fill=UI.SERIF)
            w=w1+11+UI.text_width((UI.SERIF_FONT,29,'normal'),it)+14
        super().configure(width=int(w)+4)
page_title=_TitleCanvas(page_header,height=48,width=400,bg=BG,highlightthickness=0);page_title.pack(anchor='w')
page_title.configure(text='Akun')
page_subtitle=label(page_header,'',10,MUTED);page_subtitle.pack(anchor='w',pady=(0,0))
# Bagian atas yang tidak ikut digulir: ringkasan & filter penting tiap halaman.
page_fixed=tk.Frame(page_overlay,bg=BG);page_fixed.pack(fill='x')
page_wrap=panel(page_overlay);page_wrap.pack(fill='both',expand=True)
page_canvas=tk.Canvas(page_wrap,bg=PANEL,highlightthickness=0)
page_scroll=ttk.Scrollbar(page_wrap,orient='vertical',command=page_canvas.yview,style='Dark.Vertical.TScrollbar')
page_canvas.configure(yscrollcommand=page_scroll.set)
page_scroll.pack(side='right',fill='y',padx=(0,4),pady=10);page_canvas.pack(side='left',fill='both',expand=True,padx=(4,0),pady=4)
page_body=None
page_window=None
def _page_region():
    if page_body is None:return
    try:page_canvas.configure(scrollregion=(0,0,page_canvas.winfo_width(),page_body.winfo_reqheight()))
    except tk.TclError:pass

def _resize_page_windows(event):
    for win in list(page_windows.values()):
        try: page_canvas.itemconfigure(win,width=event.width)
        except tk.TclError: pass
    root.after_idle(_page_region)
page_canvas.bind('<Configure>',_resize_page_windows)
# Satu pengendali gulir untuk seluruh aplikasi (lihat ui_theme.WheelScroller).
def _active_scroll_canvas():
    if active_page!='Dashboard' and page_overlay.winfo_manager():return page_canvas
    return account_table.body
scroller=UI.WheelScroller(root,_active_scroll_canvas)
root.after(50,_drain_ui_queue)
update_distributor_chrome()
refresh()
# Status Chrome tiap akun diperiksa di latar belakang (localhost saja) setiap 20 detik.
def _chrome_status_loop():
    poll_chrome_status()
    root.after(20000,_chrome_status_loop)
root.after(1500,_chrome_status_loop)
root.after(180000,_sync_scheduler)   # cek jadwal sinkron 3 menit setelah aplikasi dibuka, lalu tiap menit
root.after(60000,_update_watcher)    # cek pembaruan GitHub tiap 20 menit selama aplikasi terbuka
root.after(15000,_upload_watch_tick)  # folder pantau Studio unggah
root.protocol('WM_DELETE_WINDOW',_on_root_close)
def _start_primary_ui():
    if UI.load_settings().get('ui_mode')=='classic':
        root.deiconify();return
    try:
        import webui
        webui.connect_app(_web_status,_web_action,_web_upload_state)
        _WEB_PRIMARY[0]=True
        webui.open_window(APP_VERSION)
        _start_web_watch()
    except Exception as exc:
        _sync_log('Tampilan baru gagal dibuka: '+str(exc)[:200])
        root.deiconify()
_start_primary_ui()
root.mainloop()
if _restart_for_update:
    # 75 = keluar untuk pembaruan; run_app.bat menutup konsol lama tanpa pause.
    os._exit(75)
