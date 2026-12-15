"""Nama artis yang benar untuk data Asal Streams.

Sinkron sebelum 4.48.2 kadang menyimpan huruf avatar ("C") sebagai nama artis, karena baris pertama
sel nama di tab Artists SoundOn adalah huruf di dalam lingkaran avatar. Modul ini menebak nama
lengkapnya dari data lain akun yang sama: daftar artis, Streams harian per artis, katalog lagu, dan
nama akun. Hanya dipakai bila nama yang tersimpan memang terlihat seperti huruf avatar.
"""


def _clean(v):
    return ' '.join(str(v or '').split())


def looks_like_avatar(name):
    """True bila nama hanya satu huruf/angka (huruf avatar) atau kosong."""
    n = _clean(name)
    return len(n) <= 1


def known_names(a):
    """Nama artis yang dikenal untuk akun ini, urut dari sumber paling bisa dipercaya."""
    out = []

    def add(n):
        n = _clean(n)
        if len(n) > 1 and n.casefold() not in {x.casefold() for x in out}:
            out.append(n)
    for x in a.get('artists') or []:
        if isinstance(x, dict):
            add(x.get('name'))
    for k in (a.get('daily_artists') or {}):
        add(k)
    for s in a.get('songs') or []:
        if isinstance(s, dict):
            for n in str(s.get('artist') or '').split(','):
                add(n)
    add(a.get('name'))
    return out


def resolve(a, name, taken=()):
    """Nama artis untuk ditampilkan/disimpan. Nama asli dikembalikan apa adanya bila bukan huruf avatar.

    Huruf avatar diganti nama dikenal yang berawalan huruf sama (yang belum dipakai artis lain di akun
    ini lebih dulu). Bila tidak ada yang cocok, dipakai satu-satunya nama yang dikenal; bila tetap tidak
    jelas, None (pemanggil menampilkan "Artis #<id>").
    """
    n = _clean(name)
    if not looks_like_avatar(n):
        return n
    names = known_names(a)
    used = {_clean(t).casefold() for t in taken}
    if n:
        same = [x for x in names if x[:1].casefold() == n.casefold()]
        free = [x for x in same if x.casefold() not in used]
        if free:
            return free[0]
        if same:
            return same[0]
    if len(names) == 1:
        return names[0]
    return None
