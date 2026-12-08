# Catatan pengembang — SoundOn Account Manager

Untuk Claude (atau pengembang lain) yang melanjutkan aplikasi ini di sesi baru.

## Sumber kode
- Kode terbaru = folder `SoundOn_Account_Manager/app/` (+ `SoundOn_Account_Manager/run_app.bat`) di repo `AgusGohol/soundon-update`
  (sejak 3.16.1). PENTING: sebelum mengubah apa pun, bandingkan APP_VERSION di repo dengan versi
  rilis Latest. Rilis bisa juga diterbitkan dari luar repo (unggah manual);
  bila rilis lebih baru, ambil kode dari ZIP rilis itu, commit ke repo, baru lanjut. ZIP rilis:
  `https://github.com/AgusGohol/soundon-update/releases/latest/download/manifest.json`
  → `zip_name` → `https://github.com/AgusGohol/soundon-update/releases/download/<tag>/<zip_name>`
- Aplikasi Python/Tkinter + Playwright, Windows.
- Bahasa antarmuka & catatan: Bahasa Indonesia. Pengguna: Agus (admin), ±66 akun SoundOn.

## Merilis versi baru
1. Ubah versi di 3 tempat: `APP_VERSION` di `soundon_dashboard.py`, judul Studio di
   `upload_manager.py` (`SoundOn x.y.z — Studio unggah`), baris pertama `README.txt`.
2. Tambah entri di `docs/Riwayat_Perbaikan.txt` dengan format `x.y.z: Judul singkat.` lalu poin-poin.
   Judul itu otomatis jadi catatan di jendela pembaruan.
3. Cek lokal: `python tools/buat_rilis.py` → `dist/SoundOn_Update_x.y.z.zip` + `dist/manifest.json`
   (folder `dist/` tidak di-commit).
4. Commit lalu push. Workflow `.github/workflows/rilis.yml` (push ke `main` atau `claude/**`) membuat
   paket dengan `tools/buat_rilis.py` dan menerbitkan rilis **Latest** `vx.y.z` berisi ZIP +
   `manifest.json`, hanya bila tag itu belum ada. Tidak perlu token di sesi. Cara cadangan:
   - `gh release create vx.y.z dist/SoundOn_Update_x.y.z.zip dist/manifest.json --repo AgusGohol/soundon-update --latest --title "SoundOn x.y.z" --notes "<judul>"`
5. Cek: `.../releases/latest/download/manifest.json` menunjukkan versi baru. Semua klien memasang
   otomatis saat dibuka atau ≤20 menit bila sedang terbuka.

## Aturan yang tidak boleh dilanggar
- Updater tidak pernah menimpa `soundon.license`, `update_config.json`, atau folder data
  `~/SoundOnAccounts` (akun, profil Chrome, laporan). Jangan masukkan file itu ke ZIP.
- Isi ZIP hanya *.py, *.bat, *.txt, *.csv, *.json, *.md di akar, `docs/`, atau `tools/`.
- Bot unggah berhenti di Review, KECUALI pengguna mencentang "Submit otomatis" di Studio (sejak 3.17.0).
  Submit rilis hanya ditekan lewat `submit_release()` di `soundon_upload_flow.py`: satu kali per lagu,
  `submit_clicked` dicatat sebelum klik, lagu yang sudah ditekan tidak pernah dikirim ulang, dialog
  persetujuan (centang) / tak dikenal menghentikan proses.
- Sinkron hanya membaca halaman SoundOn yang tampil (tanpa API privat, tanpa mengubah apa pun).
- Thread latar tidak menyentuh Tk langsung — pakai `ui_call(fn)`.
- Studio unggah: setiap proses punya `cancel` sendiri (`self.run`); tunggu di alur harus lewat
  `Flow.check()` agar berdetak, karena 4 menit tanpa detak dilepas pengaman macet (`watchdog()`).
- Multi-distributor (4.0.0): `ALL_ACCOUNTS` = semua akun (yang disimpan `persist()`); `accounts` = tampilan
  distributor aktif, `soundon_list` = akun SoundOn. Keduanya diisi ulang di tempat oleh `_rebuild_views()`
  (dipanggil `persist()`). Tambah/hapus/impor akun selalu lewat `ALL_ACCOUNTS`. Sinkron, Ulangi, dan Studio
  unggah hanya memakai `soundon_list`. Akun tanpa 'distributor' = SoundOn. Distributor lain: input manual
  (`edit()`; pendapatan bulanan = transaksi remark 'MANUAL'). Daftar distributor di `distributors.py`.
- Cover (4.1.0): `cover_mode` 'Otomatis' (bawaan, juga nilai lama 'AI SoundOn') = `cover_art.ensure(job)` membuat
  PNG 3000x3000 tanpa teks (Python murni, tanpa Pillow) lalu diunggah sebagai file; 'AI SoundOn (premium)' = tombol
  Generate AI cover SoundOn (khusus premium); 'File' = gambar pengguna.
