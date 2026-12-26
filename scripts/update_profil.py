"""Menggambar kapal container (stack), kartu project, dan grafik kontribusi dari data GitHub.

Dijalankan otomatis oleh .github/workflows/update-profil.yml.
Coba di komputer sendiri: python scripts/update_profil.py
"""

import json
import os
import re
import textwrap
import urllib.request
from datetime import datetime, timedelta, timezone
from html import escape
from pathlib import Path

USERNAME = "NabihahAlya"
# Diketik bergantian di bawah nama. Bebas diubah, paling panjang sekitar 30 huruf.
KETIKAN = [
    "Software Engineer",
    "Suka bikin aplikasi web",
    "Ngulik data pakai Python",
    "Lagi belajar Docker Compose",
]
# Spanduk ajakan di bawah kapal: (judul, keterangan, tulisan tombol).
AJAKAN = ("Open to internships & collabs", "Have an opening or a project idea? Let's talk!", "Contact me")
BULAN = ["Januari", "Februari", "Maret", "April", "Mei", "Juni", "Juli", "Agustus", "September", "Oktober", "November", "Desember"]
AKAR = Path(__file__).resolve().parent.parent

# Muatan kapal: (nama, warna container, warna tulisan). Bebas ditambah atau dihapus.
# Bahasa utama dari repo baru yang belum ada di sini ikut dimuat otomatis.
STACK = [
    ("TypeScript", "#2F6FDE", "#FFFFFF"),
    ("Next.js", "#1B2333", "#FFFFFF"),
    ("React", "#5CCFEE", "#1B2333"),
    ("Tailwind CSS", "#14A5B8", "#FFFFFF"),
    ("Vue", "#2FA374", "#FFFFFF"),
    ("Laravel", "#D94F45", "#FFFFFF"),
    ("PostgreSQL", "#3F62A8", "#FFFFFF"),
    ("Prisma", "#5A52B5", "#FFFFFF"),
    ("Python", "#F2C230", "#1B2333"),
]
# Yang sedang dipelajari: container terakhir, diturunkan pakai tali.
DIPELAJARI = ("Docker", "#1D8FE0", "#FFFFFF")

# Kartu project: repo -> (penjelasan, dibuat dengan).
# Repo lain ikut tampil otomatis kalau kolom "Description" di GitHub-nya diisi.
PROJECT = {
    "MedSecure": ("Mengunci foto rontgen pasien, dan ketahuan kalau fotonya diubah orang.", ["Python", "Streamlit"]),
    "Learning-Analytics-Project": ("Memprediksi kelulusan mahasiswa, lalu mengecek apakah hasilnya adil.", ["Python", "scikit-learn"]),
    "task-management": ("Aplikasi untuk mengatur project dan membagi tugas dalam tim.", ["Next.js", "Prisma", "PostgreSQL"]),
    "simega2": ("Mengelola karyawan, jadwal shift, dan gaji. Project tim.", ["Vue", "Laravel"]),
}
MAKS_PROJECT = 6  # yang paling baru dikerjakan didahulukan

# Warna untuk bahasa yang masuk otomatis.
WARNA_OTOMATIS = [("#F28C38", "#1B2333"), ("#B8447C", "#FFFFFF"), ("#7A6FD0", "#FFFFFF"), ("#5B6B82", "#FFFFFF")]

TEMA = {
    "siang": {
        "langit": ("#BFE3F5", "#FDF1DC"), "teks": "#12304A", "teks2": "#34546E",
        "benda": "#FFB93B", "laut": ("#5FB3D4", "#3B93BC", "#22749F"),
        "lambung": "#C8402F", "garis": "#FFFFFF", "kabin": "#FFFFFF",
        "jendela": "#2B5672", "tiang": "#12304A",
        "batang": "#2B7BA3", "puncak": "#D9602B",
    },
    "malam": {
        "langit": ("#0B1530", "#27406B"), "teks": "#F4F7FF", "teks2": "#B9C8E6",
        "benda": "#F7E9B8", "laut": ("#1F4A74", "#173A60", "#0F2A49"),
        "lambung": "#A93528", "garis": "#E6ECF8", "kabin": "#DCE4F2",
        "jendela": "#FFD166", "tiang": "#B9C8E6",
        "batang": "#5B93C7", "puncak": "#F7AE45",
    },
}

