import ipaddress
import csv
import customtkinter as ctk
from tkinter import filedialog, messagebox

# ── Tema ──────────────────────────────────────────────────────────────────────
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")
# ── Paleta de colores ─────────────────────────────────────────────────────────
C = {
    "bg":           "#0d1117",
    "panel":        "#161b22",
    "card":         "#21262d",
    "border":       "#30363d",
    "accent":       "#2d7dd2",
    "accent_hover": "#1f6ab8",
    "text":         "#e6edf3",
    "text_dim":     "#8b949e",
    "text_muted":   "#484f58",
    "priv_fg":      "#4ade80",
    "priv_badge":   "#166534",
    "pub_fg":       "#60a5fa",
    "pub_badge":    "#1d4ed8",
    "inv_fg":       "#fb923c",
    "inv_badge":    "#9a3412",
    "row_hover":    "#1c2128",
}
TYPE_STYLE = {
    "Privada":  {"fg": C["priv_fg"], "badge": C["priv_badge"], "icon": "🔒"},
    "Pública":  {"fg": C["pub_fg"],  "badge": C["pub_badge"],  "icon": "🌐"},
    "Inválida": {"fg": C["inv_fg"],  "badge": C["inv_badge"],  "icon": "⚠️"},
}
# ── Método 1: clasificación manual (igual que el script original) ──────────────
def metodo1(ip: str) -> str:
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        return "Inválida"
    if ip.startswith("10."):
        return "Privada"
    elif ip.startswith("192.168."):
        return "Privada"
    elif ip.startswith("172."):
        segundo = int(ip.split(".")[1])
        return "Privada" if 16 <= segundo <= 31 else "Pública"
    else:
        return "Pública"
# ── Método 2: usando librería ipaddress ────────────────────────────────────────
_RANGES = [
    (ipaddress.ip_network("10.0.0.0/8"),     "Clase A — RFC 1918"),
    (ipaddress.ip_network("172.16.0.0/12"),  "Clase B — RFC 1918"),
    (ipaddress.ip_network("192.168.0.0/16"), "Clase C — RFC 1918"),
    (ipaddress.ip_network("127.0.0.0/8"),    "Loopback"),
    (ipaddress.ip_network("169.254.0.0/16"), "Link-local"),
    (ipaddress.ip_network("100.64.0.0/10"),  "Shared space (RFC 6598)"),
]
def metodo2(ip: str) -> dict:
    ip = ip.strip()
    try:
        addr = ipaddress.ip_address(ip)
    except ValueError:
        return {"ip": ip, "tipo": "Inválida", "clase": "Formato incorrecto", "addr": None}
    for net, label in _RANGES:
        if addr in net:
            return {"ip": ip, "tipo": "Privada", "clase": label, "addr": addr}
    return {"ip": ip, "tipo": "Pública", "clase": "IP global pública", "addr": addr}
def clasificar(ip: str) -> dict:
    resultado = metodo2(ip)
    resultado["m1"] = metodo1(ip)
    return resultado
IPS_EJEMPLO = [
    "192.168.1.1", "10.0.0.5",     "172.20.10.8",  "172.16.5.4",
    "192.168.100.20", "8.8.8.8",   "1.1.1.1",       "190.24.12.5",
    "200.13.45.100",  "45.67.89.10",
]
# ── Widgets ───────────────────────────────────────────────────────────────────
class StatCard(ctk.CTkFrame):
    # CORRECCIÓN: Se reemplazó un solo guion bajo '_init_' por doble guion bajo '__init__'
    def __init__(self, master, label, value="0", color=None, **kw):
        color = color or C["text"]
        # CORRECCIÓN: Se reemplazó '_init_' por '__init__' en la llamada a super()
        super().__init__(master, fg_color=C["card"], corner_radius=10,
                         border_width=1, border_color=C["border"], **kw)
        self._v = ctk.CTkLabel(self, text=value,
                                font=("Segoe UI", 22, "bold"), text_color=color)
        self._v.pack(pady=(12, 2))
        ctk.CTkLabel(self, text=label, font=("Segoe UI", 11),
                     text_color=C["text_dim"]).pack(pady=(0, 12))
    def set(self, v):
        self._v.configure(text=str(v))
