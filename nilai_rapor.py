"""
╔══════════════════════════════════════════════╗
║   Kalkulator Nilai Rapor — Desktop App       ║
║   Python + Tkinter + SQLite + Matplotlib     ║
║   By: Faizal | SMK Negeri 2 Klaten          ║
╚══════════════════════════════════════════════╝
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import json
import os
import csv
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.backends.backend_tkagg as tkagg
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg


# ─────────────────────────────────────────────
# THEME SYSTEM
# ─────────────────────────────────────────────

THEMES = {
    "dark": {
        "bg":           "#0f1117",
        "bg2":          "#1a1d27",
        "bg3":          "#252836",
        "accent":       "#7c6af7",
        "accent2":      "#a89af9",
        "success":      "#4caf7d",
        "danger":       "#f06565",
        "warning":      "#f5a623",
        "text":         "#e8eaf0",
        "text2":        "#9095a8",
        "border":       "#2e3245",
        "entry_bg":     "#1a1d27",
        "entry_fg":     "#e8eaf0",
        "select_bg":    "#7c6af7",
        "select_fg":    "#ffffff",
        "header_bg":    "#7c6af7",
        "header_fg":    "#ffffff",
        "row_alt":      "#1e2130",
        "btn_bg":       "#7c6af7",
        "btn_fg":       "#ffffff",
        "btn_hover":    "#6857e6",
        "btn_sec_bg":   "#252836",
        "btn_sec_fg":   "#9095a8",
        "mpl_bg":       "#1a1d27",
        "mpl_fg":       "#e8eaf0",
        "mpl_grid":     "#2e3245",
        "mpl_bar":      ["#7c6af7", "#4caf7d", "#f5a623", "#f06565", "#56b4e9",
                         "#a89af9", "#48c9b0", "#f39c12", "#e74c3c", "#3498db"],
    },
    "light": {
        "bg":           "#f5f6fa",
        "bg2":          "#ffffff",
        "bg3":          "#eef0f8",
        "accent":       "#5046e4",
        "accent2":      "#7c72f5",
        "success":      "#27ae60",
        "danger":       "#e74c3c",
        "warning":      "#f39c12",
        "text":         "#1a1d2e",
        "text2":        "#6b7280",
        "border":       "#dde1f0",
        "entry_bg":     "#ffffff",
        "entry_fg":     "#1a1d2e",
        "select_bg":    "#5046e4",
        "select_fg":    "#ffffff",
        "header_bg":    "#5046e4",
        "header_fg":    "#ffffff",
        "row_alt":      "#f0f1fa",
        "btn_bg":       "#5046e4",
        "btn_fg":       "#ffffff",
        "btn_hover":    "#3d33c8",
        "btn_sec_bg":   "#eef0f8",
        "btn_sec_fg":   "#6b7280",
        "mpl_bg":       "#ffffff",
        "mpl_fg":       "#1a1d2e",
        "mpl_grid":     "#dde1f0",
        "mpl_bar":      ["#5046e4", "#27ae60", "#f39c12", "#e74c3c", "#2980b9",
                         "#7c72f5", "#1abc9c", "#e67e22", "#c0392b", "#3498db"],
    }
}

DEFAULT_MAPEL = [
    "Matematika", "Bahasa Indonesia", "Bahasa Inggris",
    "Informatika", "PPLG", "Fisika", "PKK", "Projek Kreatif"
]

PREDIKAT_TABLE = [
    (90, 100, "A",  "Sangat Baik"),
    (80,  89, "B",  "Baik"),
    (70,  79, "C",  "Cukup"),
    (60,  69, "D",  "Kurang"),
    (0,   59, "E",  "Sangat Kurang"),
]


def get_predikat(nilai):
    for lo, hi, huruf, keterangan in PREDIKAT_TABLE:
        if lo <= nilai <= hi:
            return huruf, keterangan
    return "E", "Sangat Kurang"


# ─────────────────────────────────────────────
# DATABASE LAYER
# ─────────────────────────────────────────────

class Database:
    def __init__(self, path="rapor_data.db"):
        self.path = path
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self._create_tables()

    def _create_tables(self):
        cur = self.conn.cursor()
        cur.executescript("""
            CREATE TABLE IF NOT EXISTS siswa (
                id      INTEGER PRIMARY KEY AUTOINCREMENT,
                nama    TEXT NOT NULL,
                kelas   TEXT NOT NULL,
                nisn    TEXT DEFAULT '',
                created TEXT DEFAULT (datetime('now','localtime'))
            );

            CREATE TABLE IF NOT EXISTS nilai (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                siswa_id    INTEGER NOT NULL,
                semester    TEXT NOT NULL,
                mapel       TEXT NOT NULL,
                nilai_angka REAL NOT NULL,
                FOREIGN KEY (siswa_id) REFERENCES siswa(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS settings (
                key     TEXT PRIMARY KEY,
                value   TEXT
            );
        """)
        self.conn.commit()

    # ── Siswa ──
    def add_siswa(self, nama, kelas, nisn=""):
        cur = self.conn.cursor()
        cur.execute("INSERT INTO siswa (nama, kelas, nisn) VALUES (?,?,?)", (nama, kelas, nisn))
        self.conn.commit()
        return cur.lastrowid

    def get_all_siswa(self):
        return self.conn.execute("SELECT * FROM siswa ORDER BY nama").fetchall()

    def get_siswa(self, siswa_id):
        return self.conn.execute("SELECT * FROM siswa WHERE id=?", (siswa_id,)).fetchone()

    def update_siswa(self, siswa_id, nama, kelas, nisn):
        self.conn.execute("UPDATE siswa SET nama=?, kelas=?, nisn=? WHERE id=?",
                          (nama, kelas, nisn, siswa_id))
        self.conn.commit()

    def delete_siswa(self, siswa_id):
        self.conn.execute("DELETE FROM siswa WHERE id=?", (siswa_id,))
        self.conn.commit()

    # ── Nilai ──
    def save_nilai(self, siswa_id, semester, mapel_nilai_dict):
        cur = self.conn.cursor()
        cur.execute("DELETE FROM nilai WHERE siswa_id=? AND semester=?", (siswa_id, semester))
        for mapel, nilai in mapel_nilai_dict.items():
            cur.execute("INSERT INTO nilai (siswa_id, semester, mapel, nilai_angka) VALUES (?,?,?,?)",
                        (siswa_id, semester, mapel, nilai))
        self.conn.commit()

    def get_nilai(self, siswa_id, semester):
        rows = self.conn.execute(
            "SELECT mapel, nilai_angka FROM nilai WHERE siswa_id=? AND semester=? ORDER BY mapel",
            (siswa_id, semester)).fetchall()
        return {r["mapel"]: r["nilai_angka"] for r in rows}

    def get_semesters(self, siswa_id):
        rows = self.conn.execute(
            "SELECT DISTINCT semester FROM nilai WHERE siswa_id=? ORDER BY semester",
            (siswa_id,)).fetchall()
        return [r["semester"] for r in rows]

    # ── Settings ──
    def get_setting(self, key, default=None):
        row = self.conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
        return row["value"] if row else default

    def set_setting(self, key, value):
        self.conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?,?)", (key, value))
        self.conn.commit()

    def close(self):
        self.conn.close()


# ─────────────────────────────────────────────
# MAIN APPLICATION
# ─────────────────────────────────────────────

class RaporApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.dark_mode = self.db.get_setting("dark_mode", "1") == "1"
        self.theme = THEMES["dark"] if self.dark_mode else THEMES["light"]

        self.title("📊 Kalkulator Nilai Rapor")
        self.geometry("1100x700")
        self.minsize(900, 600)
        self.configure(bg=self.theme["bg"])

        self._setup_style()
        self._build_ui()
        self.refresh_siswa_list()
        self.protocol("WM_DELETE_WINDOW", self._on_close)

    # ─── Style & TTK ───

    def _setup_style(self):
        t = self.theme
        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        self.style.configure("TFrame",        background=t["bg"])
        self.style.configure("Card.TFrame",   background=t["bg2"])
        self.style.configure("TLabel",        background=t["bg"],  foreground=t["text"],  font=("Segoe UI", 10))
        self.style.configure("Card.TLabel",   background=t["bg2"], foreground=t["text"],  font=("Segoe UI", 10))
        self.style.configure("Head.TLabel",   background=t["bg"],  foreground=t["text"],  font=("Segoe UI", 14, "bold"))
        self.style.configure("Sub.TLabel",    background=t["bg"],  foreground=t["text2"], font=("Segoe UI", 9))
        self.style.configure("Sub2.TLabel",   background=t["bg2"], foreground=t["text2"], font=("Segoe UI", 9))
        self.style.configure("TEntry",        fieldbackground=t["entry_bg"], foreground=t["entry_fg"],
                             insertcolor=t["text"], bordercolor=t["border"])
        self.style.configure("Treeview",      background=t["bg2"], foreground=t["text"],
                             fieldbackground=t["bg2"], bordercolor=t["border"])
        self.style.configure("Treeview.Heading", background=t["header_bg"], foreground=t["header_fg"],
                             font=("Segoe UI", 9, "bold"), relief="flat")
        self.style.map("Treeview",            background=[("selected", t["select_bg"])],
                       foreground=[("selected", t["select_fg"])])
        self.style.map("Treeview.Heading",    background=[("active", t["accent"])])
        self.style.configure("TCombobox",     fieldbackground=t["entry_bg"], foreground=t["entry_fg"],
                             background=t["entry_bg"], selectbackground=t["accent"],
                             selectforeground=t["select_fg"])
        self.style.configure("TScrollbar",    background=t["bg3"], troughcolor=t["bg"],
                             bordercolor=t["bg"], arrowcolor=t["text2"])
        self.style.configure("TSeparator",    background=t["border"])

    # ─── UI Build ───

    def _build_ui(self):
        t = self.theme

        # ── Header Bar ──
        header = tk.Frame(self, bg=t["accent"], height=56)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="📊  Kalkulator Nilai Rapor",
                 bg=t["accent"], fg="#ffffff",
                 font=("Segoe UI", 14, "bold")).pack(side="left", padx=20, pady=14)

        # Theme toggle button
        self.theme_btn_text = tk.StringVar(value="☀️ Light" if self.dark_mode else "🌙 Dark")
        tk.Button(header, textvariable=self.theme_btn_text,
                  bg=t["bg3"], fg=t["text"], font=("Segoe UI", 9),
                  relief="flat", padx=10, pady=4, cursor="hand2",
                  command=self._toggle_theme).pack(side="right", padx=16, pady=12)

        # ── Main Pane ──
        main = tk.Frame(self, bg=t["bg"])
        main.pack(fill="both", expand=True)

        # Left panel (siswa list)
        left = tk.Frame(main, bg=t["bg2"], width=260)
        left.pack(side="left", fill="y")
        left.pack_propagate(False)

        self._build_left_panel(left)

        # Right panel (main content)
        self.right = tk.Frame(main, bg=t["bg"])
        self.right.pack(side="left", fill="both", expand=True)

        self._build_right_panel(self.right)

    def _build_left_panel(self, parent):
        t = self.theme

        # Header
        hdr = tk.Frame(parent, bg=t["bg2"])
        hdr.pack(fill="x", padx=12, pady=(16, 8))
        tk.Label(hdr, text="Daftar Siswa", bg=t["bg2"], fg=t["text"],
                 font=("Segoe UI", 11, "bold")).pack(side="left")
        tk.Button(hdr, text="＋", bg=t["accent"], fg="#fff",
                  font=("Segoe UI", 13, "bold"), relief="flat",
                  padx=6, pady=0, cursor="hand2",
                  command=self._add_siswa_dialog).pack(side="right")

        # Search
        self.search_var = tk.StringVar()
        self.search_var.trace("w", lambda *_: self.refresh_siswa_list())
        srch = tk.Entry(parent, textvariable=self.search_var,
                        bg=t["entry_bg"], fg=t["entry_fg"],
                        insertbackground=t["text"], relief="flat",
                        font=("Segoe UI", 9), bd=0)
        srch.pack(fill="x", padx=12, pady=(0, 8), ipady=6)
        # placeholder
        srch.insert(0, "🔍 Cari siswa...")
        srch.bind("<FocusIn>",  lambda e: srch.delete(0, "end") if srch.get() == "🔍 Cari siswa..." else None)
        srch.bind("<FocusOut>", lambda e: srch.insert(0, "🔍 Cari siswa...") if not srch.get() else None)

        # Listbox
        frame_list = tk.Frame(parent, bg=t["bg2"])
        frame_list.pack(fill="both", expand=True, padx=8)

        scrollbar = tk.Scrollbar(frame_list, orient="vertical", bg=t["bg3"])
        self.siswa_listbox = tk.Listbox(
            frame_list,
            bg=t["bg2"], fg=t["text"],
            selectbackground=t["accent"], selectforeground="#fff",
            activestyle="none", relief="flat", bd=0,
            font=("Segoe UI", 10),
            yscrollcommand=scrollbar.set
        )
        scrollbar.config(command=self.siswa_listbox.yview)
        scrollbar.pack(side="right", fill="y")
        self.siswa_listbox.pack(fill="both", expand=True)
        self.siswa_listbox.bind("<<ListboxSelect>>", self._on_siswa_select)

        # Bottom buttons
        btn_frame = tk.Frame(parent, bg=t["bg2"])
        btn_frame.pack(fill="x", padx=12, pady=10)

        tk.Button(btn_frame, text="✏️ Edit", bg=t["btn_sec_bg"], fg=t["text"],
                  relief="flat", padx=8, pady=4, cursor="hand2",
                  command=self._edit_siswa_dialog).pack(side="left", padx=(0, 4))
        tk.Button(btn_frame, text="🗑 Hapus", bg=t["danger"], fg="#fff",
                  relief="flat", padx=8, pady=4, cursor="hand2",
                  command=self._delete_siswa).pack(side="left")

        tk.Button(btn_frame, text="📤 Export", bg=t["btn_sec_bg"], fg=t["text"],
                  relief="flat", padx=8, pady=4, cursor="hand2",
                  command=self._export_csv).pack(side="right")

    def _build_right_panel(self, parent):
        t = self.theme

        # Notebook tabs
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)

        # Tab 1: Input Nilai
        self.tab_input = tk.Frame(self.notebook, bg=t["bg"])
        self.notebook.add(self.tab_input, text="  📝 Input Nilai  ")

        # Tab 2: Rekap & Chart
        self.tab_chart = tk.Frame(self.notebook, bg=t["bg"])
        self.notebook.add(self.tab_chart, text="  📊 Grafik Nilai  ")

        # Tab 3: Riwayat Semester
        self.tab_history = tk.Frame(self.notebook, bg=t["bg"])
        self.notebook.add(self.tab_history, text="  📋 Riwayat  ")

        self._build_tab_input()
        self._build_tab_chart()
        self._build_tab_history()

        self._show_empty_state()

    def _build_tab_input(self):
        t = self.theme

        # Siswa info bar
        self.info_bar = tk.Frame(self.tab_input, bg=t["bg3"], height=60)
        self.info_bar.pack(fill="x")
        self.info_bar.pack_propagate(False)

        self.lbl_siswa_name = tk.Label(self.info_bar, text="— Pilih siswa terlebih dahulu —",
                                        bg=t["bg3"], fg=t["text2"],
                                        font=("Segoe UI", 11, "bold"))
        self.lbl_siswa_name.pack(side="left", padx=16, pady=18)

        self.lbl_siswa_kelas = tk.Label(self.info_bar, text="",
                                         bg=t["bg3"], fg=t["accent2"],
                                         font=("Segoe UI", 10))
        self.lbl_siswa_kelas.pack(side="left", pady=18)

        # Semester selector
        sem_frame = tk.Frame(self.tab_input, bg=t["bg"])
        sem_frame.pack(fill="x", padx=16, pady=(12, 4))

        tk.Label(sem_frame, text="Semester:", bg=t["bg"], fg=t["text2"],
                 font=("Segoe UI", 9)).pack(side="left")

        self.sem_var = tk.StringVar(value="Ganjil 2024/2025")
        semesters = ["Ganjil 2023/2024", "Genap 2023/2024",
                     "Ganjil 2024/2025", "Genap 2024/2025",
                     "Ganjil 2025/2026", "Genap 2025/2026"]
        self.sem_combo = ttk.Combobox(sem_frame, textvariable=self.sem_var,
                                       values=semesters, width=20, state="readonly")
        self.sem_combo.pack(side="left", padx=(8, 0))
        self.sem_combo.bind("<<ComboboxSelected>>", lambda _: self._load_nilai_for_selected())

        tk.Button(sem_frame, text="Load", bg=t["btn_sec_bg"], fg=t["text"],
                  relief="flat", padx=10, pady=3, cursor="hand2",
                  command=self._load_nilai_for_selected).pack(side="left", padx=8)

        # Mapel input grid (scrollable)
        canvas = tk.Canvas(self.tab_input, bg=t["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(self.tab_input, orient="vertical", command=canvas.yview)
        self.mapel_frame = tk.Frame(canvas, bg=t["bg"])

        self.mapel_frame.bind("<Configure>",
                               lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=self.mapel_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True, padx=16, pady=(8, 0))
        scrollbar.pack(side="right", fill="y")

        # Build mapel rows
        self.nilai_vars = {}
        self._build_mapel_rows()

        # Bottom action bar
        action_bar = tk.Frame(self.tab_input, bg=t["bg"])
        action_bar.pack(fill="x", padx=16, pady=12)

        tk.Button(action_bar, text="➕ Tambah Mata Pelajaran",
                  bg=t["btn_sec_bg"], fg=t["text"],
                  relief="flat", padx=12, pady=5, cursor="hand2",
                  command=self._add_custom_mapel).pack(side="left")

        tk.Button(action_bar, text="💾 Simpan Nilai",
                  bg=t["success"], fg="#fff",
                  relief="flat", padx=18, pady=6,
                  font=("Segoe UI", 10, "bold"),
                  cursor="hand2",
                  command=self._save_nilai).pack(side="right")

        tk.Button(action_bar, text="🔄 Reset",
                  bg=t["btn_sec_bg"], fg=t["text"],
                  relief="flat", padx=12, pady=5, cursor="hand2",
                  command=self._reset_nilai).pack(side="right", padx=8)

        # Result summary
        self.result_frame = tk.Frame(self.tab_input, bg=t["bg3"])
        self.result_frame.pack(fill="x", padx=16, pady=(0, 12))
        self.lbl_result = tk.Label(self.result_frame, text="",
                                    bg=t["bg3"], fg=t["text"],
                                    font=("Segoe UI", 10))
        self.lbl_result.pack(padx=16, pady=10)

    def _build_mapel_rows(self):
        t = self.theme
        for widget in self.mapel_frame.winfo_children():
            widget.destroy()
        self.nilai_vars = {}

        # Header row
        header = tk.Frame(self.mapel_frame, bg=t["bg"])
        header.pack(fill="x", pady=(4, 2))
        tk.Label(header, text="Mata Pelajaran", bg=t["bg"], fg=t["text2"],
                 font=("Segoe UI", 9, "bold"), width=24, anchor="w").pack(side="left")
        tk.Label(header, text="Nilai (0–100)", bg=t["bg"], fg=t["text2"],
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=8)
        tk.Label(header, text="Predikat", bg=t["bg"], fg=t["text2"],
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=8)
        tk.Label(header, text="Keterangan", bg=t["bg"], fg=t["text2"],
                 font=("Segoe UI", 9, "bold")).pack(side="left", padx=8)

        tk.Frame(self.mapel_frame, bg=t["border"], height=1).pack(fill="x", pady=4)

        for mapel in DEFAULT_MAPEL:
            self._add_mapel_row(mapel)

    def _add_mapel_row(self, mapel_name):
        t = self.theme
        row = tk.Frame(self.mapel_frame, bg=t["bg"])
        row.pack(fill="x", pady=2)

        tk.Label(row, text=mapel_name, bg=t["bg"], fg=t["text"],
                 font=("Segoe UI", 10), width=24, anchor="w").pack(side="left")

        var = tk.StringVar(value="")
        lbl_pred  = tk.Label(row, text="—", bg=t["bg"], fg=t["text2"],
                              font=("Segoe UI", 10, "bold"), width=4)
        lbl_ket   = tk.Label(row, text="—", bg=t["bg"], fg=t["text2"],
                              font=("Segoe UI", 9), width=14, anchor="w")

        def on_change(*args, _pred=lbl_pred, _ket=lbl_ket, _var=var):
            try:
                v = float(_var.get())
                v = max(0.0, min(100.0, v))
                huruf, ket = get_predikat(v)
                colors = {
                    "A": t["success"], "B": t["accent"],
                    "C": t["warning"], "D": t["danger"], "E": t["danger"]
                }
                _pred.config(text=huruf, fg=colors.get(huruf, t["text"]))
                _ket.config(text=ket, fg=t["text2"])
            except ValueError:
                _pred.config(text="—", fg=t["text2"])
                _ket.config(text="—", fg=t["text2"])

        var.trace("w", on_change)

        entry = tk.Entry(row, textvariable=var, width=8,
                         bg=t["entry_bg"], fg=t["entry_fg"],
                         insertbackground=t["text"], relief="flat",
                         font=("Segoe UI", 10), bd=0)
        entry.pack(side="left", padx=8, ipady=4)
        lbl_pred.pack(side="left", padx=8)
        lbl_ket.pack(side="left", padx=4)

        self.nilai_vars[mapel_name] = var

    def _build_tab_chart(self):
        t = self.theme
        self.chart_frame = tk.Frame(self.tab_chart, bg=t["bg"])
        self.chart_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.chart_placeholder = tk.Label(
            self.chart_frame,
            text="📊\n\nPilih siswa dan simpan nilai\nuntuk melihat grafik",
            bg=t["bg"], fg=t["text2"],
            font=("Segoe UI", 12))
        self.chart_placeholder.pack(expand=True)

    def _build_tab_history(self):
        t = self.theme

        tk.Label(self.tab_history, text="Riwayat Nilai per Semester",
                 bg=t["bg"], fg=t["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=16, pady=(14, 6))

        cols = ("Semester", "Mata Pelajaran", "Nilai", "Predikat", "Keterangan")
        frame_tree = tk.Frame(self.tab_history, bg=t["bg"])
        frame_tree.pack(fill="both", expand=True, padx=16, pady=(0, 16))

        vsb = ttk.Scrollbar(frame_tree, orient="vertical")
        hsb = ttk.Scrollbar(frame_tree, orient="horizontal")

        self.history_tree = ttk.Treeview(
            frame_tree, columns=cols, show="headings",
            yscrollcommand=vsb.set, xscrollcommand=hsb.set
        )
        vsb.config(command=self.history_tree.yview)
        hsb.config(command=self.history_tree.xview)

        col_widths = [140, 180, 80, 80, 140]
        for col, w in zip(cols, col_widths):
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=w, anchor="center")

        vsb.pack(side="right", fill="y")
        hsb.pack(side="bottom", fill="x")
        self.history_tree.pack(fill="both", expand=True)

    # ─── Empty State ───

    def _show_empty_state(self):
        pass  # handled by placeholder label in chart tab

    # ─── Siswa CRUD ───

    def refresh_siswa_list(self):
        self.siswa_listbox.delete(0, "end")
        self._siswa_ids = []
        query = self.search_var.get().strip().lower()
        if query in ("🔍 cari siswa...", ""):
            query = ""
        for row in self.db.get_all_siswa():
            if query and query not in row["nama"].lower():
                continue
            self.siswa_listbox.insert("end", f"  {row['nama']}")
            self._siswa_ids.append(row["id"])

    def _on_siswa_select(self, event=None):
        sel = self.siswa_listbox.curselection()
        if not sel:
            return
        idx = sel[0]
        self._current_siswa_id = self._siswa_ids[idx]
        siswa = self.db.get_siswa(self._current_siswa_id)
        self.lbl_siswa_name.config(text=f"👤 {siswa['nama']}")
        self.lbl_siswa_kelas.config(text=f"  Kelas {siswa['kelas']}  |  NISN: {siswa['nisn'] or '-'}")
        self._load_nilai_for_selected()

    def _load_nilai_for_selected(self):
        if not hasattr(self, "_current_siswa_id") or self._current_siswa_id is None:
            return
        semester = self.sem_var.get()
        data = self.db.get_nilai(self._current_siswa_id, semester)
        for mapel, var in self.nilai_vars.items():
            var.set(str(data.get(mapel, "")) if mapel in data else "")
        self._refresh_history()

    def _add_siswa_dialog(self):
        self._siswa_dialog()

    def _edit_siswa_dialog(self):
        if not hasattr(self, "_current_siswa_id") or self._current_siswa_id is None:
            messagebox.showwarning("Peringatan", "Pilih siswa terlebih dahulu!")
            return
        siswa = self.db.get_siswa(self._current_siswa_id)
        self._siswa_dialog(siswa)

    def _siswa_dialog(self, siswa=None):
        t = self.theme
        dlg = tk.Toplevel(self)
        dlg.title("Tambah Siswa" if not siswa else "Edit Siswa")
        dlg.geometry("360x240")
        dlg.configure(bg=t["bg"])
        dlg.grab_set()
        dlg.resizable(False, False)

        fields = [("Nama Lengkap", siswa["nama"] if siswa else ""),
                  ("Kelas",        siswa["kelas"] if siswa else "XI PPLG A"),
                  ("NISN",         siswa["nisn"] if siswa else "")]

        entries = {}
        for i, (label, default) in enumerate(fields):
            tk.Label(dlg, text=label, bg=t["bg"], fg=t["text2"],
                     font=("Segoe UI", 9)).grid(row=i, column=0, sticky="w", padx=20, pady=8)
            e = tk.Entry(dlg, bg=t["entry_bg"], fg=t["entry_fg"],
                         insertbackground=t["text"], relief="flat",
                         font=("Segoe UI", 10))
            e.insert(0, default)
            e.grid(row=i, column=1, padx=20, pady=8, ipady=5, sticky="ew")
            entries[label] = e

        dlg.columnconfigure(1, weight=1)

        def on_save():
            nama  = entries["Nama Lengkap"].get().strip()
            kelas = entries["Kelas"].get().strip()
            nisn  = entries["NISN"].get().strip()
            if not nama or not kelas:
                messagebox.showwarning("Peringatan", "Nama dan kelas wajib diisi!", parent=dlg)
                return
            if siswa:
                self.db.update_siswa(siswa["id"], nama, kelas, nisn)
            else:
                self.db.add_siswa(nama, kelas, nisn)
            self.refresh_siswa_list()
            dlg.destroy()

        btn_frame = tk.Frame(dlg, bg=t["bg"])
        btn_frame.grid(row=3, column=0, columnspan=2, pady=16)
        tk.Button(btn_frame, text="Batal", bg=t["btn_sec_bg"], fg=t["text"],
                  relief="flat", padx=16, pady=5, cursor="hand2",
                  command=dlg.destroy).pack(side="left", padx=8)
        tk.Button(btn_frame, text="Simpan", bg=t["accent"], fg="#fff",
                  relief="flat", padx=16, pady=5, cursor="hand2",
                  command=on_save).pack(side="left")

    def _delete_siswa(self):
        if not hasattr(self, "_current_siswa_id") or self._current_siswa_id is None:
            messagebox.showwarning("Peringatan", "Pilih siswa terlebih dahulu!")
            return
        siswa = self.db.get_siswa(self._current_siswa_id)
        if messagebox.askyesno("Konfirmasi", f"Hapus siswa '{siswa['nama']}'?\nSemua data nilai akan ikut terhapus."):
            self.db.delete_siswa(self._current_siswa_id)
            self._current_siswa_id = None
            self.lbl_siswa_name.config(text="— Pilih siswa terlebih dahulu —")
            self.lbl_siswa_kelas.config(text="")
            self.refresh_siswa_list()
            self._reset_nilai()

    # ─── Nilai Operations ───

    def _save_nilai(self):
        if not hasattr(self, "_current_siswa_id") or self._current_siswa_id is None:
            messagebox.showwarning("Peringatan", "Pilih siswa terlebih dahulu!")
            return

        data = {}
        errors = []
        for mapel, var in self.nilai_vars.items():
            raw = var.get().strip()
            if not raw:
                continue
            try:
                val = float(raw)
                if not (0 <= val <= 100):
                    errors.append(f"{mapel}: nilai harus 0–100")
                else:
                    data[mapel] = val
            except ValueError:
                errors.append(f"{mapel}: nilai tidak valid")

        if errors:
            messagebox.showerror("Error", "\n".join(errors))
            return

        if not data:
            messagebox.showwarning("Peringatan", "Tidak ada nilai yang diisi!")
            return

        semester = self.sem_var.get()
        self.db.save_nilai(self._current_siswa_id, semester, data)

        # Show summary
        rata = sum(data.values()) / len(data)
        huruf, ket = get_predikat(rata)
        self.lbl_result.config(
            text=f"✅  {len(data)} mapel tersimpan  |  "
                 f"Rata-rata: {rata:.1f}  |  "
                 f"Predikat: {huruf} ({ket})"
        )

        self._refresh_history()
        self._refresh_chart()
        messagebox.showinfo("Berhasil", f"Nilai berhasil disimpan!\nRata-rata: {rata:.1f} ({huruf})")

    def _reset_nilai(self):
        for var in self.nilai_vars.values():
            var.set("")
        self.lbl_result.config(text="")

    def _add_custom_mapel(self):
        t = self.theme
        dlg = tk.Toplevel(self)
        dlg.title("Tambah Mata Pelajaran")
        dlg.geometry("300x130")
        dlg.configure(bg=t["bg"])
        dlg.grab_set()
        dlg.resizable(False, False)

        tk.Label(dlg, text="Nama Mata Pelajaran:", bg=t["bg"], fg=t["text"],
                 font=("Segoe UI", 10)).pack(padx=20, pady=(16, 4), anchor="w")
        e = tk.Entry(dlg, bg=t["entry_bg"], fg=t["entry_fg"],
                     insertbackground=t["text"], relief="flat",
                     font=("Segoe UI", 10))
        e.pack(fill="x", padx=20, ipady=5)

        def confirm():
            name = e.get().strip()
            if not name:
                return
            if name not in DEFAULT_MAPEL:
                DEFAULT_MAPEL.append(name)
            if name not in self.nilai_vars:
                self._add_mapel_row(name)
            dlg.destroy()

        tk.Button(dlg, text="Tambah", bg=t["accent"], fg="#fff",
                  relief="flat", padx=16, pady=4, cursor="hand2",
                  command=confirm).pack(pady=12)

    # ─── Chart ───

    def _refresh_chart(self):
        t = self.theme
        if not hasattr(self, "_current_siswa_id") or self._current_siswa_id is None:
            return

        for widget in self.chart_frame.winfo_children():
            widget.destroy()

        semester = self.sem_var.get()
        data = self.db.get_nilai(self._current_siswa_id, semester)
        if not data:
            tk.Label(self.chart_frame,
                     text="Belum ada data nilai untuk semester ini",
                     bg=t["bg"], fg=t["text2"],
                     font=("Segoe UI", 11)).pack(expand=True)
            return

        siswa = self.db.get_siswa(self._current_siswa_id)
        labels = list(data.keys())
        values = list(data.values())
        colors = t["mpl_bar"][:len(labels)]

        fig = Figure(figsize=(7, 4), facecolor=t["mpl_bg"])
        ax = fig.add_subplot(111)
        ax.set_facecolor(t["mpl_bg"])

        bars = ax.bar(range(len(labels)), values, color=colors, width=0.6, edgecolor="none")

        # Value labels on bars
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 1,
                    f"{val:.0f}", ha="center", va="bottom",
                    color=t["mpl_fg"], fontsize=9, fontweight="bold")

        rata = sum(values) / len(values)
        ax.axhline(rata, color=t["warning"], linewidth=1.5, linestyle="--", alpha=0.8)
        ax.text(len(labels) - 0.5, rata + 1, f"Rata-rata: {rata:.1f}",
                color=t["warning"], fontsize=9, ha="right")

        ax.set_xticks(range(len(labels)))
        ax.set_xticklabels(labels, rotation=20, ha="right",
                           color=t["mpl_fg"], fontsize=9)
        ax.set_ylim(0, 115)
        ax.set_yticks([0, 25, 50, 75, 100])
        ax.tick_params(colors=t["mpl_fg"])
        ax.spines[:].set_color(t["mpl_grid"])
        ax.yaxis.grid(True, color=t["mpl_grid"], linewidth=0.5, alpha=0.5)
        ax.set_axisbelow(True)

        huruf, ket = get_predikat(rata)
        fig.suptitle(f"{siswa['nama']}  •  {semester}  •  Rata-rata {rata:.1f} ({huruf})",
                     color=t["mpl_fg"], fontsize=10, y=0.98)
        fig.tight_layout(rect=[0, 0, 1, 0.95])

        canvas = FigureCanvasTkAgg(fig, master=self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)

    # ─── History ───

    def _refresh_history(self):
        self.history_tree.delete(*self.history_tree.get_children())
        if not hasattr(self, "_current_siswa_id") or self._current_siswa_id is None:
            return
        for semester in self.db.get_semesters(self._current_siswa_id):
            data = self.db.get_nilai(self._current_siswa_id, semester)
            for i, (mapel, nilai) in enumerate(sorted(data.items())):
                huruf, ket = get_predikat(nilai)
                tag = "alt" if i % 2 else ""
                self.history_tree.insert("", "end",
                                          values=(semester, mapel, f"{nilai:.0f}", huruf, ket),
                                          tags=(tag,))
        t = self.theme
        self.history_tree.tag_configure("alt", background=t["row_alt"])

    # ─── Export ───

    def _export_csv(self):
        if not hasattr(self, "_current_siswa_id") or self._current_siswa_id is None:
            messagebox.showwarning("Peringatan", "Pilih siswa terlebih dahulu!")
            return

        siswa = self.db.get_siswa(self._current_siswa_id)
        path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile=f"rapor_{siswa['nama'].replace(' ', '_')}.csv"
        )
        if not path:
            return

        with open(path, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.writer(f)
            writer.writerow(["Nama", "Kelas", "NISN"])
            writer.writerow([siswa["nama"], siswa["kelas"], siswa["nisn"]])
            writer.writerow([])
            writer.writerow(["Semester", "Mata Pelajaran", "Nilai", "Predikat", "Keterangan"])
            for semester in self.db.get_semesters(self._current_siswa_id):
                data = self.db.get_nilai(self._current_siswa_id, semester)
                for mapel, nilai in sorted(data.items()):
                    huruf, ket = get_predikat(nilai)
                    writer.writerow([semester, mapel, f"{nilai:.0f}", huruf, ket])

        messagebox.showinfo("Berhasil", f"Data berhasil diekspor ke:\n{path}")

    # ─── Theme Toggle ───

    def _toggle_theme(self):
        self.dark_mode = not self.dark_mode
        self.theme = THEMES["dark"] if self.dark_mode else THEMES["light"]
        self.db.set_setting("dark_mode", "1" if self.dark_mode else "0")
        self.theme_btn_text.set("☀️ Light" if self.dark_mode else "🌙 Dark")
        messagebox.showinfo("Tema", "Restart aplikasi untuk menerapkan tema baru.")

    # ─── Lifecycle ───

    def _on_close(self):
        self.db.close()
        self.destroy()


# ─────────────────────────────────────────────
# ENTRY POINT
# ─────────────────────────────────────────────

if __name__ == "__main__":
    app = RaporApp()
    app.mainloop()
