"""Modul ui: antarmuka grafis (GUI) Tkinter bergaya web modern, minimalis putih-biru."""
import time
import tkinter as tk
from tkinter import ttk, messagebox

from .models import Wisata
from .services import ALGORITMA
from .validasi import KATEGORI_VALID

# ---------------------------------------------------------------------------
# Konstanta tampilan: palet putih + biru dan font
# ---------------------------------------------------------------------------
FONT = "Segoe UI"  # bila tidak ada, Tk otomatis memakai font sistem
C = {
    "bg": "#f8fafc",        # latar halaman (putih kebiruan)
    "putih": "#ffffff",
    "biru": "#2563eb",      # warna utama
    "biru_gelap": "#1d4ed8",
    "biru_muda": "#eff6ff", # latar hero / hover
    "biru_pilih": "#dbeafe",# baris terpilih
    "teks": "#0f172a",
    "abu": "#64748b",
    "garis": "#e2e8f0",
}
# Batang grafik: gradasi biru per kategori
WARNA_KATEGORI = {"Alam": "#1d4ed8", "Budaya": "#2563eb", "Bahari": "#3b82f6",
                  "Kuliner": "#60a5fa", "Buatan": "#93c5fd"}

# Judul kolom yang tampil di tabel
JUDUL = {"id": "ID", "nama": "Nama Wisata", "kategori": "Kategori", "lokasi": "Lokasi",
         "harga_tiket": "Harga Tiket", "rating": "Rating", "jam_buka": "Jam Buka"}


def rupiah(angka):
    """Memformat angka menjadi teks Rupiah, contoh 50000 -> 'Rp 50.000'."""
    return "Rp " + f"{angka:,}".replace(",", ".")


def kartu(induk, **opsi):
    """Membuat kartu putih datar dengan garis tepi tipis; mengembalikan (kartu, isi).

    Isi adalah frame ber-padding tempat widget diletakkan.
    """
    luar = tk.Frame(induk, bg=C["putih"], highlightthickness=1,
                    highlightbackground=C["garis"], highlightcolor=C["garis"])
    isi = ttk.Frame(luar, style="Putih.TFrame", padding=opsi.get("padding", (18, 14)))
    isi.pack(fill="both", expand=True)
    return luar, isi


def terapkan_gaya(root):
    """Mengatur tema ttk bergaya flat: warna, font, tombol, tabel, input."""
    root.configure(bg=C["bg"])
    s = ttk.Style(root)
    s.theme_use("clam")  # tema dasar yang mendukung kustomisasi warna penuh

    s.configure(".", font=(FONT, 10), background=C["bg"], foreground=C["teks"])
    s.configure("TFrame", background=C["bg"])
    s.configure("Putih.TFrame", background=C["putih"])
    s.configure("TLabel", background=C["bg"])
    s.configure("Putih.TLabel", background=C["putih"])
    s.configure("Caption.TLabel", background=C["putih"], foreground=C["abu"], font=(FONT, 9))
    s.configure("Judul.TLabel", background=C["putih"], foreground=C["teks"], font=(FONT, 11, "bold"))
    s.configure("Angka.TLabel", background=C["putih"], foreground=C["biru"], font=(FONT, 20, "bold"))

    # Tombol: Primer (biru solid) dan Ghost (putih, tepi tipis)
    s.configure("Primer.TButton", background=C["biru"], foreground="white", font=(FONT, 10, "bold"),
                padding=(16, 8), borderwidth=1, bordercolor=C["biru"], lightcolor=C["biru"],
                darkcolor=C["biru"], focuscolor=C["biru"], relief="flat")
    s.map("Primer.TButton", background=[("active", C["biru_gelap"])],
          bordercolor=[("active", C["biru_gelap"])])
    s.configure("Ghost.TButton", background=C["putih"], foreground=C["biru"], font=(FONT, 10, "bold"),
                padding=(16, 8), borderwidth=1, bordercolor=C["garis"], lightcolor=C["putih"],
                darkcolor=C["putih"], focuscolor=C["putih"], relief="flat")
    s.map("Ghost.TButton", background=[("active", C["biru_muda"])],
          bordercolor=[("active", C["biru"])])

    # Input: tepi tipis, berubah biru saat fokus
    for gaya in ("TEntry", "TCombobox"):
        s.configure(gaya, padding=7, fieldbackground="white", foreground=C["teks"],
                    bordercolor=C["garis"], lightcolor=C["garis"], darkcolor=C["garis"],
                    insertcolor=C["teks"], arrowcolor=C["abu"], relief="flat")
        s.map(gaya, bordercolor=[("focus", C["biru"])], lightcolor=[("focus", C["biru"])],
              darkcolor=[("focus", C["biru"])])
    s.map("TCombobox", fieldbackground=[("readonly", "white")],
          selectbackground=[("readonly", "white")], selectforeground=[("readonly", C["teks"])])
    # Daftar dropdown combobox
    root.option_add("*TCombobox*Listbox.background", "white")
    root.option_add("*TCombobox*Listbox.foreground", C["teks"])
    root.option_add("*TCombobox*Listbox.selectBackground", C["biru"])
    root.option_add("*TCombobox*Listbox.selectForeground", "white")

    # Tabel: bersih tanpa garis tepi
    s.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
    s.configure("Treeview", rowheight=36, font=(FONT, 10), background="white",
                fieldbackground="white", foreground=C["teks"], borderwidth=0)
    s.configure("Treeview.Heading", background=C["putih"], foreground=C["abu"],
                font=(FONT, 9, "bold"), padding=(10, 10), relief="flat", borderwidth=1,
                bordercolor=C["garis"], lightcolor=C["putih"], darkcolor=C["putih"])
    s.map("Treeview.Heading", background=[("active", C["biru_muda"])],
          foreground=[("active", C["biru"])])
    s.map("Treeview", background=[("selected", C["biru_pilih"])],
          foreground=[("selected", C["biru_gelap"])])

    # Scrollbar tipis
    s.configure("Vertical.TScrollbar", background="#cbd5e1", troughcolor="white",
                bordercolor="white", lightcolor="white", darkcolor="white",
                arrowcolor="white", relief="flat")
    s.map("Vertical.TScrollbar", background=[("active", C["abu"])])