- Stream harian (4.4.0): tab Dashboard "Stream Harian" (DC.DailyChart) = batang bertumpuk streams per hari per akun
  + garis total, pilihan 7/14/30 hari. Data per akun di `a['daily_streams']` = {'YYYY-MM-DD': streams} (180 hari
  terakhir, hanya platform 'Semua Platform'). Diisi saat sinkron: utamanya dari badan JSON yang ditangkap
  halaman Analytics (auto_sync daily_from_json: pilih deret angka/daftar objek yang jumlahnya ≈ Streams, toleransi 6%),
  cadangan dari grafik ECharts (CHART_DAILY_JS) bila window.echarts tersedia. SoundOn TIDAK membuka window.echarts,
  jadi JSON adalah jalur utama. Semua disimpan hanya bila jumlah harian ≈ angka kartu Streams.
  `update_daily_chart()` dipanggil dari `update_overview()` dan saat rentang diubah.
- Kartu ringkasan per akun (4.5.0): `DC.ChannelCard` dalam `cards_wrap` (grid responsif `_reflow_channel_cards`,
  pool `_channel_cards`), kartu Total di depan lalu tiap akun diurutkan dari terbesar.
- Rincian per hari per artis (4.6.0): kartu akun dipasang `set_click` → `open_artist_detail(a)` = Toplevel tabel
  tanggal × artis (+ kolom/baris Total) + Ekspor CSV (`_export_artist_csv`). Data per-artis di `a['daily_artists']`
  = {label_artis: {'YYYY-MM-DD': streams}}. Diisi saat sinkron oleh `auto_sync.daily_by_group_from_json` (kelompokkan
  baris JSON datar pada field kategori terdeteksi; grand total ≈ total akun, toleransi 8%, 2..200 grup); `group_report`
  menulis diagnosa bila gagal. `upsert_record` mengganti rentang yang disinkron di tiap artis dan menjaga kunci tanggal
  selaras dengan `daily_streams`. Bila `daily_artists` kosong, jendela fallback ke total harian `daily_streams`.
- Susunan folder (4.3.0): di komputer pengguna hanya `run_app.bat` + folder `app/` (semua program, docs, tools,
  soundon.license, update_config.json). ZIP rilis tetap DATAR (tanpa run_app.bat) agar updater lama bisa memasang;
  `layout.ensure()` di awal `soundon_dashboard.py` memindah susunan lama ke `app/` lalu membuka ulang, dan dari `app/`
  menulis `run_app.bat` atas (`layout.LAUNCHER_TEXT`, harus < 534 byte) serta menghapus sisa file lama di folder atas.
  Ubah peluncur hanya lewat `LAUNCHER_TEXT` (salinan repo `../run_app.bat` harus sama).
- Kata sandi (4.2.1): `app_login.gate(root)` dipanggil sebelum sidebar dibuat (root disembunyikan sampai lolos).
  Hanya satu kata sandi (tanpa email/nama), hash PBKDF2-SHA256 200k + salt di `~/SoundOnAccounts/login.json`
  (`{'enabled', 'password': {salt, hash, created}}`). login.json 4.2.0 (`users`) tetap diterima sampai sandi diganti.
  Tanpa login.json = jendela buat kata sandi (bisa Lewati). Hanya mengunci tampilan; file data tidak dienkripsi.
  Lupa sandi: hapus login.json.
- Hanya halaman aktif yang hidup (batas handle Windows); halaman lain dihancurkan saat pindah menu.

## Berkas utama
- `soundon_dashboard.py` — aplikasi utama (Semua Distributor, Dashboard, Daftar Akun, Analytics, Penghasilan,
  Inventaris HP, Pengaturan), sinkron otomatis, pembaruan berkala.
- `auto_sync.py` — sinkron Streams/Pendengar/Saldo/Asal Streams lewat Chrome (CDP, port 20000+id).
- `transactions.py` — baca & rekap Riwayat Transaksi SoundOn (a['transactions'], Rekap pendapatan bulanan).
- `updater.py` — pembaruan dari GitHub Releases (SHA-256, cadangan, exit code 75).
- `tools/buat_rilis.py` — membuat paket rilis (dipakai GitHub Actions).
- `upload_manager.py` — Studio unggah; `upload_quick.py` — tombol Unggah per akun + Pengaturan unggah (ui_settings `upload_defaults`); `upload_folder.py` — folder pantau (~/SoundOnUnggah, opsional). `account_table.py`, `date_picker.py`, `ui_theme.py` — UI; `dashboard_charts.py` — kartu & grafik Dashboard (Canvas).