class IPRow(ctk.CTkFrame):
    # CORRECCIÓN: Se reemplazó un solo guion bajo '_init_' por doble guion bajo '__init__'
    def __init__(self, master, entry, on_delete, idx, modo="m2", **kw):
        bg = C["card"] if idx % 2 == 0 else C["panel"]
        # CORRECCIÓN: Se reemplazó '_init_' por '__init__'
        super().__init__(master, fg_color=bg, corner_radius=0, **kw)
        tipo  = entry["tipo"]
        m1    = entry["m1"]
        st2   = TYPE_STYLE.get(tipo, TYPE_STYLE["Inválida"])
        st1   = TYPE_STYLE.get(m1,   TYPE_STYLE["Inválida"])
        col = 0
        # Icono
        icon_tipo = st1["icon"] if modo == "m1" else st2["icon"]
        icon_fg   = st1["fg"]   if modo == "m1" else st2["fg"]
        ctk.CTkLabel(self, text=icon_tipo, width=32,
                     font=("Segoe UI Emoji", 14),
                     text_color=icon_fg).grid(row=0, column=col, padx=(8,2), pady=8)
        col += 1
        # IP
        ip_color = C["text"] if tipo != "Inválida" else C["inv_fg"]
        ctk.CTkLabel(self, text=entry["ip"], anchor="w",
                     font=("Consolas", 13), text_color=ip_color,
                     width=170).grid(row=0, column=col, sticky="w", padx=4)
        col += 1
        if modo == "m2":
            # Solo resultado método 2
            ctk.CTkLabel(self, text=f"  {tipo}  ",
                         font=("Segoe UI", 11, "bold"),
                         fg_color=st2["badge"], text_color=st2["fg"],
                         corner_radius=99, width=80
                         ).grid(row=0, column=col, padx=6)
            col += 1
            ctk.CTkLabel(self, text=entry["clase"], anchor="w",
                         font=("Segoe UI", 11), text_color=C["text_dim"],
                         width=220).grid(row=0, column=col, sticky="w", padx=4)
            col += 1
        elif modo == "m1":
            # Solo resultado método 1
            ctk.CTkLabel(self, text=f"  {m1}  ",
                         font=("Segoe UI", 11, "bold"),
                         fg_color=st1["badge"], text_color=st1["fg"],
                         corner_radius=99, width=80
                         ).grid(row=0, column=col, padx=6)
            col += 1
            ctk.CTkLabel(self, text=entry["clase"], anchor="w",
                         font=("Segoe UI", 11), text_color=C["text_dim"],
                         width=220).grid(row=0, column=col, sticky="w", padx=4)
            col += 1
        else:  # comparación
            # Método 2
            ctk.CTkLabel(self, text=f"  {tipo}  ",
                         font=("Segoe UI", 11, "bold"),
                         fg_color=st2["badge"], text_color=st2["fg"],
                         corner_radius=99, width=80
                         ).grid(row=0, column=col, padx=4)
            col += 1
            # Método 1
            ctk.CTkLabel(self, text=f"  {m1}  ",
                         font=("Segoe UI", 11, "bold"),
                         fg_color=st1["badge"], text_color=st1["fg"],
                         corner_radius=99, width=80
                         ).grid(row=0, column=col, padx=4)
            col += 1
            # Coincidencia
            igual = m1 == tipo
            ctk.CTkLabel(self, text="✓" if igual else "≠", width=24,
                         font=("Segoe UI", 13, "bold"),
                         text_color=C["priv_fg"] if igual else C["inv_fg"]
                         ).grid(row=0, column=col, padx=2)
            col += 1
            ctk.CTkLabel(self, text=entry["clase"], anchor="w",
                         font=("Segoe UI", 11), text_color=C["text_dim"],
                         width=180).grid(row=0, column=col, sticky="w", padx=4)
            col += 1
        # Eliminar
        ctk.CTkButton(self, text="✕", width=26, height=26,
                      font=("Segoe UI", 11), fg_color="transparent",
                      text_color=C["text_muted"], hover_color=C["inv_badge"],
                      command=lambda: on_delete(entry["ip"]),
                      corner_radius=6).grid(row=0, column=col, padx=(4, 8))
        # Hover en toda la fila
        self.bind("<Enter>", lambda e: self.configure(fg_color=C["row_hover"]))
        self.bind("<Leave>", lambda e: self.configure(fg_color=bg))