class FormWisata(tk.Toplevel):
    """Jendela dialog tambah / ubah data wisata."""

    def __init__(self, master, judul, id_awal, wisata=None, on_simpan=None):
        super().__init__(master)
        self.title(judul)
        self.configure(bg=C["putih"])
        self.resizable(False, False)
        self.on_simpan = on_simpan
        self.var = {f: tk.StringVar() for f in Wisata.FIELDS}
        awal = wisata.to_dict() if wisata else {"id": id_awal, "kategori": "Alam", "jam_buka": "08:00-17:00"}
        for k, v in awal.items():
            self.var[k].set(v)

        isi = ttk.Frame(self, style="Putih.TFrame", padding=26)
        isi.pack()
        ttk.Label(isi, text=judul, style="Judul.TLabel", font=(FONT, 15, "bold")).grid(
            row=0, column=0, columnspan=2, sticky="w")
        ttk.Label(isi, text="Lengkapi data destinasi di bawah ini.", style="Caption.TLabel").grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(0, 14))
        for baris, f in enumerate(Wisata.FIELDS, start=2):
            ttk.Label(isi, text=JUDUL[f], style="Caption.TLabel").grid(row=baris, column=0, pady=6, sticky="w")
            if f == "kategori":
                w = ttk.Combobox(isi, textvariable=self.var[f], values=KATEGORI_VALID,
                                 state="readonly", width=30)
            else:
                w = ttk.Entry(isi, textvariable=self.var[f], width=32,
                              state="readonly" if f == "id" else "normal")
            w.grid(row=baris, column=1, padx=(18, 0), pady=6)
        ttk.Button(isi, text="Simpan", style="Primer.TButton", command=self._simpan).grid(
            row=len(Wisata.FIELDS) + 2, column=0, columnspan=2, pady=(18, 0), sticky="ew")
        self.grab_set()  # modal

    def _simpan(self):
        """Mengirim data ke callback; error validasi ditampilkan sebagai pesan."""
        try:
            self.on_simpan({f: v.get() for f, v in self.var.items()})
            self.destroy()
        except ValueError as e:
            messagebox.showerror("Input tidak valid", str(e), parent=self)