LEBAR = 900
# Semua gambar memakai skala yang sama, jadi ukuran huruf ini seragam dan mendekati teks GitHub.
JUDUL, TEKS, KECIL = 20, 16, 14
HURUF = (
    'text{font-family:-apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}'
    '.mono{font-family:ui-monospace,SFMono-Regular,Consolas,"Liberation Mono",monospace}'
)
KOLOM = 4
MAKS = 16  # container terbanyak di kapal
KOTAK_L, KOTAK_T, JARAK = 156, 44, 5


def ambil(url):
    header = {"Accept": "application/vnd.github+json", "User-Agent": "update-profil"}
    if os.environ.get("GITHUB_TOKEN"):
        header["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    permintaan = urllib.request.Request(url, headers=header)
    with urllib.request.urlopen(permintaan, timeout=30) as respons:
        return json.load(respons)


def ambil_repo():
    semua, halaman = [], 1
    while True:
        url = f"https://api.github.com/users/{USERNAME}/repos?per_page=100&page={halaman}"
        data = ambil(url)
        semua += data
        if len(data) < 100:
            break
        halaman += 1
    return [r for r in semua if not r["fork"]]


def ambil_kontribusi():
    """Baca kalender kontribusi publik, jumlahkan per bulan: [("2026-01", 12), ...] untuk 12 bulan terakhir."""
    url = f"https://github.com/users/{USERNAME}/contributions"
    permintaan = urllib.request.Request(url, headers={"User-Agent": "update-profil"})
    with urllib.request.urlopen(permintaan, timeout=30) as respons:
        html = respons.read().decode("utf-8")
    tanggal = {}
    for sel in re.findall(r"<td[^>]*data-date=[^>]*>", html):
        tanggal[re.search(r'id="([^"]+)"', sel)[1]] = re.search(r'data-date="([^"]+)"', sel)[1]
    jumlah = re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contribution', html)
    if len(tanggal) < 300 or len(jumlah) != len(tanggal):
        raise SystemExit("Format kalender kontribusi GitHub berubah, gambar lama dipertahankan.")
    bulan = dict.fromkeys(sorted({t[:7] for t in tanggal.values()}), 0)
    for sel, n in jumlah:
        bulan[tanggal[sel][:7]] += 0 if n == "No" else int(n.replace(",", ""))
    return list(bulan.items())[-12:]


def susun_muatan(repo):
    """STACK + bahasa utama repo yang belum terdaftar + yang sedang dipelajari."""
    muatan = list(STACK)
    dikenal = {nama for nama, *_ in STACK} | {DIPELAJARI[0], "Dockerfile"}
    baru = []
    for r in sorted(repo, key=lambda r: r["created_at"]):
        if r["language"] and r["language"] not in dikenal:
            dikenal.add(r["language"])
            baru.append(r["language"])
    muatan += [(b, *WARNA_OTOMATIS[i % len(WARNA_OTOMATIS)]) for i, b in enumerate(baru)]
    return muatan[: MAKS - 1] + [DIPELAJARI]


def potong_nama(nama, maks=17):
    """Bagi nama panjang jadi paling banyak dua baris."""
    if len(nama) <= maks:
        return [nama]
    potongan = max(nama.rfind(p, 0, maks) for p in "-_.")
    potongan = potongan + 1 if potongan > 0 else maks
    baris1, baris2 = nama[:potongan], nama[potongan:]
    if len(baris2) > maks:
        baris2 = baris2[: maks - 1] + "…"
    return [baris1, baris2]


def gambar_container(barang, x, y, terbaru):
    nama, latar, tulisan = barang
    tengah = x + KOTAK_L / 2
    isi = [f'<rect x="{x}" y="{y}" width="{KOTAK_L}" height="{KOTAK_T}" rx="3" fill="{latar}"/>']
    for i in range(1, 13):
        isi.append(f'<rect x="{x + i * 12}" y="{y + 5}" width="2" height="{KOTAK_T - 10}" fill="#000" opacity=".1"/>')
    isi.append(f'<path d="M{x} {y + 2}h{KOTAK_L}M{x} {y + KOTAK_T - 2}h{KOTAK_L}" stroke="#000" stroke-opacity=".25" stroke-width="4"/>')
    baris = potong_nama(nama)
    awal = y + KOTAK_T / 2 + 5 - (len(baris) - 1) * 8.5
    for i, teks in enumerate(baris):
        isi.append(f'<text x="{tengah}" y="{awal + i * 17}" class="nama mono" fill="{tulisan}">{escape(teks)}</text>')
    if terbaru:  # container terakhir diturunkan dengan tali derek
        isi.insert(0, f'<path class="tali" d="M{x + 20} {y}L{tengah} {y - 34}L{x + KOTAK_L - 20} {y}M{tengah} {y - 34}V{y - 700}"/>')
        return '<g class="turun">' + "".join(isi) + "</g>"
    return "<g>" + "".join(isi) + "</g>"


def ombak(y, tinggi, warna, kelas, bawah):
    jalur = f"M-240 {y}" + "".join(f"q30 -{tinggi} 60 0t60 0" for _ in range(12))
    return f'<path class="{kelas}" d="{jalur}V{bawah}H-240Z" fill="{warna}"/>'


def gambar_nama(nama, warna):
    """Tiap huruf jadi elemen sendiri supaya bisa muncul bergantian lalu mengombak."""
    return "".join(
        f'<text class="huruf mono" style="animation-delay:{i * .09:.2f}s,{1.5 + i * .09:.2f}s" x="{40 + i * 21.5:.1f}" y="62" font-size="36" font-weight="700" fill="{warna}">{escape(h)}</text>'
        for i, h in enumerate(nama) if h != " "
    )


def gambar_ketikan(warna, warna_kursor):
    """Ketik, tahan, hapus, lalu lanjut ke kalimat berikutnya. Mengembalikan (css, elemen)."""
    lebar_huruf, giliran = 12, 100 / len(KETIKAN)
    css, isi, kursor = [], [], []
    for i, kalimat in enumerate(KETIKAN):
        n = len(kalimat)
        lebar = n * lebar_huruf
        a, b, c, d = (f"{(i + bagian) * giliran:.2f}%" for bagian in (.02, .38, .80, .96))
        langkah = f"animation-timing-function:steps({n})"
        tutup, buka = "clip-path:inset(-9px 100% -9px 0)", "clip-path:inset(-9px 0 -9px 0)"
        css.append(f"@keyframes k{i}{{0%{{opacity:1;{tutup}}}{a}{{{tutup};{langkah}}}{b}{{{buka}}}{c}{{{buka};{langkah}}}{d},100%{{opacity:1;{tutup}}}}}")
        kursor.append(f"{a}{{transform:translateX(0);{langkah}}}{b}{{transform:translateX({lebar:.1f}px)}}{c}{{transform:translateX({lebar:.1f}px);{langkah}}}{d}{{transform:translateX(0)}}")
        # Tanpa animasi, hanya kalimat pertama yang terlihat.
        isi.append(f'<text class="ketik mono" style="animation-name:k{i}" x="40" y="92" font-size="{JUDUL}" font-weight="700" textLength="{lebar:.1f}" opacity="{int(i == 0)}" fill="{warna}">{escape(kalimat)}</text>')
    css.append(f"@keyframes kursor{{0%,100%{{transform:translateX(0)}}{''.join(kursor)}}}")
    isi.append(f'<g class="kursor"><rect x="43" y="75" width="10" height="21" fill="{warna_kursor}"/></g>')
    return "\n".join(css), "".join(isi)


def gambar_kapal(profil, muatan, tema):
    t = TEMA[tema]
    tingkat = max(1, -(-len(muatan) // KOLOM))
    dek = 164 + max(tingkat, 2) * (KOTAK_T + JARAK)
    tinggi = dek + 125

    kotak = []
    for i, r in enumerate(muatan):
        x = 84 + (i % KOLOM) * (KOTAK_L + JARAK)
        y = dek - (i // KOLOM + 1) * (KOTAK_T + JARAK) + JARAK - 1
        kotak.append(gambar_container(r, x, y, i == len(muatan) - 1))

    if tema == "malam":
        titik = [(430, 50), (300, 160), (500, 165), (560, 36), (640, 92), (700, 40), (735, 150), (868, 130), (520, 118)]
        langit = "".join(f'<circle class="bintang" style="animation-delay:{i * .4:.1f}s" cx="{x}" cy="{y * .85:.0f}" r="1.8" fill="#fff"/>' for i, (x, y) in enumerate(titik))
        langit += f'<circle cx="810" cy="72" r="32" fill="{t["benda"]}"/><circle cx="800" cy="64" r="6" fill="#000" opacity=".08"/><circle cx="820" cy="82" r="8" fill="#000" opacity=".08"/>'
    else:
        langit = f'<circle cx="810" cy="72" r="34" fill="{t["benda"]}"/>'
        langit += '<g class="awan" fill="#fff" opacity=".85"><path d="M560 82a16 16 0 0 1 16-16a22 22 0 0 1 42-4a18 18 0 0 1 24 20z"/><path d="M690 136a12 12 0 0 1 12-12a17 17 0 0 1 32-3a14 14 0 0 1 18 15z"/></g>'

    nama_asli = profil.get("name") or USERNAME
    nama = escape(nama_asli)
    css_ketikan, ketikan = gambar_ketikan(t["lambung"] if tema == "siang" else t["benda"], t["teks"])
    bio = escape(profil.get("bio") or "")
    lokasi = escape(profil.get("location") or "")

    kabin = f'''<g>
<path d="M800 {dek - 118}v-34M790 {dek - 142}h20" stroke="{t["tiang"]}" stroke-width="3"/>
<rect x="742" y="{dek - 118}" width="88" height="118" rx="4" fill="{t["kabin"]}"/>
<rect x="734" y="{dek - 118}" width="104" height="10" rx="3" fill="{t["lambung"]}"/>
<g fill="{t["jendela"]}"><rect x="752" y="{dek - 98}" width="68" height="20" rx="2"/>
<circle cx="762" cy="{dek - 54}" r="7"/><circle cx="786" cy="{dek - 54}" r="7"/><circle cx="810" cy="{dek - 54}" r="7"/></g></g>'''
    lambung = f'''<path d="M36 {dek}H858L826 {dek + 82}H84Q50 {dek + 60} 36 {dek}Z" fill="{t["lambung"]}"/>
<path d="M41 {dek + 14}H852" stroke="{t["garis"]}" stroke-width="4"/>
<text x="110" y="{dek + 42}" class="kapal mono" fill="{t["garis"]}">$ docker compose up</text>'''

    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LEBAR} {tinggi}" width="{LEBAR}" height="{tinggi}" role="img" aria-label="{nama}, {escape(KETIKAN[0])}: kapal kargo bermuatan {escape(", ".join(m[0] for m in muatan))}">
<style>
{HURUF}
.nama{{font-size:15px;font-weight:700;text-anchor:middle}}
.kapal{{font-size:16px;font-weight:700}}
.kursor{{opacity:0}}
.tali{{fill:none;stroke:{t["tiang"]};stroke-width:2;opacity:0}}
@media (prefers-reduced-motion:no-preference){{
.apung{{animation:apung 6s ease-in-out infinite;transform-origin:450px {dek}px}}
.turun{{animation:turun 3s cubic-bezier(.3,.7,.3,1) .4s backwards}}
.tali{{animation:tali 4s .4s backwards}}
.o1{{animation:geser 9s linear infinite}}
.o2{{animation:geser 6s linear infinite reverse}}
.o3{{animation:geser 4.5s linear infinite}}
.bintang{{animation:kedip 3.6s ease-in-out infinite}}
.awan{{animation:awan 24s ease-in-out infinite alternate}}
.huruf{{animation:muncul .5s ease-out backwards,ombak-huruf 5s ease-in-out infinite}}
.ketik{{animation-duration:{len(KETIKAN) * 5}s;animation-iteration-count:infinite;animation-timing-function:linear}}
.kursor{{opacity:1;animation:kursor {len(KETIKAN) * 5}s linear infinite}}
.kursor rect{{animation:kursor-kedip 1s step-end infinite}}
}}
@keyframes apung{{0%,100%{{transform:translateY(0) rotate(-.4deg)}}50%{{transform:translateY(5px) rotate(.4deg)}}}}
@keyframes turun{{from{{transform:translateY(-{dek}px)}}}}
@keyframes tali{{0%,75%{{opacity:1}}100%{{opacity:0}}}}
@keyframes geser{{to{{transform:translateX(120px)}}}}
@keyframes kedip{{50%{{opacity:.25}}}}
@keyframes muncul{{from{{opacity:0}}}}
@keyframes ombak-huruf{{0%,24%,100%{{transform:translateY(0)}}12%{{transform:translateY(-9px)}}}}
{css_ketikan}
@keyframes kursor-kedip{{50%{{opacity:0}}}}
@keyframes awan{{to{{transform:translateX(-50px)}}}}
</style>
<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{t["langit"][0]}"/><stop offset="1" stop-color="{t["langit"][1]}"/></linearGradient>
<clipPath id="k"><rect width="{LEBAR}" height="{tinggi}" rx="14"/></clipPath></defs>
<g clip-path="url(#k)"><rect width="{LEBAR}" height="{tinggi}" fill="url(#g)"/>
{langit}
{gambar_nama(nama_asli, t["teks"])}
{ketikan}
<text x="40" y="120" font-size="{TEKS}" fill="{t["teks2"]}">{bio}</text>
<text x="40" y="142" font-size="{KECIL}" fill="{t["teks2"]}">{lokasi}</text>
{ombak(dek + 52, 14, t["laut"][0], "o1", tinggi)}
<g class="apung">{lambung}{kabin}{"".join(kotak)}</g>
{ombak(dek + 72, 16, t["laut"][1], "o2", tinggi)}
{ombak(dek + 96, 14, t["laut"][2], "o3", tinggi)}
</g></svg>
'''


def gambar_grafik(bulan, tema):
    """Satu tumpukan peti per bulan: makin tinggi, makin banyak kontribusi."""
    t = TEMA[tema]
    total = sum(n for _, n in bulan)
    terbanyak = max(n for _, n in bulan)
    puncak = max(i for i, (_, n) in enumerate(bulan) if n == terbanyak)
    nama_bulan = [BULAN[int(b[5:]) - 1] for b, _ in bulan]
    judul = f"Paling rajin ngoding di bulan {nama_bulan[puncak]}" if total else "Belum ada kontribusi"
    tinggi, dasar, maks_tinggi = 344, 260, 142
    petak, lebar = (LEBAR - 80) / len(bulan), 50

    # Isi satu peti dibulatkan ke angka enak supaya tumpukan paling tinggi 8 peti.
    satuan = next(s * 10**p for p in range(9) for s in (1, 2, 5) if s * 10**p * 8 >= terbanyak)
    per_peti = maks_tinggi / max(terbanyak / satuan, 4)

    isi = []
    for i, (_, n) in enumerate(bulan):
        tengah = 40 + petak * (i + .5)
        x = tengah - lebar / 2
        warna = t["puncak"] if i == puncak and total else t["batang"]
        peti, sisa, y = [], n, dasar
        while sisa > 0:
            h = per_peti * min(sisa, satuan) / satuan  # peti teratas boleh tidak penuh
            y -= h
            garis = "".join(f"M{x + g:.1f} {y + 3:.1f}V{y + h - 4:.1f}" for g in range(10, lebar, 10)) if h > 9 else ""
            peti.append(f'<g class="peti" style="animation-delay:{i * .12 + len(peti) * .1:.2f}s"><rect x="{x:.1f}" y="{y:.1f}" width="{lebar}" height="{max(h - 2, 1):.1f}" rx="2" fill="{warna}"/><path d="{garis}" stroke="#000" stroke-opacity=".14" stroke-width="2"/></g>')
            sisa -= satuan
        tebal = i == puncak and total
        angka = f'<text x="{tengah:.1f}" y="{y - 9:.1f}" class="t angka" style="animation-delay:{i * .12 + len(peti) * .1 + .4:.2f}s" font-size="{JUDUL if tebal else TEKS}" font-weight="700" fill="{t["teks"]}" fill-opacity="{1 if n else .55}">{n}</text>'
        isi.append(f'<g class="tumpuk" style="animation-delay:{2.5 + i * .14:.2f}s">{"".join(peti)}{angka}</g>')
        isi.append(f'<text x="{tengah:.1f}" y="{dasar + 21}" class="t" font-size="{KECIL}" font-weight="{700 if tebal else 400}" fill="{t["teks"]}">{nama_bulan[i][:3]}</text>')
        if i == len(bulan) - 1:
            isi.append(f'<text x="{tengah:.1f}" y="{dasar + 36}" class="t" font-size="12" fill="{t["teks2"]}">bulan ini</text>')

    rincian = ", ".join(f"{b} {n}" for b, (_, n) in zip(nama_bulan, bulan))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LEBAR} {tinggi}" width="{LEBAR}" height="{tinggi}" role="img" aria-label="{judul}. {total} kontribusi dalam 12 bulan terakhir: {rincian}">
<style>
{HURUF}
.t{{text-anchor:middle}}
.kapal{{transform:translate(780px,{tinggi - 34}px)}}
@media (prefers-reduced-motion:no-preference){{
.peti{{animation:jatuh .6s cubic-bezier(.3,.7,.3,1) backwards}}
.angka{{animation:nongol .4s ease-out backwards}}
.tumpuk{{animation:lompat 6s ease-in-out infinite}}
.kapal{{animation:layar 26s linear infinite}}
.o1{{animation:geser 9s linear infinite}}
.o2{{animation:geser 6s linear infinite reverse}}
}}
@keyframes jatuh{{from{{opacity:0;transform:translateY(-120px)}}}}
@keyframes nongol{{from{{opacity:0}}}}
@keyframes lompat{{0%,14%,100%{{transform:translateY(0)}}7%{{transform:translateY(-8px)}}}}
@keyframes layar{{from{{transform:translate(-50px,{tinggi - 34}px)}}to{{transform:translate({LEBAR + 50}px,{tinggi - 34}px)}}}}
@keyframes geser{{to{{transform:translateX(120px)}}}}
</style>
<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{t["langit"][0]}"/><stop offset="1" stop-color="{t["langit"][1]}"/></linearGradient>
<clipPath id="k"><rect width="{LEBAR}" height="{tinggi}" rx="14"/></clipPath></defs>
<g clip-path="url(#k)"><rect width="{LEBAR}" height="{tinggi}" fill="url(#g)"/>
<text x="40" y="42" font-size="{JUDUL}" font-weight="700" fill="{t["teks"]}">{judul}</text>
<text x="40" y="67" font-size="{TEKS}" fill="{t["teks2"]}">{total} kontribusi di GitHub dalam 12 bulan. Makin tinggi, makin sering ngoding.</text>
<path d="M40 {dasar + 1}H{LEBAR - 40}" stroke="{t["teks"]}" stroke-width="3"/>
{"".join(isi)}
{ombak(tinggi - 28, 10, t["laut"][0], "o1", tinggi)}
<g class="kapal"><path d="M-23 2H25L18 13H-17Z" fill="{t["lambung"]}" stroke="{t["garis"]}" stroke-width="1.5"/>
<rect x="-18" y="-6" width="9" height="7" fill="#F28C38"/><rect x="-8" y="-6" width="9" height="7" fill="#1D8FE0"/><rect x="-13" y="-14" width="9" height="7" fill="#2FA374"/>
<path d="M6 1V-15H16V1Z" fill="{t["kabin"]}" stroke="{t["tiang"]}"/><rect x="9" y="-12" width="7" height="4" fill="{t["jendela"]}"/></g>
{ombak(tinggi - 17, 10, t["laut"][2], "o2", tinggi)}
</g></svg>
'''


def waktu_lalu(tanggal):
    wib = timezone(timedelta(hours=7))
    hari = (datetime.now(wib).date() - tanggal.astimezone(wib).date()).days
    if hari <= 0:
        return "hari ini"
    if hari == 1:
        return "kemarin"
    if hari < 30:
        return f"{hari} hari lalu"
    return f"{hari // 30} bulan lalu" if hari < 365 else f"{hari // 365} tahun lalu"


def susun_project(repo):
    """Project yang punya penjelasan, diurutkan dari yang terakhir kukerjakan sendiri."""
    hasil = []
    for r in repo:
        nama = r["name"]
        if nama == USERNAME or r["archived"] or r["private"] or not (nama in PROJECT or r["description"]):
            continue
        # Pakai commit milik sendiri, supaya kerjaan teman di project tim tidak ikut dihitung.
        commit = ambil(f"{r['url']}/commits?author={USERNAME}&per_page=1") if r["size"] else []
        tanggal = datetime.fromisoformat(commit[0]["commit"]["author"]["date"].replace("Z", "+00:00")) if commit else None
        teks, alat = PROJECT.get(nama, (r["description"], None))
        demo = r["homepage"] or ""
        hasil.append({
            "nama": nama, "url": r["html_url"], "teks": teks, "alat": alat, "tanggal": tanggal,
            "bahasa": r["language"], "url_bahasa": r["languages_url"],
            "demo": demo if demo.startswith(("https://", "http://")) else "",
        })
    lama = datetime.min.replace(tzinfo=timezone.utc)
    hasil = sorted(hasil, key=lambda h: h["tanggal"] or lama, reverse=True)[:MAKS_PROJECT]
    for h in hasil:
        h["alat"] = h["alat"] or list(ambil(h["url_bahasa"]))[:3]
    return hasil


def selebar_penuh(urutan, banyak):
    """Kartu terakhir melebar penuh kalau jumlahnya ganjil, supaya tetap rata kanan kiri."""
    return banyak % 2 == 1 and urutan == banyak - 1


def gambar_project(h, urutan, banyak, tema):
    """Satu peti kargo untuk satu project. Dua kartu sebaris, dengan celah 10 di tengahnya."""
    t = TEMA[tema]
    penuh = selebar_penuh(urutan, banyak)
    bidang = LEBAR if penuh else LEBAR // 2
    lebar, tinggi = (bidang if penuh else bidang - 5), 188
    geser = -5 if urutan % 2 and not penuh else 0
    warna = {nama: (latar, tulisan) for nama, latar, tulisan in [*STACK, DIPELAJARI]}
    latar, tulisan = next((warna[a] for a in [*h["alat"], h["bahasa"]] if a in warna), WARNA_OTOMATIS[urutan % len(WARNA_OTOMATIS)][:2])
    nama = h["nama"] if len(h["nama"]) <= 29 else h["nama"][:28] + "…"
    baris = textwrap.wrap(h["teks"], 104 if penuh else 48, max_lines=2, placeholder="…")
    teks = "".join(f'<text x="20" y="{76 + i * 23}" font-size="{TEKS}" fill="{t["teks"]}">{escape(b)}</text>' for i, b in enumerate(baris))
    label, x = "", 20
    for alat in h["alat"]:
        w = len(alat) * 7.6 + 20
        if x + w > lebar - 16:
            break
        label += f'<rect x="{x:.1f}" y="116" width="{w:.1f}" height="25" rx="5" fill="{t["teks"]}" opacity=".13"/><text x="{x + w / 2:.1f}" y="133" font-size="{KECIL}" text-anchor="middle" fill="{t["teks"]}">{escape(alat)}</text>'
        x += w + 8
    kaki = f"Dikerjakan {waktu_lalu(h['tanggal'])}" if h["tanggal"] else "Lihat project"
    aktif = h["tanggal"] and datetime.now(timezone.utc) - h["tanggal"] < timedelta(days=30)
    titik = "#2FA374" if aktif else t["teks2"]
    garis = "".join(f'<rect x="{i}" y="6" width="3" height="36" fill="#000" opacity=".08"/>' for i in range(14, lebar, 18))
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="{geser} 0 {bidang} {tinggi + 8}" width="{bidang}" height="{tinggi + 8}" role="img" aria-label="{escape(h["nama"])}: {escape(h["teks"])}">
<style>
{HURUF}
.kilau{{opacity:0}}
@media (prefers-reduced-motion:no-preference){{
.kilau{{opacity:.28;animation:kilau 6s ease-in-out {urutan * .5:.1f}s infinite backwards}}
.denyut{{animation:denyut 2s ease-out infinite;transform-box:fill-box;transform-origin:center}}
.panah{{animation:panah 1.6s ease-in-out infinite}}
}}
@keyframes kilau{{0%{{transform:translateX(-120px)}}35%,100%{{transform:translateX({lebar + 60}px)}}}}
@keyframes denyut{{from{{opacity:.7}}to{{opacity:0;transform:scale(2.6)}}}}
@keyframes panah{{50%{{transform:translateX(5px)}}}}
</style>
<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{t["langit"][0]}"/><stop offset="1" stop-color="{t["langit"][1]}"/></linearGradient>
<clipPath id="k"><rect width="{lebar}" height="{tinggi}" rx="12"/></clipPath><clipPath id="p"><rect width="{lebar}" height="48"/></clipPath></defs>
<g clip-path="url(#k)"><rect width="{lebar}" height="{tinggi}" fill="url(#g)"/>
<g clip-path="url(#p)"><rect width="{lebar}" height="48" fill="{latar}"/>{garis}
<path d="M0 2H{lebar}M0 46H{lebar}" stroke="#000" stroke-opacity=".25" stroke-width="4"/>
<path class="kilau" d="M20 0H60L30 58H-10Z" fill="#fff"/></g>
<text x="20" y="31" class="mono" font-size="18" font-weight="700" fill="{tulisan}">{escape(nama)}</text>
{teks}{label}
{f'<circle class="denyut" cx="27" cy="165" r="5" fill="{titik}"/>' if aktif else ""}<circle cx="27" cy="165" r="5" fill="{titik}"/>
<text x="42" y="170" font-size="{KECIL}" fill="{t["teks2"]}">{kaki}</text>
<path class="panah" d="M{lebar - 42} 165h18m-7-7l7 7l-7 7" fill="none" stroke="{t["teks"]}" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/>
</g></svg>
'''


def gambar_ajakan(tema):
    """Spanduk ajakan dengan tombol. Tautannya diatur di README."""
    t = TEMA[tema]
    judul, keterangan, tombol = (escape(a) for a in AJAKAN)
    tinggi = 108
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {LEBAR} {tinggi}" width="{LEBAR}" height="{tinggi}" role="img" aria-label="{judul}. {keterangan} {tombol}">
<style>
{HURUF}
@media (prefers-reduced-motion:no-preference){{
.tombol{{animation:tombol 1.8s ease-in-out infinite;transform-box:fill-box;transform-origin:center}}
.panah{{animation:panah 1.8s ease-in-out infinite}}
.denyut{{animation:denyut 2s ease-out infinite;transform-box:fill-box;transform-origin:center}}
.o1{{animation:geser 9s linear infinite}}
.o2{{animation:geser 6s linear infinite reverse}}
}}
@keyframes tombol{{50%{{transform:scale(1.05)}}}}
@keyframes panah{{50%{{transform:translateX(6px)}}}}
@keyframes denyut{{from{{opacity:.7}}to{{opacity:0;transform:scale(2.8)}}}}
@keyframes geser{{to{{transform:translateX(120px)}}}}
</style>
<defs><linearGradient id="g" x2="0" y2="1"><stop stop-color="{t["langit"][0]}"/><stop offset="1" stop-color="{t["langit"][1]}"/></linearGradient>
<clipPath id="k"><rect width="{LEBAR}" height="{tinggi}" rx="14"/></clipPath></defs>
<g clip-path="url(#k)"><rect width="{LEBAR}" height="{tinggi}" fill="url(#g)"/>
{ombak(tinggi - 14, 6, t["laut"][0], "o1", tinggi)}
{ombak(tinggi - 8, 6, t["laut"][2], "o2", tinggi)}
<circle class="denyut" cx="46" cy="34" r="6" fill="#2FA374"/><circle cx="46" cy="34" r="6" fill="#2FA374"/>
<text x="64" y="41" font-size="{JUDUL}" font-weight="700" fill="{t["teks"]}">{judul}</text>
<text x="64" y="66" font-size="{TEKS}" fill="{t["teks2"]}">{keterangan}</text>
<g class="tombol"><rect x="708" y="25" width="152" height="44" rx="8" fill="{t["lambung"]}"/>
<text x="726" y="53" font-size="{TEKS}" font-weight="700" fill="#fff">{tombol}</text>
<path class="panah" d="M822 47h18m-7-7l7 7l-7 7" fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></g>
</g></svg>
'''


def nama_berkas(nama):
    return "project-" + nama.lower()


def tulis_readme(project):
    """Isi ulang bagian di antara penanda PROJECT di README. Bagian lain tidak disentuh."""
    berkas = AKAR / "README.md"
    readme = berkas.read_text(encoding="utf-8")
    kartu = []
    for i, h in enumerate(project):
        dasar = "assets/" + nama_berkas(h["nama"])
        alt = escape(f"{h['nama']}: {h['teks']}")
        kartu.append(
            f'<a href="{escape(h["url"])}"><picture><source media="(prefers-color-scheme: dark)" srcset="{dasar}-malam.svg">'
            f'<img src="{dasar}-siang.svg" alt="{alt}" width="{100 if selebar_penuh(i, len(project)) else 50}%"></picture></a>'
        )
    isi = "".join(kartu)  # tanpa spasi, supaya dua kartu pas satu baris
    demo = [f'<a href="{escape(h["demo"])}">{escape(h["nama"])}</a>' for h in project if h["demo"]]
    if demo:
        isi += "\n\n▶️ Bisa langsung dicoba: " + ", ".join(demo)
    pola = r"(<!-- PROJECT:MULAI[^>]*-->\n).*?(<!-- PROJECT:SELESAI -->)"
    baru = re.sub(pola, lambda m: m[1] + isi + "\n" + m[2], readme, flags=re.S)
    berkas.write_text(baru, encoding="utf-8", newline="\n")


def main():
    profil = ambil(f"https://api.github.com/users/{USERNAME}")
    repo = ambil_repo()
    muatan = susun_muatan(repo)
    project = susun_project(repo)
    bulan = ambil_kontribusi()

    gambar = {}
    for tema in TEMA:
        gambar[f"kapal-{tema}.svg"] = gambar_kapal(profil, muatan, tema)
        gambar[f"grafik-{tema}.svg"] = gambar_grafik(bulan, tema)
        gambar[f"ajakan-{tema}.svg"] = gambar_ajakan(tema)
        for i, h in enumerate(project):
            gambar[f"{nama_berkas(h['nama'])}-{tema}.svg"] = gambar_project(h, i, len(project), tema)

    (AKAR / "assets").mkdir(exist_ok=True)
    for nama, isi in gambar.items():
        (AKAR / "assets" / nama).write_text(isi, encoding="utf-8", newline="\n")
    for lama in (AKAR / "assets").glob("project-*.svg"):
        if lama.name not in gambar:
            lama.unlink()
    tulis_readme(project)
    print(f"Selesai: {len(muatan)} container, {len(project)} project, {sum(n for _, n in bulan)} kontribusi.")


if __name__ == "__main__":
    main()