# ── Aplicación principal ──────────────────────────────────────────────────────
class App(ctk.CTk):
    # CORRECCIÓN: Se reemplazó un solo guion bajo '_init_' por doble guion bajo '__init__'
    def __init__(self):
        # CORRECCIÓN: Se reemplazó '_init_' por '__init__'
        super().__init__()
        self.title("Clasificación de IP - Juan Sebastian Nieto Arzayus")
        self.geometry("980x680")
        self.minsize(800, 520)
        self.configure(fg_color=C["bg"])
        self._entries  = []
        self._filter   = "Todas"
        self._sort_key = "ip"
        self._sort_dir = 1
        self._tab      = "m2"   # m2 | m1 | comp
        self._build()
        self._load_defaults()
    # ── Build ─────────────────────────────────────────────────────────────────
    def _build(self):
        # Header
        hdr = ctk.CTkFrame(self, fg_color=C["panel"], corner_radius=0)
        hdr.pack(fill="x")
        ctk.CTkLabel(hdr, text="  🌐 Clasificación de IP",
                     font=("Segoe UI", 17, "bold"),
                     text_color=C["text"]).pack(side="left", padx=16, pady=13)
        ctk.CTkLabel(hdr,
                     text="Método 1 (manual) · Método 2 (librería ipaddress) · Contador",
                     font=("Segoe UI", 11),
                     text_color=C["text_dim"]).pack(side="left")
        # Input bar
        ibar = ctk.CTkFrame(self, fg_color=C["panel"], corner_radius=0)
        ibar.pack(fill="x", pady=(1, 0))
        self._entry = ctk.CTkEntry(
            ibar, placeholder_text="Ingresa una IP…  ej: 192.168.0.1",
            font=("Consolas", 13), width=270, height=36,
            fg_color=C["card"], border_color=C["border"], text_color=C["text"])
        self._entry.pack(side="left", padx=(16, 8), pady=10)
        self._entry.bind("<Return>", lambda e: self._add_ip())
        ctk.CTkButton(ibar, text="+ Agregar", width=100, height=36,
                      font=("Segoe UI", 12, "bold"),
                      fg_color=C["accent"], hover_color=C["accent_hover"],
                      command=self._add_ip).pack(side="left", padx=4)
        for txt, cmd in [("⟳ Ejemplo", self._load_defaults),
                         ("🗑️ Limpiar", self._clear)]:
            ctk.CTkButton(ibar, text=txt, width=100, height=36,
                          font=("Segoe UI", 12),
                          fg_color=C["card"], hover_color=C["border"],
                          border_width=1, border_color=C["border"],
                          text_color=C["text_dim"],
                          command=cmd).pack(side="left", padx=4)
        ctk.CTkButton(ibar, text="📥 Exportar CSV", width=130, height=36,
                      font=("Segoe UI", 12),
                      fg_color=C["card"], hover_color=C["border"],
                      border_width=1, border_color=C["border"],
                      text_color=C["pub_fg"],
                      command=self._export_csv).pack(side="right", padx=16)
        # Stats cards
        sbar = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
        sbar.pack(fill="x", padx=16, pady=(14, 4))
        self._s_total = StatCard(sbar, "Total IPs",   color=C["text"])
        self._s_priv  = StatCard(sbar, "Privadas",    color=C["priv_fg"])
        self._s_pub   = StatCard(sbar, "Públicas",    color=C["pub_fg"])
        self._s_inv   = StatCard(sbar, "Inválidas",   color=C["inv_fg"])
        self._s_match = StatCard(sbar, "M1 = M2  ✓", color=C["priv_fg"])
        for c in (self._s_total, self._s_priv, self._s_pub,
                  self._s_inv,   self._s_match):
            c.pack(side="left", expand=True, fill="x", padx=4, ipady=2)
        # Tabs
        tbar = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
        tbar.pack(fill="x", padx=16, pady=(12, 0))
        self._tab_btns = {}
        for key, label in [("m2",   "📚  Método 2 — Librería ipaddress"),
                            ("m1",   "🔧  Método 1 — Clasificación manual"),
                            ("comp", "⚖️  Comparación de métodos")]:
            b = ctk.CTkButton(tbar, text=label, height=32,
                              font=("Segoe UI", 12),
                              fg_color=C["accent"] if key == "m2" else C["card"],
                              hover_color=C["accent_hover"],
                              border_width=1, border_color=C["border"],
                              text_color=C["text"],
                              command=lambda k=key: self._set_tab(k))
            b.pack(side="left", padx=(0, 6))
            self._tab_btns[key] = b
        # Filtros + búsqueda
        fbar = ctk.CTkFrame(self, fg_color=C["bg"], corner_radius=0)
        fbar.pack(fill="x", padx=16, pady=(8, 4))
        ctk.CTkLabel(fbar, text="Filtrar:", font=("Segoe UI", 11),
                     text_color=C["text_dim"]).pack(side="left", padx=(0, 8))
        self._filter_btns = {}
        for opt in ["Todas", "Privada", "Pública", "Inválida"]:
            b = ctk.CTkButton(fbar, text=opt, width=82, height=28,
                              font=("Segoe UI", 11),
                              fg_color=C["accent"] if opt == "Todas" else C["card"],
                              hover_color=C["accent_hover"],
                              border_width=1, border_color=C["border"],
                              text_color=C["text"],
                              command=lambda o=opt: self._set_filter(o))
            b.pack(side="left", padx=3)
            self._filter_btns[opt] = b
        self._search_var = ctk.StringVar()
        # CORRECCIÓN: Se cambió 'self.search_var' a 'self._search_var'
        # y se agregó '*args' a la función lambda para aceptar los argumentos enviados por trace_add
        self._search_var.trace_add("write", lambda *args: self._render())
        ctk.CTkEntry(fbar, textvariable=self._search_var,
                     placeholder_text="🔍 Buscar IP…",
                     font=("Segoe UI", 11), width=160, height=28,
                     fg_color=C["card"], border_color=C["border"],
                     text_color=C["text"]).pack(side="right")
        # Cabecera tabla (se reconstruye al cambiar tab)
        self._thead = ctk.CTkFrame(self, fg_color=C["panel"], corner_radius=0)
        self._thead.pack(fill="x", padx=16, pady=(4, 0))
        # Scroll de filas
        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color=C["bg"], corner_radius=0,
            scrollbar_button_color=C["border"])
        self._scroll.pack(fill="both", expand=True, padx=16, pady=(0, 4))
        # Barra de estado
        self._status = ctk.CTkLabel(self, text="", font=("Segoe UI", 11),
                                     text_color=C["text_muted"], anchor="e")
        self._status.pack(fill="x", padx=20, pady=(0, 8))
    def _rebuild_thead(self):
        for w in self._thead.winfo_children():
            w.destroy()
        if self._tab == "comp":
            cols = [("", 34), ("IP", 174), ("Método 2", 88),
                    ("Método 1", 88), ("✓", 30), ("Clase / Rango", 184), ("", 34)]
        else:
            cols = [("", 34), ("IP", 174), ("Tipo", 88),
                    ("Clase / Rango", 224), ("", 34)]
        for txt, w in cols:
            ctk.CTkLabel(self._thead, text=txt, width=w, anchor="w",
                         font=("Segoe UI", 10, "bold"),
                         text_color=C["text_muted"]).pack(side="left", padx=4, pady=6)
    # ── Acciones ──────────────────────────────────────────────────────────────
    def _add_ip(self):
        raw = self._entry.get().strip()
        if not raw:
            return
        if any(e["ip"] == raw for e in self._entries):
            messagebox.showinfo("Duplicado",
                                f"La IP «{raw}» ya está en la lista.", parent=self)
            return
        self._entries.append(clasificar(raw))
        self._entry.delete(0, "end")
        self._render()
    def _load_defaults(self):
        ordenadas = sorted(IPS_EJEMPLO, key=ipaddress.ip_address, reverse=True)
        self._entries = [clasificar(ip) for ip in ordenadas]
        self._render()
    def _clear(self):
        self._entries = []
        self._render()
    def _delete(self, ip):
        self._entries = [e for e in self._entries if e["ip"] != ip]
        self._render()
    def _set_filter(self, f):
        self._filter = f
        for opt, btn in self._filter_btns.items():
            btn.configure(fg_color=C["accent"] if opt == f else C["card"])
        self._render()
    def _set_tab(self, key):
        self._tab = key
        for k, btn in self._tab_btns.items():
            btn.configure(fg_color=C["accent"] if k == key else C["card"])
        self._render()
    # ── Render ────────────────────────────────────────────────────────────────
    def _render(self):
        self._rebuild_thead()
        q        = self._search_var.get().lower()
        tipo_key = "m1" if self._tab == "m1" else "tipo"
        visible = [
            e for e in self._entries
            if (self._filter == "Todas" or e[tipo_key] == self._filter)
            and (not q or q in e["ip"].lower())
        ]
        def sk(e):
            if self._sort_key == "ip":
                try:
                    return int(ipaddress.ip_address(e["ip"]))
                except Exception:
                    return 0
            return e.get(self._sort_key, "")
        visible.sort(key=sk, reverse=(self._sort_dir == -1))
        for w in self._scroll.winfo_children():
            w.destroy()
        if not visible:
            msg = ("Agrega una IP para comenzar" if not self._entries
                   else "Sin resultados para este filtro")
            ctk.CTkLabel(self._scroll, text=f"\n\n{msg}\n\n",
                         font=("Segoe UI", 13),
                         text_color=C["text_muted"]).pack(pady=40)
        else:
            for i, entry in enumerate(visible):
                IPRow(self._scroll, entry, self._delete, i,
                      modo=self._tab).pack(fill="x", pady=(0, 1))
        # Actualizar stats
        total = len(self._entries)
        priv  = sum(1 for e in self._entries if e["tipo"] == "Privada")
        pub   = sum(1 for e in self._entries if e["tipo"] == "Pública")
        inv   = sum(1 for e in self._entries if e["tipo"] == "Inválida")
        match = sum(1 for e in self._entries if e["tipo"] == e["m1"])
        self._s_total.set(total)
        self._s_priv.set(priv)
        self._s_pub.set(pub)
        self._s_inv.set(inv)
        self._s_match.set(f"{match}/{total}")
        shown = len(visible)
        self._status.configure(
            text=(f"{shown} de {total} entradas" if shown != total
                  else f"{total} entradas en total"))
    # ── Exportar ──────────────────────────────────────────────────────────────
    def _export_csv(self):
        if not self._entries:
            messagebox.showwarning("Sin datos", "No hay IPs para exportar.",
                                   parent=self)
            return
        path = filedialog.asksaveasfilename(
            parent=self,
            defaultextension=".csv",
            filetypes=[("CSV", "*.csv")],
            initialfile="ips_clasificadas.csv",
            title="Guardar como…")
        if not path:
            return
        with open(path, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["IP", "Método 1", "Método 2", "Coinciden", "Clase"])
            for e in self._entries:
                w.writerow([e["ip"], e["m1"], e["tipo"],
                            "Sí" if e["m1"] == e["tipo"] else "No",
                            e["clase"]])
        messagebox.showinfo("Exportado ✓", f"Guardado en:\n{path}", parent=self)
# ── Inicio ────────────────────────────────────────────────────────────────────
# CORRECCIÓN: Se reemplazaron un solo guion bajo '_name_' y '_main_' por doble guion bajo '__name__' y '__main__'
if __name__ == "__main__":
    app = App()
    app.mainloop()