class AplikasiWisata:
    """Jendela utama bergaya website: navbar, hero+pencarian, statistik, tabel, grafik."""

    def __init__(self, root, service, storage):
        self.root, self.service, self.storage = root, service, storage
        self.tampil = list(service.data)       # data yang sedang tampil di tabel
        self.urut_naik = True
        root.title("Sistem Informasi Wisata")
        root.geometry("1200x800")
        root.minsize(1100, 700)
        terapkan_gaya(root)

        self.status = tk.StringVar()
        self._buat_menu()
        # Status bar dipasang lebih dulu di bawah agar selalu terlihat
        tk.Label(root, textvariable=self.status, bg=C["putih"], fg=C["abu"], anchor="w",
                 padx=24, pady=6, font=(FONT, 9)).pack(fill="x", side="bottom")
        tk.Frame(root, bg=C["garis"], height=1).pack(fill="x", side="bottom")

        self._buat_navbar()
        self._buat_hero()
        isi = ttk.Frame(root, padding=(24, 18))
        isi.pack(fill="both", expand=True)
        baris_stat = ttk.Frame(isi)
        baris_stat.pack(fill="x")
        baris_filter = ttk.Frame(isi)
        baris_filter.pack(fill="x", pady=14)
        baris_data = ttk.Frame(isi)
        baris_data.pack(fill="both", expand=True)
        self._buat_statistik(baris_stat)
        self._buat_toolbar(baris_filter)
        self._buat_tabel(baris_data)
        self._buat_grafik(baris_data)

        self.refresh()
        if storage.peringatan:
            self.status.set(storage.peringatan[0])

    # ---------- Pembentukan komponen ----------
    def _buat_menu(self):
        """Menu bar: File, Data, Bantuan."""
        bar = tk.Menu(self.root)
        m_file = tk.Menu(bar, tearoff=0)
        m_file.add_command(label="Simpan", command=self.simpan)
        m_file.add_separator()
        m_file.add_command(label="Keluar", command=self.root.destroy)
        m_data = tk.Menu(bar, tearoff=0)
        m_data.add_command(label="Tambah", command=self.tambah)
        m_data.add_command(label="Ubah", command=self.ubah)
        m_data.add_command(label="Hapus", command=self.hapus)
        m_bantu = tk.Menu(bar, tearoff=0)
        m_bantu.add_command(label="Tentang", command=lambda: messagebox.showinfo(
            "Tentang", "Sistem Informasi Wisata\nTugas UAS Pemrograman Python"))
        bar.add_cascade(label="File", menu=m_file)
        bar.add_cascade(label="Data", menu=m_data)
        bar.add_cascade(label="Bantuan", menu=m_bantu)
        self.root.config(menu=bar)

    def _buat_navbar(self):
        """Navbar putih: logo di kiri, tombol Simpan & Tambah Data di kanan."""
        nav = tk.Frame(self.root, bg=C["putih"])
        nav.pack(fill="x")
        dalam = tk.Frame(nav, bg=C["putih"])
        dalam.pack(fill="x", padx=24, pady=12)
        tk.Label(dalam, text="Wisata", bg=C["putih"], fg=C["biru"], font=(FONT, 17, "bold")).pack(side="left")
        tk.Label(dalam, text="Indonesia", bg=C["putih"], fg=C["teks"], font=(FONT, 17)).pack(side="left", padx=(4, 0))
        ttk.Button(dalam, text="+ Tambah Data", style="Primer.TButton", command=self.tambah).pack(side="right")
        ttk.Button(dalam, text="Simpan", style="Ghost.TButton", command=self.simpan).pack(side="right", padx=10)
        tk.Frame(self.root, bg=C["garis"], height=1).pack(fill="x")

    def _buat_hero(self):
        """Bagian hero berlatar biru muda: judul besar + kolom pencarian."""
        hero = tk.Frame(self.root, bg=C["biru_muda"])
        hero.pack(fill="x")
        dalam = tk.Frame(hero, bg=C["biru_muda"])
        dalam.pack(fill="x", padx=24, pady=(22, 24))
        tk.Label(dalam, text="Temukan destinasi wisata Indonesia", bg=C["biru_muda"],
                 fg=C["teks"], font=(FONT, 22, "bold"), anchor="w").pack(fill="x")
        tk.Label(dalam, text="Cari, urutkan, dan kelola data wisata dalam satu tempat.",
                 bg=C["biru_muda"], fg=C["abu"], font=(FONT, 11), anchor="w").pack(fill="x", pady=(2, 14))

        # Baris pencarian: [ kata kunci ........ ] [ kolom ] [Cari] [Reset]
        baris = tk.Frame(dalam, bg=C["biru_muda"])
        baris.pack(fill="x")
        baris.columnconfigure(0, weight=1)
        self.kata = tk.StringVar()
        self.field = tk.StringVar(value="semua")
        e = ttk.Entry(baris, textvariable=self.kata, font=(FONT, 11))
        e.grid(row=0, column=0, sticky="ew", ipady=4)
        e.bind("<Return>", lambda _e: self.cari())
        ttk.Combobox(baris, textvariable=self.field, width=11, state="readonly", font=(FONT, 10),
                     values=["semua", "id", "nama", "kategori", "lokasi"]).grid(
            row=0, column=1, padx=10, ipady=4)
        ttk.Button(baris, text="Cari", style="Primer.TButton", command=self.cari).grid(row=0, column=2)
        ttk.Button(baris, text="Reset", style="Ghost.TButton", command=self.reset).grid(row=0, column=3, padx=(10, 0))

    def _buat_statistik(self, induk):
        """Empat kartu ringkasan berlebar sama (jumlah, rating, total tiket, gratis)."""
        self.stat = {}
        daftar = [("jumlah", "Destinasi Tampil"), ("rating", "Rata-rata Rating"),
                  ("total", "Total Harga Tiket"), ("gratis", "Wisata Gratis")]
        for i, (kunci, judul) in enumerate(daftar):
            luar, isi = kartu(induk)
            luar.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 14, 0))
            induk.columnconfigure(i, weight=1, uniform="stat")
            self.stat[kunci] = tk.StringVar(value="-")
            ttk.Label(isi, text=judul, style="Caption.TLabel").pack(anchor="w")
            ttk.Label(isi, textvariable=self.stat[kunci], style="Angka.TLabel").pack(anchor="w", pady=(2, 0))

    def _buat_toolbar(self, induk):
        """Satu kartu berisi filter (kiri) dan pengurutan (kanan); caption di atas tiap isian."""
        luar, isi = kartu(induk, padding=(18, 12))
        luar.pack(fill="x")
        self.harga_max, self.rating_min = tk.StringVar(), tk.StringVar()
        self.kategori = tk.StringVar(value="semua")
        self.kolom = tk.StringVar(value="nama")
        self.arah = tk.StringVar(value="Naik (A-Z)")
        self.algo = tk.StringVar(value="Merge Sort")

        # (kolom grid, caption, jenis widget, opsi)
        definisi = [
            (0, "Kategori", ttk.Combobox, dict(textvariable=self.kategori, state="readonly",
                                                values=["semua"] + list(KATEGORI_VALID))),
            (1, "Harga maks (Rp)", ttk.Entry, dict(textvariable=self.harga_max)),
            (2, "Rating min", ttk.Entry, dict(textvariable=self.rating_min)),
            (5, "Urutkan berdasarkan", ttk.Combobox, dict(textvariable=self.kolom, state="readonly",
                                                          values=list(Wisata.FIELDS))),
            (6, "Arah", ttk.Combobox, dict(textvariable=self.arah, state="readonly",
                                           values=["Naik (A-Z)", "Turun (Z-A)"])),
            (7, "Algoritma", ttk.Combobox, dict(textvariable=self.algo, state="readonly",
                                                values=list(ALGORITMA))),
        ]
        for kol, caption, jenis, opsi in definisi:
            ttk.Label(isi, text=caption, style="Caption.TLabel").grid(row=0, column=kol, sticky="w", padx=6)
            jenis(isi, **opsi).grid(row=1, column=kol, sticky="ew", padx=6, pady=(4, 0))
            isi.columnconfigure(kol, weight=1, uniform="isian")
        ttk.Button(isi, text="Terapkan", style="Primer.TButton", command=self.filter).grid(
            row=1, column=3, padx=6, pady=(4, 0), sticky="ew")
        ttk.Button(isi, text="Urutkan", style="Primer.TButton", command=self.urutkan).grid(
            row=1, column=8, padx=6, pady=(4, 0), sticky="ew")
        # Garis pemisah vertikal antara filter dan pengurutan
        tk.Frame(isi, bg=C["garis"], width=1).grid(row=0, column=4, rowspan=2, sticky="ns", padx=10)
        isi.columnconfigure(3, weight=1, uniform="tombol")
        isi.columnconfigure(8, weight=1, uniform="tombol")

    def _buat_tabel(self, induk):
        """Kartu tabel: judul + tombol Ubah/Hapus di atas, Treeview bersih di bawah."""
        induk.columnconfigure(0, weight=1)
        induk.rowconfigure(0, weight=1)
        luar, isi = kartu(induk)
        luar.grid(row=0, column=0, sticky="nsew")

        kepala = ttk.Frame(isi, style="Putih.TFrame")
        kepala.pack(fill="x", pady=(0, 10))
        ttk.Label(kepala, text="Daftar Destinasi", style="Judul.TLabel").pack(side="left")
        ttk.Button(kepala, text="Hapus", style="Ghost.TButton", command=self.hapus).pack(side="right")
        ttk.Button(kepala, text="Ubah", style="Ghost.TButton", command=self.ubah).pack(side="right", padx=8)

        badan = ttk.Frame(isi, style="Putih.TFrame")
        badan.pack(fill="both", expand=True)
        self.tree = ttk.Treeview(badan, columns=Wisata.FIELDS, show="headings", height=7)
        # (lebar, ikut melebar?, rata)
        spek = {"id": (60, False, "w"), "nama": (200, True, "w"), "kategori": (85, False, "w"),
                "lokasi": (200, True, "w"), "harga_tiket": (110, False, "e"),
                "rating": (65, False, "e"), "jam_buka": (100, False, "w")}
        for f in Wisata.FIELDS:
            lebar, melebar, rata = spek[f]
            # lambda dengan default argument agar tiap header memegang kolomnya sendiri
            self.tree.heading(f, text=JUDUL[f], anchor=rata, command=lambda c=f: self.urut_header(c))
            self.tree.column(f, width=lebar, minwidth=lebar, stretch=melebar, anchor=rata)
        self.tree.tag_configure("ganjil", background=C["bg"])
        self.tree.tag_configure("genap", background="white")
        sb = ttk.Scrollbar(badan, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        sb.pack(side="right", fill="y")

    def _buat_grafik(self, induk):
        """Kartu grafik batang horizontal (jumlah wisata per kategori) di samping tabel."""
        induk.columnconfigure(1, weight=0, minsize=300)
        luar, isi = kartu(induk)
        luar.grid(row=0, column=1, sticky="nsew", padx=(14, 0))
        ttk.Label(isi, text="Destinasi per Kategori", style="Judul.TLabel").pack(anchor="w", pady=(0, 10))
        self.canvas = tk.Canvas(isi, width=260, bg=C["putih"], highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", self._gambar_grafik)  # gambar ulang saat ukuran berubah

    # ---------- Tampilan ----------
    @staticmethod
    def _baris(w):
        """Mengubah objek Wisata menjadi tuple teks terformat untuk satu baris tabel."""
        return (w.id, w.nama, w.kategori, w.lokasi,
                "Gratis" if w.harga_tiket == 0 else rupiah(w.harga_tiket),
                f"{w.rating:.1f}", w.jam_buka)

    def refresh(self, daftar=None):
        """Menampilkan daftar ke tabel, memperbarui kartu, grafik & status."""
        if daftar is not None:
            self.tampil = daftar
        self.tree.delete(*self.tree.get_children())
        for i, w in enumerate(self.tampil):
            self.tree.insert("", "end", values=self._baris(w),
                             tags=("ganjil" if i % 2 else "genap",))
        self._gambar_grafik()
        # Kartu statistik
        self.stat["jumlah"].set(f"{len(self.tampil)} / {len(self.service.data)}")
        self.stat["rating"].set(f"{self.service.rata_rating(self.tampil)} / 5")
        self.stat["total"].set(rupiah(self.service.total_harga(self.tampil)))
        self.stat["gratis"].set(str(sum(1 for w in self.tampil if w.harga_tiket == 0)))
        self.status.set(f"Menampilkan {len(self.tampil)} dari {len(self.service.data)} data")

    def _gambar_grafik(self, _event=None):
        """Menggambar grafik batang horizontal biru pada Canvas."""
        c = self.canvas
        c.delete("all")
        lebar = c.winfo_width() if c.winfo_width() > 50 else 260
        tinggi = c.winfo_height() if c.winfo_height() > 50 else 300
        data = self.service.jumlah_per_kategori(self.tampil)
        if not data:
            c.create_text(lebar / 2, tinggi / 2, text="Tidak ada data", fill=C["abu"])
            return
        maks = max(data.values())
        x_label, x_bar, x_akhir = 2, 70, lebar - 32   # kolom: label | batang | angka
        tinggi_baris = min(44, (tinggi - 8) / len(data))
        tebal = tinggi_baris * 0.42
        for i, (kat, jml) in enumerate(sorted(data.items())):
            y = 4 + i * tinggi_baris + tinggi_baris / 2   # titik tengah baris
            panjang = max(3, (x_akhir - x_bar) * jml / maks)
            c.create_text(x_label, y, text=kat, anchor="w", fill=C["abu"], font=(FONT, 9))
            c.create_rectangle(x_bar, y - tebal / 2, x_akhir, y + tebal / 2, fill=C["biru_muda"], outline="")
            c.create_rectangle(x_bar, y - tebal / 2, x_bar + panjang, y + tebal / 2,
                               fill=WARNA_KATEGORI.get(kat, C["biru"]), outline="")
            c.create_text(lebar - 2, y, text=str(jml), anchor="e", fill=C["teks"], font=(FONT, 9, "bold"))

    def _terpilih(self):
        """Mengembalikan ID baris yang dipilih, atau None dengan peringatan."""
        pilih = self.tree.selection()
        if not pilih:
            messagebox.showwarning("Pilih data", "Pilih satu baris pada tabel terlebih dahulu.")
            return None
        return str(self.tree.item(pilih[0])["values"][0])

    # ---------- Aksi ----------
    def cari(self):
        """Pencarian kata kunci pada seluruh data."""
        self.refresh(self.service.cari(self.kata.get(), self.field.get()))

    def filter(self):
        """Filter harga maks, rating min, dan kategori (diteruskan sebagai **kwargs)."""
        try:
            kw = {}
            if self.harga_max.get().strip():
                kw["harga_max"] = int(self.harga_max.get())
            if self.rating_min.get().strip():
                kw["rating_min"] = float(self.rating_min.get())
            if self.kategori.get() != "semua":
                kw["kategori"] = self.kategori.get()
        except ValueError:
            messagebox.showerror("Input tidak valid", "Harga dan rating harus berupa angka.")
            return
        self.refresh(self.service.filter_data(**kw))

    def urutkan(self, kolom=None):
        """Mengurutkan tabel yang sedang tampil dan menampilkan waktu proses."""
        kolom = kolom or self.kolom.get()
        mulai = time.perf_counter()
        hasil = self.service.urutkan(self.tampil, kolom,
                                     reverse=self.arah.get().startswith("Turun"),
                                     algoritma=self.algo.get())
        durasi = (time.perf_counter() - mulai) * 1000
        self.refresh(hasil)
        self.status.set(f"Diurutkan berdasarkan '{kolom}' dengan {self.algo.get()} ({durasi:.3f} ms)")

    def urut_header(self, kolom):
        """Klik header kolom: urutkan dan balik arah setiap klik."""
        self.kolom.set(kolom)
        self.arah.set("Naik (A-Z)" if self.urut_naik else "Turun (Z-A)")
        self.urut_naik = not self.urut_naik
        self.urutkan(kolom)

    def reset(self):
        """Mengembalikan tampilan ke seluruh data dan mengosongkan semua isian."""
        self.kata.set(""); self.harga_max.set(""); self.rating_min.set(""); self.kategori.set("semua")
        self.refresh(list(self.service.data))

    def simpan(self):
        """Menyimpan data ke file CSV."""
        try:
            self.storage.simpan(self.service.data)
            self.status.set("Data berhasil disimpan ke file.")
        except OSError as e:
            messagebox.showerror("Gagal menyimpan", str(e))

    def tambah(self):
        """Membuka form tambah data."""
        def simpan(data):
            self.service.tambah(**data)
            self.storage.catat_log(f"Tambah {data['id']}")
            self.simpan(); self.reset()
        FormWisata(self.root, "Tambah Wisata", self.service.id_berikutnya(), on_simpan=simpan)

    def ubah(self):
        """Membuka form ubah data untuk baris terpilih."""
        id_w = self._terpilih()
        if id_w is None:
            return
        def simpan(data):
            self.service.ubah(id_w, **data)
            self.storage.catat_log(f"Ubah {id_w}")
            self.simpan(); self.reset()
        FormWisata(self.root, "Ubah Wisata", id_w, self.service.cari_id(id_w), simpan)

    def hapus(self):
        """Menghapus baris terpilih setelah konfirmasi."""
        id_w = self._terpilih()
        if id_w and messagebox.askyesno("Konfirmasi", f"Hapus data {id_w}?"):
            self.service.hapus(id_w)
            self.storage.catat_log(f"Hapus {id_w}")
            self.simpan(); self.reset()
