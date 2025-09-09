import tkinter as tk
from tkinter import ttk, messagebox
from pathlib import Path
from datetime import datetime
import json

from utils_path import rpath
from storage import PatientStore
import license as lic
from ai_client import AIClient
from ai_prescription_helper import suggest_prescription_via_ai
from documents import generate_atestado_pdf, generate_receita_pdf, generate_laudo_pdf

APP_NAME = "FacilitaMed"
ASSETS = Path("assets")

class App(tk.Tk):
    # ----------------- Estilo / Tema -----------------
    def _apply_style(self):
        self._theme = getattr(self, "_theme", "light")
        try:
            style = ttk.Style(self)
            # Tente usar 'clam' para melhor renderização ttk
            try:
                style.theme_use("clam")
            except Exception:
                pass

            # Fonte base mais moderna
            base_font = ("Segoe UI", 10)
            self.option_add("*Font", base_font)
            self.option_add("*TButton.Padding", 8)
            self.option_add("*TEntry.Padding", 6)
            self.option_add("*TLabel.Padding", 2)

            # Paletas simples de cor (light/dark)
            if self._theme == "dark":
                bg = "#0f1115"; fg = "#e6e6e6"; accent = "#3b82f6"; sub = "#9aa3b2"
                style.configure(".", background=bg, foreground=fg)
                style.configure("TFrame", background=bg)
                style.configure("TLabel", background=bg, foreground=fg)
                style.configure("TEntry", fieldbackground="#1b1f26", foreground=fg)
                style.configure("TButton", background="#1b1f26")
                style.map("TButton", foreground=[("active", fg)],
                          background=[("active", "#1f2937")])
                style.configure("TLabelframe", background=bg, foreground=fg)
                style.configure("TLabelframe.Label", background=bg, foreground=sub)
                self.configure(bg=bg)
            else:
                bg = "#f7f7fb"; fg = "#1f2937"; accent = "#2563eb"; sub = "#4b5563"
                style.configure(".", background=bg, foreground=fg)
                style.configure("TFrame", background=bg)
                style.configure("TLabel", background=bg, foreground=fg)
                style.configure("TEntry", fieldbackground="#ffffff", foreground=fg)
                style.configure("TButton", background="#ffffff")
                style.map("TButton", foreground=[("active", fg)],
                          background=[("active", "#e5e7eb")])
                style.configure("TLabelframe", background=bg, foreground=fg)
                style.configure("TLabelframe.Label", background=bg, foreground=sub)
                self.configure(bg=bg)

            # Títulos
            style.configure("Title.TLabel", font=("Segoe UI", 16, "bold"))
            style.configure("Sub.TLabel", font=("Segoe UI", 10), foreground=sub)

        except Exception:
            pass

    def _toggle_theme(self):
        self._theme = "dark" if getattr(self, "_theme", "light") == "light" else "light"
        self._apply_style()
        # re-render statusbar
        self._update_statusbar()

    # ----------------- Menu / Sobre -----------------
    def _build_menubar(self):
        try:
            m = tk.Menu(self)
            # Arquivo
            m_file = tk.Menu(m, tearoff=0)
            m_file.add_command(label="Sair", command=self.destroy)
            m.add_cascade(label="Arquivo", menu=m_file)

            # Exibir
            m_view = tk.Menu(m, tearoff=0)
            m_view.add_command(label="Alternar tema (Claro/Escuro)", command=self._toggle_theme)
            m.add_cascade(label="Exibir", menu=m_view)

            # Ajuda
            m_help = tk.Menu(m, tearoff=0)
            m_help.add_command(label="Sobre...", command=self._about)
            m.add_cascade(label="Ajuda", menu=m_help)

            self.config(menu=m)
        except Exception:
            pass

    def _about(self):
        try:
            messagebox.showinfo("Sobre", "FacilitaMed — Atenção Básica\nVersão Desktop\n© 2025")
        except Exception:
            pass

    # ----------------- Status bar -----------------
    def _build_statusbar(self):
        try:
            self.statusbar = ttk.Frame(self, padding=(8,4))
            self.statusbar.pack(side=tk.BOTTOM, fill=tk.X)
            self.status_left = ttk.Label(self.statusbar, text="FacilitaMed — Pronto", style="Sub.TLabel")
            self.status_left.pack(side=tk.LEFT)
            self.status_right = ttk.Label(self.statusbar, text="", style="Sub.TLabel")
            self.status_right.pack(side=tk.RIGHT)
        except Exception:
            pass

    def _update_statusbar(self, msg: str | None = None):
        if not hasattr(self, "statusbar"):
            return
        if msg:
            self.status_left.config(text=msg)
        # Atualiza validade/licença no canto direito
        days = lic.days_left()
        if lic.is_valid():
            self.status_right.config(text=f"Licença ativa — {days} dia(s) restantes")
        else:
            self.status_right.config(text="Licença expirada")

    def __init__(self):
        super().__init__()
        self.title(APP_NAME)
        self.geometry("1000x680")
        self.minsize(980, 640)

        # Ícone da janela
        try:
            self.iconbitmap(rpath("assets/facilitamed.ico"))
        except Exception:
            try:
                self.iconphoto(True, tk.PhotoImage(file=rpath("assets/logo.png")))
            except Exception:
                pass

        self.store = PatientStore()

        # Chave OpenAI embutida (a pedido)
        self.ai = AIClient(api_key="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")

        self._apply_style()
        self._build_menubar()
        self._build_ui()
        self._build_statusbar()
        self._update_license_badge()

        if not lic.is_valid():
            messagebox.showwarning("Validade",
                                   "Este executável está expirado. Atualize a data em license.py e gere um novo .exe.")

    # ----------------- Shell -----------------
    def _build_ui(self):
        top = ttk.Frame(self, padding=8); top.pack(side=tk.TOP, fill=tk.X)
        # Logo (se existir)
        logo_path = Path(rpath("assets/logo.png"))
        if logo_path.exists():
            try:
                from PIL import Image, ImageTk
                img = Image.open(logo_path).resize((32,32))
                self.logo_img = ImageTk.PhotoImage(img)
                ttk.Label(top, image=self.logo_img).pack(side=tk.LEFT, padx=(0,8))
            except Exception:
                ttk.Label(top, text="🩺").pack(side=tk.LEFT, padx=(0,8))
        ttk.Label(top, text=APP_NAME, style="Title.TLabel").pack(side=tk.LEFT)
        
        nav = ttk.Frame(self, padding=(8,0)); nav.pack(side=tk.TOP, fill=tk.X)
        for name, cmd in [
            ("Novo Atendimento", self.show_new_visit),
            ("Histórico", self.show_history),
            ("Documentos", self.show_documents),
            ("Interpretação de Exame", self.show_exam_ai),
            ("Pediatria/Puericultura", self.show_peds),
            ("Dados do Médico", self.show_doctor),
        ]:
            ttk.Button(nav, text=name, command=cmd).pack(side=tk.LEFT, padx=4)

        self.content = ttk.Frame(self, padding=12); self.content.pack(expand=True, fill=tk.BOTH)
        self.show_new_visit()

        # Splash overlay
        try:
            self.after(100, self._show_splash)
        except Exception:
            pass

    def _show_splash(self):
        """Overlay com fundo ofuscado e logo centralizado por ~1.4s."""
        try:
            from PIL import Image, ImageTk
        except Exception:
            # Fallback simples
            overlay = tk.Toplevel(self)
            overlay.overrideredirect(True)
            overlay.attributes("-topmost", True)
            try: overlay.attributes("-alpha", 0.92)
            except Exception: pass
            overlay.configure(bg="#111111")
            self.update_idletasks()
            x, y, w, h = self.winfo_rootx(), self.winfo_rooty(), self.winfo_width(), self.winfo_height()
            overlay.geometry(f"{w}x{h}+{x}+{y}")
            tk.Label(overlay, text="FacilitaMed", fg="#f1f1f1", bg="#111111",
                     font=("Segoe UI", 24, "bold")).place(relx=0.5, rely=0.5, anchor="center")
            overlay.after(1400, overlay.destroy)
            return

        overlay = tk.Toplevel(self)
        overlay.overrideredirect(True)
        overlay.attributes("-topmost", True)
        try: overlay.attributes("-alpha", 0.94)
        except Exception: pass
        overlay.configure(bg="#0b0b0b")
        self.update_idletasks()
        x, y, w, h = self.winfo_rootx(), self.winfo_rooty(), self.winfo_width(), self.winfo_height()
        overlay.geometry(f"{w}x{h}+{x}+{y}")
        canvas = tk.Canvas(overlay, bg="#0b0b0b", highlightthickness=0, bd=0)
        canvas.pack(fill="both", expand=True)
        try:
            from PIL import Image, ImageTk
            logo_path = rpath("assets/logo.png")
            img = Image.open(logo_path)
            target = min(int(min(w, h) * 0.35), 420)
            img.thumbnail((target, target), Image.LANCZOS)
            self._splash_logo_img = ImageTk.PhotoImage(img)
            canvas.create_image(w//2, h//2, image=self._splash_logo_img)
            canvas.create_text(w//2, int(h*0.62), text="FacilitaMed", fill="#e9e9e9",
                               font=("Segoe UI", 24, "bold"))
            canvas.create_text(w//2, int(h*0.62)+34, text="Atenção Básica • UBS", fill="#c9c9c9",
                               font=("Segoe UI", 12))
        except Exception:
            canvas.create_text(w//2, h//2, text="FacilitaMed", fill="#f1f1f1", font=("Segoe UI", 24, "bold"))
        overlay.after(1400, overlay.destroy)

    def clear_content(self):
        for w in self.content.winfo_children():
            w.destroy()

    # ----------------- Novo Atendimento -----------------
    def show_new_visit(self):
        self.clear_content()
        f = ttk.Frame(self.content, padding=6); f.pack(expand=True, fill=tk.BOTH)
        f.columnconfigure(1, weight=1)
        f.rowconfigure(2, weight=1)

        # Linha 1: SUS / Nome
        ttk.Label(f, text="SUS*").grid(row=0, column=0, sticky="w", pady=2)
        self.e_sus = ttk.Entry(f); self.e_sus.grid(row=0, column=1, sticky="ew", pady=2)
        ttk.Label(f, text="Nome*").grid(row=1, column=0, sticky="w", pady=2)
        self.e_nome = ttk.Entry(f); self.e_nome.grid(row=1, column=1, sticky="ew", pady=2)

        # HDA
        ttk.Label(f, text="HDA").grid(row=2, column=0, sticky="nw", pady=(6,2))
        self.t_hda = tk.Text(f, height=5); self.t_hda.grid(row=2, column=1, sticky="nsew", pady=(6,2))

        # Antecedentes
        ttk.Label(f, text="Antecedentes").grid(row=3, column=0, sticky="nw", pady=2)
        self.t_antecedentes = tk.Text(f, height=3); self.t_antecedentes.grid(row=3, column=1, sticky="ew", pady=2)

        # Alergias
        ttk.Label(f, text="Alergias").grid(row=4, column=0, sticky="nw", pady=2)
        self.t_alergias = tk.Text(f, height=2); self.t_alergias.grid(row=4, column=1, sticky="ew", pady=2)

        # Medicamentos em uso
        ttk.Label(f, text="Medicamentos em uso").grid(row=5, column=0, sticky="nw", pady=2)
        self.t_meds = tk.Text(f, height=2); self.t_meds.grid(row=5, column=1, sticky="ew", pady=2)

        # Exame físico
        ttk.Label(f, text="Exame físico").grid(row=6, column=0, sticky="nw", pady=2)
        self.t_exame = tk.Text(f, height=3); self.t_exame.grid(row=6, column=1, sticky="ew", pady=2)

        # Sinais vitais
        vitais = ttk.Frame(f); vitais.grid(row=7, column=1, sticky="w", pady=(6,2))
        ttk.Label(f, text="Sinais Vitais").grid(row=7, column=0, sticky="w")
        def mini(label):
            frm = ttk.Frame(vitais); frm.pack(side=tk.LEFT, padx=6)
            ttk.Label(frm, text=label).pack(side=tk.LEFT)
            e = ttk.Entry(frm, width=6); e.pack(side=tk.LEFT, padx=(4,0))
            return e
        self.e_pa   = mini("PA")
        self.e_fc   = mini("FC")
        self.e_fr   = mini("FR")
        self.e_temp = mini("Temp")
        self.e_spo2 = mini("SpO2")
        self.e_peso = mini("Peso")
        self.e_alt  = mini("Altura")
        self.e_imc  = mini("IMC")
        for w in (self.e_peso, self.e_alt):
            w.bind("<FocusOut>", lambda *_: self._calc_imc())

        # Conduta
        ttk.Label(f, text="Conduta / Orientações").grid(row=8, column=0, sticky="nw", pady=(6,2))
        self.t_conduta = tk.Text(f, height=3); self.t_conduta.grid(row=8, column=1, sticky="ew", pady=(6,2))

        # Medicamentos para receita + botão IA
        ttk.Label(f, text="Medicamentos (para Receita)").grid(row=9, column=0, sticky="nw", pady=(2,2))
        meds_area = ttk.Frame(f); meds_area.grid(row=9, column=1, sticky="ew")
        meds_area.columnconfigure(0, weight=1)
        self.t_meds_receita = tk.Text(meds_area, height=3)
        self.t_meds_receita.grid(row=0, column=0, sticky="ew")
        ttk.Button(meds_area, text="Sugerir receita (IA)", command=self._suggest_rx)\
            .grid(row=0, column=1, sticky="e", padx=6)

        # Rodapé
        footer = ttk.Frame(f); footer.grid(row=10, column=1, sticky="e", pady=8)
        ttk.Button(footer, text="Sugerir hipóteses (IA)", command=self._suggest_ai).pack(side=tk.LEFT, padx=6)
        ttk.Button(footer, text="Salvar atendimento", command=self._save_visit).pack(side=tk.LEFT)

    def _calc_imc(self):
        try:
            peso = float(self.e_peso.get().replace(",", "."))
            alt  = float(self.e_alt.get().replace(",", "."))
            if alt > 0:
                imc = peso / (alt*alt)
                self.e_imc.delete(0, tk.END)
                self.e_imc.insert(0, f"{imc:.1f}")
        except Exception:
            pass

    def _save_visit(self):
        sus  = self.e_sus.get().strip()
        nome = self.e_nome.get().strip()
        if not sus or not nome:
            messagebox.showwarning("Campos obrigatórios", "Preencha SUS e Nome."); return

        visita = {
            "hda": self.t_hda.get("1.0","end").strip(),
            "antecedentes": self.t_antecedentes.get("1.0","end").strip(),
            "alergias": self.t_alergias.get("1.0","end").strip(),
            "meds_em_uso": self.t_meds.get("1.0","end").strip(),
            "exame_fisico": self.t_exame.get("1.0","end").strip(),
            "vitals": {
                "pa": self.e_pa.get().strip(),
                "fc": self.e_fc.get().strip(),
                "fr": self.e_fr.get().strip(),
                "temp": self.e_temp.get().strip(),
                "spo2": self.e_spo2.get().strip(),
                "peso": self.e_peso.get().strip(),
                "altura": self.e_alt.get().strip(),
                "imc": self.e_imc.get().strip(),
            },
            "conduta": self.t_conduta.get("1.0","end").strip(),
            "medicamentos": self.t_meds_receita.get("1.0","end").strip(),
            "ts": datetime.now().isoformat(timespec="seconds")
        }
        record = {"sus": sus, "nome": nome}
        self.store.save_visit(record, visita)
        messagebox.showinfo("Salvo", "Atendimento salvo com sucesso.")

    def _suggest_ai(self):
        if not lic.is_valid():
            messagebox.showerror("Validade", "Função de IA bloqueada: executável vencido.")
            return
        sus  = self.e_sus.get().strip()
        nome = self.e_nome.get().strip()
        if not sus or not nome:
            messagebox.showwarning("Campos obrigatórios", "Preencha SUS e Nome.")
            return

        ctx = {
            "sus": sus,
            "nome": nome,
            "hda": self.t_hda.get("1.0","end").strip(),
            "antecedentes": self.t_antecedentes.get("1.0","end").strip(),
            "alergias": self.t_alergias.get("1.0","end").strip(),
            "meds_em_uso": self.t_meds.get("1.0","end").strip(),
            "exame_fisico": self.t_exame.get("1.0","end").strip(),
            "vitals": {
                "pa": self.e_pa.get().strip(),
                "fc": self.e_fc.get().strip(),
                "fr": self.e_fr.get().strip(),
                "temp": self.e_temp.get().strip(),
                "spo2": self.e_spo2.get().strip(),
                "peso": self.e_peso.get().strip(),
                "altura": self.e_alt.get().strip(),
                "imc": self.e_imc.get().strip(),
            },
        }
        hints = self.ai.suggest_diagnoses(ctx)
        if not hints:
            messagebox.showwarning("IA", "Não foi possível obter sugestões agora.")
            return
        messagebox.showinfo("Sugestões da IA", "\n".join(hints[:12]))

    def _suggest_rx(self):
        if not lic.is_valid():
            messagebox.showerror("Validade", "Função de IA bloqueada: executável vencido.")
            return
        sus  = self.e_sus.get().strip()
        nome = self.e_nome.get().strip()
        if not sus or not nome:
            messagebox.showwarning("Campos obrigatórios", "Preencha SUS e Nome.")
            return

        ctx = {
            "sus": sus, "nome": nome,
            "hda": self.t_hda.get("1.0","end").strip(),
            "antecedentes": self.t_antecedentes.get("1.0","end").strip(),
            "alergias": self.t_alergias.get("1.0","end").strip(),
            "exame_fisico": self.t_exame.get("1.0","end").strip(),
            "vitals": {
                "pa": self.e_pa.get().strip(), "fc": self.e_fc.get().strip(),
                "fr": self.e_fr.get().strip(), "temp": self.e_temp.get().strip(),
                "spo2": self.e_spo2.get().strip(), "peso": self.e_peso.get().strip(),
                "altura": self.e_alt.get().strip(), "imc": self.e_imc.get().strip(),
            }
        }
        prompt_base = (
            "Você é um assistente para prescrição na Atenção Básica do SUS no Brasil. "
            "Sugira 2 a 3 opções POSSÍVEIS de medicamentos, SEM diagnosticar, "
            "formato: '- PRINCÍPIO ATIVO — DOSE — POSOLOGIA — DURAÇÃO — OBSERVAÇÕES curtas'. "
            "Use nome genérico. A decisão final é do médico."
        )
        lines = suggest_prescription_via_ai(self.ai, ctx, prompt_base)
        if not lines:
            messagebox.showwarning("IA", "Não foi possível gerar sugestões agora.")
            return
        self.t_meds_receita.delete("1.0","end")
        self.t_meds_receita.insert("1.0", "\n".join(lines))

    # ----------------- Histórico -----------------
    def show_history(self):
        self.clear_content()
        f = ttk.Frame(self.content, padding=6); f.pack(expand=True, fill=tk.BOTH)
        f.columnconfigure(1, weight=1); f.rowconfigure(2, weight=1); f.rowconfigure(4, weight=1)

        ttk.Label(f, text="SUS do paciente").grid(row=0, column=0, sticky="w")
        e_sus = ttk.Entry(f); e_sus.grid(row=0, column=1, sticky="ew", padx=8)
        def do_load():
            sus = e_sus.get().strip()
            rec = self.store.get_patient(sus)
            tv.delete(*tv.get_children()); txt.delete("1.0","end")
            if not rec:
                messagebox.showwarning("Histórico", "Paciente não encontrado.")
                return
            for i, v in enumerate(rec.get("visitas", [])):
                ts = v.get("ts","—")
                base = v.get("hda","") or v.get("medicamentos","") or v.get("conduta","") or ""
                resumo = (base[:60] + "…") if len(base) > 60 else base
                if v.get("interpretacao_exame"):
                    resumo = "🧪 " + (resumo or "Interpretação de exame anexada")
                tv.insert("", "end", iid=str(i), values=(ts, resumo))
            txt.insert("1.0", f"Paciente: {rec.get('nome','')} — SUS {rec.get('sus','')}\nTotal de visitas: {len(rec.get('visitas',[]))}")
        ttk.Button(f, text="Carregar", command=do_load).grid(row=0, column=2, padx=4)

        cols = ("Data/Hora", "Resumo")
        tv = ttk.Treeview(f, columns=cols, show="headings", height=10)
        for c in cols: tv.heading(c, text=c)
        tv.grid(row=2, column=0, columnspan=3, sticky="nsew", pady=(8,6))
        vsb = ttk.Scrollbar(f, orient="vertical", command=tv.yview); tv.configure(yscroll=vsb.set)
        vsb.grid(row=2, column=3, sticky="ns", pady=(8,6))

        ttk.Label(f, text="Detalhes da visita").grid(row=3, column=0, sticky="w", pady=(6,2))
        txt = tk.Text(f, height=10); txt.grid(row=4, column=0, columnspan=3, sticky="nsew")

        def on_sel(_evt=None):
            sel = tv.selection()
            if not sel: return
            try:
                idx = int(sel[0])
            except Exception:
                return
            rec = self.store.get_patient(e_sus.get().strip())
            if not rec: return
            visitas = rec.get("visitas", [])
            if idx < 0 or idx >= len(visitas): return
            v = visitas[idx]
            vit = v.get("vitals", {}) or {}
            texto = [
                f"Data/Hora: {v.get('ts','—')}",
                f"HDA: {v.get('hda','')}",
                f"Antecedentes: {v.get('antecedentes','')}",
                f"Alergias: {v.get('alergias','')}",
                f"Medicamentos em uso: {v.get('meds_em_uso','')}",
                f"Exame físico: {v.get('exame_fisico','')}",
                "Sinais vitais: "
                f"PA {vit.get('pa','')}  FC {vit.get('fc','')}  FR {vit.get('fr','')}  "
                f"T {vit.get('temp','')}  SpO2 {vit.get('spo2','')}  Peso {vit.get('peso','')}  "
                f"Altura {vit.get('altura','')}  IMC {vit.get('imc','')}",
                f"Conduta/Orientações: {v.get('conduta','')}",
                *([
                    "— Interpretação de Exame —",
                    f"Tipo: {v.get('exam_type','')}",
                    f"Pergunta: {v.get('exam_question','')}",
                    "Dados do exame:",
                    v.get('exam_data',''),
                    "Dados clínicos:",
                    v.get('exam_clinical',''),
                    "Resultado (IA):",
                    v.get('interpretacao_exame',''),
                ] if v.get('interpretacao_exame') else []),
                "Medicamentos (para receita):",
                v.get("medicamentos",""),
            ]
            txt.delete("1.0","end"); txt.insert("1.0", "\n\n".join(texto))
        tv.bind("<<TreeviewSelect>>", on_sel)

    # ----------------- Documentos (PDF + Laudo IA) -----------------
    def show_documents(self):
        self.clear_content()
        f = ttk.Frame(self.content); f.pack(expand=True, fill=tk.BOTH)

        ttk.Label(f, text="SUS do paciente").grid(row=0, column=0, sticky="w")
        sus_e = ttk.Entry(f); sus_e.grid(row=0, column=1, sticky="ew", padx=8)
        ttk.Button(f, text="Carregar", command=lambda: self._load_patient(sus_e)).grid(row=0, column=2, padx=4)
        f.columnconfigure(1, weight=1)

        ttk.Button(f, text="Gerar Atestado (PDF)", command=lambda: self._gen_doc_pdf("atestado")).grid(row=1, column=1, sticky="w", pady=6)
        ttk.Button(f, text="Gerar Receita (PDF)",  command=lambda: self._gen_doc_pdf("receita")).grid(row=2, column=1, sticky="w", pady=6)

        laudo_box = ttk.LabelFrame(f, text="Laudo (IA)")
        laudo_box.grid(row=3, column=0, columnspan=3, sticky="nsew", pady=(16,8))
        ttk.Label(laudo_box, text="Descreva o modelo do laudo (ex.: 'Laudo para afastamento por 7 dias').").pack(anchor="w", padx=6, pady=(6,0))
        self.laudo_prompt = tk.Text(laudo_box, height=6)
        self.laudo_prompt.pack(fill=tk.BOTH, expand=True, padx=6, pady=6)
        ttk.Button(laudo_box, text="Gerar Laudo (PDF)", command=self._gen_laudo_pdf).pack(anchor="e", padx=6, pady=(0,6))

        f.rowconfigure(3, weight=1)

    def _load_patient(self, sus_e):
        rec = self.store.get_patient(sus_e.get().strip())
        if not rec:
            messagebox.showwarning("Não encontrado", "Paciente não localizado."); return
        visitas = rec.get("visitas") or []
        vis = visitas[0] if visitas else {}
        self._last_doc_ctx = (rec, vis)
        messagebox.showinfo("OK", f"Carregado: {rec.get('nome')} — registros: {len(visitas)}")

    def _gen_doc_pdf(self, kind: str):
        if not getattr(self, "_last_doc_ctx", None):
            messagebox.showwarning("Dados", "Carregue paciente antes (botão Carregar)."); return
        rec, vis = self._last_doc_ctx
        if kind == "atestado":
            out = generate_atestado_pdf(rec, vis, out_dir="saida")
        else:
            out = generate_receita_pdf(rec, vis, out_dir="saida")
        messagebox.showinfo("Gerado", f"PDF salvo em:\n{out}")

    def _gen_laudo_pdf(self):
        if not getattr(self, "_last_doc_ctx", None):
            messagebox.showwarning("Dados", "Carregue paciente antes (botão Carregar)."); return
        if not lic.is_valid():
            messagebox.showerror("Validade", "Função de IA bloqueada: executável vencido."); return

        prompt = self.laudo_prompt.get("1.0","end").strip()
        if not prompt:
            messagebox.showwarning("IA", "Descreva o tipo de laudo desejado."); return

        rec, vis = self._last_doc_ctx
        ctx = {
            "nome": rec.get("nome"), "sus": rec.get("sus"),
            "hda": (vis.get("hda","") if isinstance(vis, dict) else ""),
            "exame_fisico": (vis.get("exame_fisico","") if isinstance(vis, dict) else ""),
        }

        base = [
            "Elabore um LAUDO MÉDICO objetivo para atenção básica.",
            "Inclua: Identificação do paciente; Contexto/achados relevantes; Conclusão; Recomendações.",
            f"Tipo de laudo solicitado: {prompt}",
        ]

        ia_parts = self.ai.suggest_diagnoses(ctx)
        laudo_text = f"Paciente: {ctx['nome']} — SUS {ctx['sus']}\n\n" + "\n".join(base) + "\n\n" + "\n".join(ia_parts)

        out = generate_laudo_pdf(rec, laudo_text, out_dir="saida")
        messagebox.showinfo("Gerado", f"PDF salvo em:\n{out}")

    # ----------------- Interpretação de Exame (IA) -----------------
    def show_exam_ai(self):
        self.clear_content()
        f = ttk.Frame(self.content, padding=10); f.pack(expand=True, fill=tk.BOTH)
        f.columnconfigure(1, weight=1); f.rowconfigure(7, weight=1)

        ttk.Label(f, text="SUS do paciente").grid(row=0, column=0, sticky="w")
        self.e_exam_sus = ttk.Entry(f); self.e_exam_sus.grid(row=0, column=1, sticky="ew", padx=6, pady=2)
        ttk.Label(f, text="Nome do paciente").grid(row=1, column=0, sticky="w")
        self.e_exam_nome = ttk.Entry(f); self.e_exam_nome.grid(row=1, column=1, sticky="ew", padx=6, pady=2)

        ttk.Label(f, text="Tipo de exame").grid(row=2, column=0, sticky="w")
        self.e_exam_type = ttk.Entry(f); self.e_exam_type.grid(row=2, column=1, sticky="ew", padx=6, pady=2)

        ttk.Label(f, text="Dados do exame (cole resultados/descrição)").grid(row=3, column=0, sticky="nw")
        self.t_exam_data = tk.Text(f, height=10); self.t_exam_data.grid(row=3, column=1, sticky="nsew", padx=6, pady=2)

        ttk.Label(f, text="Dados clínicos (opcional)").grid(row=4, column=0, sticky="nw")
        self.t_exam_clinical = tk.Text(f, height=5); self.t_exam_clinical.grid(row=4, column=1, sticky="ew", padx=6, pady=2)

        ttk.Label(f, text="Pergunta específica (opcional)").grid(row=5, column=0, sticky="w")
        self.e_exam_question = ttk.Entry(f); self.e_exam_question.grid(row=5, column=1, sticky="ew", padx=6, pady=2)

        btns = ttk.Frame(f); btns.grid(row=6, column=1, sticky="e", pady=(6,4))
        ttk.Button(btns, text="Interpretar (IA)", command=self._interpret_exam).pack(side=tk.LEFT, padx=6)
        ttk.Button(btns, text="Salvar no histórico", command=self._save_exam_to_history).pack(side=tk.LEFT, padx=6)
        ttk.Button(btns, text="Copiar resultado", command=self._copy_exam_result).pack(side=tk.LEFT)

        ttk.Label(f, text="Resultado (IA)").grid(row=7, column=0, sticky="nw", pady=(6,2))
        self.t_exam_result = tk.Text(f, height=12); self.t_exam_result.grid(row=7, column=1, sticky="nsew", padx=6)

    def _interpret_exam(self):
        if not lic.is_valid():
            messagebox.showerror("Validade", "Função de IA bloqueada: executável vencido.")
            return

        tipo = self.e_exam_type.get().strip() if hasattr(self, "e_exam_type") else ""
        dados = self.t_exam_data.get("1.0","end").strip() if hasattr(self, "t_exam_data") else ""
        clin  = self.t_exam_clinical.get("1.0","end").strip() if hasattr(self, "t_exam_clinical") else ""
        q     = self.e_exam_question.get().strip() if hasattr(self, "e_exam_question") else ""

        if not dados and not tipo:
            messagebox.showwarning("Interpretação", "Informe ao menos o tipo de exame ou cole os dados.")
            return

        prompt = (
            "Você é um assistente clínico na atenção básica do SUS no Brasil.\n"
            "Interprete o exame de forma objetiva e didática para o médico.\n"
            "Estruture a resposta SEMPRE nos blocos: "
            "1) Resumo do achado; 2) Interpretação diagnóstica; "
            "3) Condutas sugeridas (se aplicável); 4) Alertas/vermelhos; "
            "5) Plano terapêutico inicial baseado em protocolos da APS/SUS (medidas não farmacológicas, "
            "classes de fármacos de primeira linha com posologia sugerida quando apropriado, duração e acompanhamento). "
            "Se houver contraindicações, cite alternativas. Seja conciso e mencione que a decisão final é do médico.\n"
        )

        user = (
            f"Tipo de exame: {tipo}\n\n"
            f"Resultados/descrição:\n{dados}\n\n"
            f"Dados clínicos relevantes:\n{clin}\n\n"
            f"Pergunta específica: {q}\n"
        )

        text = ""
        error_msg = ""
        try:
            client = self.ai.client
            model = getattr(self.ai, "model", None) or "gpt-4o-mini"
            try:
                resp = client.chat.completions.create(
                    model=model,
                    messages=[
                        {"role":"system","content": prompt},
                        {"role":"user","content": user}
                    ],
                    temperature=0.2,
                )
                text = resp.choices[0].message.content.strip()
            except Exception as e1:
                try:
                    resp = client.responses.create(
                        model=model,
                        input=[
                            {"role":"system","content": prompt},
                            {"role":"user","content": user}
                        ],
                        temperature=0.2,
                    )
                    text = getattr(resp, "output_text", "") or ""
                    if not text:
                        for item in getattr(resp, "output", []) or []:
                            for c in getattr(item, "content", []) or []:
                                if getattr(c, "type", "") == "output_text" and getattr(c, "text", ""):
                                    text += c.text
                        text = text.strip()
                except Exception as e2:
                    error_msg = f"{e1}\n\n{e2}"
        except Exception as e:
            error_msg = str(e)

        if not text:
            if error_msg:
                messagebox.showerror("IA - erro", f"Falha ao contatar o modelo.\n\n{error_msg}")
            else:
                messagebox.showwarning("IA", "Não foi possível interpretar no momento.")
            return

        # Persistir interpretação junto com HDA do paciente
        try:
            sus_save = self.e_exam_sus.get().strip() if hasattr(self, "e_exam_sus") else ""
            nome_save = self.e_exam_nome.get().strip() if hasattr(self, "e_exam_nome") else ""
            if sus_save and nome_save:
                # tentar anexar à última visita
                updated = self.store.update_last_visit(sus_save, {
                    "interpretacao_exame": text,
                    "exam_type": tipo,
                    "exam_data": dados,
                    "exam_clinical": clin,
                    "exam_question": q
                })
                if not updated:
                    # Se não houver visita anterior, cria nova preservando HDA mais recente
                    last_hda = ""
                    rec = self.store.get_patient(sus_save)
                    if rec and isinstance(rec.get("visitas"), list) and rec["visitas"]:
                        for v in reversed(rec["visitas"]):
                            if isinstance(v, dict) and v.get("hda"):
                                last_hda = v.get("hda", "")
                                break
                    visita = {
                        "hda": last_hda,
                        "exam_type": tipo,
                        "exam_data": dados,
                        "exam_clinical": clin,
                        "exam_question": q,
                        "interpretacao_exame": text
                    }
                    self.store.save_visit({"sus": sus_save, "nome": nome_save}, visita)
        except Exception:
            pass

        self.t_exam_result.delete("1.0","end")
        self.t_exam_result.insert("1.0", text)
        try:
            messagebox.showinfo("Interpretação", "Interpretação anexada à última visita do paciente.")
        except Exception:
            pass

    def _save_exam_to_history(self):
        """Salva/Anexa a interpretação no histórico usando os campos atuais (manual)."""
        try:
            sus  = self.e_exam_sus.get().strip()
            nome = self.e_exam_nome.get().strip()
            if not sus or not nome:
                messagebox.showwarning("Dados", "Informe SUS e Nome do paciente."); return

            tipo = self.e_exam_type.get().strip()
            dados = self.t_exam_data.get("1.0","end").strip()
            clin  = self.t_exam_clinical.get("1.0","end").strip()
            q     = self.e_exam_question.get().strip()
            text  = self.t_exam_result.get("1.0","end").strip()

            if not (text or dados or tipo):
                messagebox.showwarning("Salvar", "Preencha ao menos o tipo de exame, dados ou resultado para salvar.")
                return

            updated = self.store.update_last_visit(sus, {
                "interpretacao_exame": text,
                "exam_type": tipo,
                "exam_data": dados,
                "exam_clinical": clin,
                "exam_question": q
            })
            if not updated:
                last_hda = ""
                rec = self.store.get_patient(sus)
                if rec and isinstance(rec.get("visitas"), list):
                    for v in reversed(rec["visitas"]):
                        if isinstance(v, dict) and v.get("hda"):
                            last_hda = v.get("hda", "")
                            break
                visita = {
                    "hda": last_hda,
                    "exam_type": tipo,
                    "exam_data": dados,
                    "exam_clinical": clin,
                    "exam_question": q,
                    "interpretacao_exame": text
                }
                self.store.save_visit({"sus": sus, "nome": nome}, visita)

            messagebox.showinfo("Histórico", "Interpretação salva no histórico do paciente.")
        except Exception as e:
            messagebox.showerror("Salvar", f"Erro ao salvar interpretação:\n{e}")

    def _copy_exam_result(self):
        try:
            txt = self.t_exam_result.get("1.0","end").strip()
            if not txt:
                return
            self.clipboard_clear()
            self.clipboard_append(txt)
            messagebox.showinfo("Copiado", "Resultado copiado para a área de transferência.")
        except Exception:
            pass

    # ----------------- Pediatria / Puericultura -----------------
    def show_peds(self):
        self.clear_content()
        f = ttk.Frame(self.content, padding=10); f.pack(expand=True, fill=tk.BOTH)
        f.columnconfigure(0, weight=1); f.columnconfigure(1, weight=1)
        f.rowconfigure(6, weight=1)

        # Dados principais
        box = ttk.LabelFrame(f, text="Dados da Criança"); box.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0,8))
        ttk.Label(box, text="Data de nascimento (DD/MM/AAAA)").grid(row=0, column=0, sticky="w", padx=6, pady=4)
        self.e_p_dob = ttk.Entry(box, width=16); self.e_p_dob.grid(row=0, column=1, sticky="w", padx=6, pady=4)
        ttk.Label(box, text="Peso (kg)").grid(row=1, column=0, sticky="w", padx=6, pady=4)
        self.e_p_peso = ttk.Entry(box, width=10); self.e_p_peso.grid(row=1, column=1, sticky="w", padx=6, pady=4)
        ttk.Label(box, text="Altura/Comprimento (cm)").grid(row=2, column=0, sticky="w", padx=6, pady=4)
        self.e_p_alt = ttk.Entry(box, width=10); self.e_p_alt.grid(row=2, column=1, sticky="w", padx=6, pady=4)
        ttk.Label(box, text="Perímetro Cefálico (cm)").grid(row=3, column=0, sticky="w", padx=6, pady=4)
        self.e_p_pc = ttk.Entry(box, width=10); self.e_p_pc.grid(row=3, column=1, sticky="w", padx=6, pady=4)

        col2 = ttk.LabelFrame(f, text="Cálculos"); col2.grid(row=1, column=0, sticky="nsew", padx=(0,8))
        col3 = ttk.LabelFrame(f, text="Doses (mg/kg) e Soluções"); col3.grid(row=1, column=1, sticky="nsew")

        # Coluna: Cálculos
        ttk.Label(col2, text="Idade (automática)").grid(row=0, column=0, sticky="w", padx=6, pady=(6,2))
        self.l_p_idade = ttk.Label(col2, text="—"); self.l_p_idade.grid(row=0, column=1, sticky="w", padx=6)

        ttk.Button(col2, text="Calcular idade e IMC", command=self._p_calc_age_imc).grid(row=1, column=1, sticky="e", padx=6, pady=4)

        ttk.Label(col2, text="IMC (kg/m²)").grid(row=2, column=0, sticky="w", padx=6, pady=2)
        self.l_p_imc = ttk.Label(col2, text="—"); self.l_p_imc.grid(row=2, column=1, sticky="w", padx=6)

        ttk.Separator(col2).grid(row=3, column=0, columnspan=2, sticky="ew", pady=6)
        ttk.Label(col2, text="Manutenção hídrica (Holliday-Segar)").grid(row=4, column=0, columnspan=2, sticky="w", padx=6)
        self.l_p_h2o = ttk.Label(col2, text="—"); self.l_p_h2o.grid(row=5, column=0, columnspan=2, sticky="w", padx=6, pady=2)

        ttk.Separator(col2).grid(row=6, column=0, columnspan=2, sticky="ew", pady=6)
        ttk.Label(col2, text="Faixas de referência (PA, FC, FR, T°, SpO2) por idade").grid(row=7, column=0, columnspan=2, sticky="w", padx=6)
        self.t_p_refs = tk.Text(col2, height=10); self.t_p_refs.grid(row=8, column=0, columnspan=2, sticky="nsew", padx=6, pady=4)

        col2.rowconfigure(8, weight=1)

        # Coluna: Doses
        row = 0
        ttk.Label(col3, text="Fármaco (pré-ajustes rápidos)").grid(row=row, column=0, sticky="w", padx=6, pady=(6,2))
        self.cb_p_rx = ttk.Combobox(col3, values=[
            "Paracetamol 10–15 mg/kg VO 6/6–8/8h",
            "Ibuprofeno 5–10 mg/kg VO 6/6–8/8h (>6m)",
            "Dipirona 10–15 mg/kg VO/EV 6/6–8/8h",
            "Amoxicilina 50 mg/kg/dia VO 8/8–12/12h",
            "Azitromicina 10 mg/kg (D1), 5 mg/kg (D2–5)",
        ])
        self.cb_p_rx.grid(row=row, column=1, sticky="ew", padx=6, pady=(6,2))
        row += 1

        ttk.Label(col3, text="Dose (mg/kg)").grid(row=row, column=0, sticky="w", padx=6, pady=2)
        self.e_p_mgkg = ttk.Entry(col3, width=10); self.e_p_mgkg.grid(row=row, column=1, sticky="w", padx=6, pady=2)
        row += 1

        ttk.Label(col3, text="Concentração do frasco (mg/mL)").grid(row=row, column=0, sticky="w", padx=6, pady=2)
        self.e_p_mgml = ttk.Entry(col3, width=10); self.e_p_mgml.grid(row=row, column=1, sticky="w", padx=6, pady=2)
        row += 1

        ttk.Label(col3, text="Volume por dose (mL)").grid(row=row, column=0, sticky="w", padx=6, pady=2)
        self.l_p_vol = ttk.Label(col3, text="—"); self.l_p_vol.grid(row=row, column=1, sticky="w", padx=6, pady=2)
        row += 1

        ttk.Button(col3, text="Calcular dose/volume", command=self._p_calc_dose).grid(row=row, column=1, sticky="e", padx=6, pady=6)

        # Regras/avisos
        help_box = ttk.LabelFrame(f, text="Observações e Boas Práticas"); help_box.grid(row=2, column=0, columnspan=2, sticky="ew", pady=(8,0))
        ttk.Label(help_box, text=(
            "- Ajuste SEMPRE à clínica e protocolos locais.\n"
            "- Verifique apresentação comercial real do frasco (mg/mL) antes de prescrever.\n"
            "- Antitérmicos: evitar ibuprofeno em <6 meses; avaliar risco de desidratação.\n"
            "- Manutenção hídrica (Holliday-Segar/débito 4-2-1): 4 mL/kg/h (0–10kg), 2 mL/kg/h (10–20kg), 1 mL/kg/h (>20kg).\n"
            "- Hipotensão (estimativa): PAS mínima ≈ 70 + 2×idade(anos)."
        )).pack(fill=tk.X, padx=8, pady=6)

        # Preenche refs
        self._p_fill_refs()

    def _p_parse_float(self, e):
        try:
            return float(e.get().replace(",", ".").strip())
        except Exception:
            return None

    def _p_calc_age_imc(self):
        from datetime import datetime as _dt
        dob_s = (self.e_p_dob.get() or "").strip()
        peso = self._p_parse_float(self.e_p_peso)
        alt_cm = self._p_parse_float(self.e_p_alt)

        # idade
        idade_txt = "—"
        try:
            d, m, a = dob_s.split("/")
            dob = _dt(int(a), int(m), int(d))
            today = _dt.today()
            years = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            months = (today.year - dob.year) * 12 + (today.month - dob.month) - (1 if today.day < dob.day else 0)
            idade_txt = f"{years} ano(s) — {months} mês(es)"
        except Exception:
            idade_txt = "Data inválida"

        self.l_p_idade.config(text=idade_txt)

        # IMC
        if peso is not None and alt_cm is not None and alt_cm > 0:
            alt_m = alt_cm/100.0
            imc = peso / (alt_m*alt_m)
            self.l_p_imc.config(text=f"{imc:.1f}")
        else:
            self.l_p_imc.config(text="—")

        # Manutenção hídrica (Holliday-Segar 4-2-1)
        if peso is not None:
            ml_h = 0.0
            if peso <= 10:
                ml_h = 4 * peso
            elif peso <= 20:
                ml_h = 4*10 + 2*(peso-10)
            else:
                ml_h = 4*10 + 2*10 + 1*(peso-20)
            self.l_p_h2o.config(text=f"≈ {ml_h:.0f} mL/h • {ml_h*24:.0f} mL/dia")
        else:
            self.l_p_h2o.config(text="—")

    def _p_calc_dose(self):
        peso = self._p_parse_float(self.e_p_peso)
        mgkg = self._p_parse_float(self.e_p_mgkg)
        mgml = self._p_parse_float(self.e_p_mgml)
        if peso is None or mgkg is None or mgml is None or mgml <= 0:
            messagebox.showwarning("Cálculo", "Informe peso, dose (mg/kg) e concentração (mg/mL).")
            return
        mg = mgkg * peso
        vol = mg / mgml
        self.l_p_vol.config(text=f"{vol:.2f} mL por dose")

    def _p_fill_refs(self):
        refs = [
            "💓 FAIXAS DE REFERÊNCIA (aprox.):",
            "Neonato (0–28d):  FC 100–205 • FR 30–53 • T° 36.5–37.5",
            "Lactente (1–12m): FC 100–190 • FR 24–38",
            "Pré-escolar (1–5a): FC 80–140 • FR 22–34",
            "Escolar (6–12a):   FC 70–120 • FR 18–30",
            "Adolescente:       FC 60–100 • FR 12–16",
            "SpO2 normal em ar ambiente: ≥ 95%",
            "Estimativa de PAS mínima (hipotensão): 70 + 2×idade(anos)",
        ]
        self.t_p_refs.delete("1.0","end")
        self.t_p_refs.insert("1.0", "\n".join(refs))

    # ----------------- Dados do Médico -----------------
    def show_doctor(self):
        self.clear_content()
        f = ttk.Frame(self.content); f.pack(expand=True, fill=tk.BOTH)

        ttk.Label(f, text="Validade do executável").grid(row=0, column=0, sticky="w")
        status_l = ttk.Label(f, text=""); status_l.grid(row=0, column=1, sticky="w", padx=8)
        def refresh():
            days = lic.days_left(); ok = lic.is_valid()
            status_l.config(text=(f"ATIVO — {days} dia(s) restantes" if ok else "EXPIRADO"))
        ttk.Button(f, text="Atualizar", command=refresh).grid(row=0, column=2, padx=4)

        ttk.Separator(f).grid(row=1, column=0, columnspan=3, sticky="ew", pady=8)
        ttk.Label(f, text="Dados do Médico (para documentos)").grid(row=2, column=0, sticky="w")

        doc_path = Path("data/doctor.json")
        try:
            doctor = json.loads(doc_path.read_text(encoding="utf-8"))
        except Exception:
            doctor = {"doctor_name":"","crm":"","unit":"","digital_signature":""}

        ttk.Label(f, text="Nome").grid(row=3, column=0, sticky="w"); d_name = ttk.Entry(f, width=48); d_name.grid(row=3, column=1, sticky="w", padx=8); d_name.insert(0, doctor.get("doctor_name",""))
        ttk.Label(f, text="CRM").grid(row=4, column=0, sticky="w"); d_crm = ttk.Entry(f, width=48); d_crm.grid(row=4, column=1, sticky="w", padx=8); d_crm.insert(0, doctor.get("crm",""))
        ttk.Label(f, text="Unidade/UBS").grid(row=5, column=0, sticky="w"); d_unit = ttk.Entry(f, width=48); d_unit.grid(row=5, column=1, sticky="w", padx=8); d_unit.insert(0, doctor.get("unit",""))
        ttk.Label(f, text="Assinatura digital (texto)").grid(row=6, column=0, sticky="w"); d_sig = ttk.Entry(f, width=48); d_sig.grid(row=6, column=1, sticky="w", padx=8); d_sig.insert(0, doctor.get("digital_signature",""))

        def save_doctor():
            data = {"doctor_name": d_name.get().strip(), "crm": d_crm.get().strip(),
                    "unit": d_unit.get().strip(), "digital_signature": d_sig.get().strip()}
            doc_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            messagebox.showinfo("Dados do Médico", "Informações salvas.")
        ttk.Button(f, text="Salvar dados do médico", command=save_doctor).grid(row=7, column=1, sticky="w", pady=6)

        refresh()

    def _update_license_badge(self):
        # Atualiza apenas a status bar agora
        self._update_statusbar()
if __name__ == "__main__":
    App().mainloop()
