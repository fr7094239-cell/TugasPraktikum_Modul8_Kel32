import math
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, ttk

#Kelompok 32 Shift 5

# Variabel

PERTUMBUHAN_TAHUNAN = 0.05
MIN_USD = 0.01
MAX_USD = 1_000_000_000_000
MAX_BULAN = 1200


# Backend

def usd(nilai):
    return f"${nilai:,.2f}"


def hitung_proyeksi(modal, bulan):
    hasil = []
    for m in range(1, bulan + 1):
        awal = round(modal * (1 + PERTUMBUHAN_TAHUNAN) ** ((m - 1) / 12), 2)
        akhir = round(modal * (1 + PERTUMBUHAN_TAHUNAN) ** (m / 12), 2)
        hasil.append((m, awal, akhir - awal, akhir))
    return hasil


def baca_modal(teks):
    teks = teks.strip().lstrip("$").strip()
    if not teks:
        raise ValueError("Jumlah uang belum diisi. Contoh: 1000")
    try:
        modal = float(teks)
    except ValueError:
        modal = math.nan
    if not math.isfinite(modal):
        raise ValueError(
            "Jumlah uang harus berupa angka. Contoh: 1000 atau 1500.50\n"
            "(gunakan titik untuk desimal, tanpa koma)."
        )
    if modal < MIN_USD:
        raise ValueError(f"Jumlah uang minimal {usd(MIN_USD)}.")
    if modal > MAX_USD:
        raise ValueError(f"Jumlah uang maksimal {usd(MAX_USD)}.")
    return modal


def baca_bulan(teks):
    teks = teks.strip()
    if not teks:
        raise ValueError("Jumlah bulan belum diisi. Contoh: 12")
    try:
        bulan = int(teks)
    except ValueError:
        raise ValueError(
            "Jumlah bulan harus berupa bilangan bulat. Contoh: 12"
        ) from None
    if bulan < 1:
        raise ValueError("Jumlah bulan minimal 1.")
    if bulan > MAX_BULAN:
        raise ValueError(f"Jumlah bulan maksimal {MAX_BULAN} (100 tahun).")
    return bulan

# GUI

class AplikasiProyeksi(ttk.Frame):
    def __init__(self, master):
        super().__init__(master, padding=16)
        self.pack(fill="both", expand=True)

        dasar = tkfont.nametofont("TkDefaultFont")
        self.font_judul = dasar.copy()
        self.font_judul.configure(size=16, weight="bold")
        self.font_tebal = dasar.copy()
        self.font_tebal.configure(weight="bold")

        self.var_modal = tk.StringVar()
        self.var_bulan = tk.StringVar()
        self.var_ringkasan = tk.StringVar(
            value="Isi jumlah uang dan jumlah bulan, lalu tekan Hitung proyeksi."
        )

        self._buat_form()
        self._buat_tabel()

        master.bind("<Return>", lambda _e: self.hitung())
        master.bind("<KP_Enter>", lambda _e: self.hitung())
        self.entry_modal.focus()

    def _buat_form(self):
        ttk.Label(
            self, text="Proyeksi compounding S&P 500", font=self.font_judul
        ).grid(row=0, column=0, columnspan=2, sticky="w")

        per_bulan = ((1 + PERTUMBUHAN_TAHUNAN) ** (1 / 12) - 1) * 100
        ttk.Label(
            self,
            text=(
                f"Simulasi dengan asumsi pertumbuhan tetap {PERTUMBUHAN_TAHUNAN:.0%} "
                f"per tahun (≈ {per_bulan:.4f}% per bulan, majemuk setiap bulan). "
                "Return S&P 500 yang sebenarnya berubah-ubah."
            ),
            wraplength=500,
        ).grid(row=1, column=0, columnspan=2, sticky="w", pady=(4, 14))

        ttk.Label(self, text="Jumlah uang (USD):").grid(
            row=2, column=0, sticky="w", pady=4
        )
        self.entry_modal = ttk.Entry(self, textvariable=self.var_modal)
        self.entry_modal.grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=4)

        ttk.Label(self, text="Jumlah bulan:").grid(
            row=3, column=0, sticky="w", pady=4
        )
        self.entry_bulan = ttk.Entry(self, textvariable=self.var_bulan)
        self.entry_bulan.grid(row=3, column=1, sticky="ew", padx=(10, 0), pady=4)

        ttk.Button(self, text="Hitung proyeksi", command=self.hitung).grid(
            row=4, column=0, columnspan=2, sticky="ew", pady=(12, 10)
        )

        ttk.Label(
            self, textvariable=self.var_ringkasan, font=self.font_tebal, justify="left"
        ).grid(row=5, column=0, columnspan=2, sticky="w", pady=(0, 8))

    def _buat_tabel(self):
        kolom = ("bulan", "awal", "untung", "akhir")
        judul = ("Bulan", "Saldo awal", "Keuntungan", "Saldo akhir")

        bingkai = ttk.Frame(self)
        bingkai.grid(row=6, column=0, columnspan=2, sticky="nsew")
        bingkai.columnconfigure(0, weight=1)
        bingkai.rowconfigure(0, weight=1)

        self.tabel = ttk.Treeview(bingkai, columns=kolom, show="headings", height=12)
        for nama, teks in zip(kolom, judul):
            self.tabel.heading(nama, text=teks)
            self.tabel.column(nama, anchor="e", width=120)
        self.tabel.column("bulan", anchor="center", width=70)

        gulir = ttk.Scrollbar(bingkai, orient="vertical", command=self.tabel.yview)
        self.tabel.configure(yscrollcommand=gulir.set)
        self.tabel.grid(row=0, column=0, sticky="nsew")
        gulir.grid(row=0, column=1, sticky="ns")

        self.columnconfigure(1, weight=1)
        self.rowconfigure(6, weight=1)

    def hitung(self):
        try:
            modal = baca_modal(self.var_modal.get())
        except ValueError as err:
            messagebox.showerror("Jumlah uang tidak valid", str(err))
            self.entry_modal.focus()
            return

        try:
            bulan = baca_bulan(self.var_bulan.get())
        except ValueError as err:
            messagebox.showerror("Jumlah bulan tidak valid", str(err))
            self.entry_bulan.focus()
            return

        baris = hitung_proyeksi(modal, bulan)

        self.tabel.delete(*self.tabel.get_children())
        for m, awal, untung, akhir in baris:
            self.tabel.insert(
                "", "end", values=(m, usd(awal), usd(untung), usd(akhir))
            )
        self.tabel.yview_moveto(0)

        total_untung = baris[-1][3] - baris[0][1]
        persen = ((1 + PERTUMBUHAN_TAHUNAN) ** (bulan / 12) - 1) * 100
        self.var_ringkasan.set(
            f"Setelah {bulan} bulan: {usd(baris[-1][3])}\n"
            f"Total keuntungan: {usd(total_untung)} (+{persen:,.2f}%)"
        )


def main():
    root = tk.Tk()
    root.title("Proyeksi compounding S&P 500")
    root.minsize(540, 560)
    AplikasiProyeksi(root)
    root.mainloop()


if __name__ == "__main__":
    main()
