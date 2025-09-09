from pathlib import Path
from datetime import datetime
import json

HEADER_IMG = Path("assets/cabecalho_ubs.png")

def _safe(name:str)->str:
    return "".join(ch if ch.isalnum() or ch in "._-" else "_" for ch in name)

def _doctor():
    try:
        d = json.loads(Path("data/doctor.json").read_text(encoding="utf-8"))
    except Exception:
        d = {"doctor_name":"Dr.","crm":"CRM-000000","unit":"UBS"}
    return d

# ---------- PDF (ReportLab) ----------
def _ensure_reportlab():
    try:
        import reportlab  # noqa
    except Exception as e:
        raise RuntimeError("ReportLab não está instalado. Rode: pip install reportlab") from e

def _draw_header(canvas, doc_cfg):
    if HEADER_IMG.exists():
        try:
            canvas.drawImage(str(HEADER_IMG), 40, 770, width=520, height=80,
                             preserveAspectRatio=True, mask='auto')
        except Exception:
            pass

def _draw_footer_sign(canvas, doc_cfg):
    canvas.setFont("Helvetica", 9)
    canvas.drawCentredString(300, 60, "__________________________________")
    canvas.drawCentredString(300, 46, doc_cfg.get("doctor_name",""))
    canvas.drawCentredString(300, 32, doc_cfg.get("crm",""))

def _wrap(text: str, width: int):
    words = str(text or "").split()
    line, out = [], []
    for w in words:
        if sum(len(x) for x in line) + len(line) + len(w) > width:
            out.append(" ".join(line)); line = [w]
        else:
            line.append(w)
    if line: out.append(" ".join(line))
    return out

# ---------- Geração de PDFs ----------
def generate_atestado_pdf(paciente: dict, visita: dict, out_dir: str = "saida") -> str:
    _ensure_reportlab()
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    Path(out_dir).mkdir(parents=True, exist_ok=True)
    nome = paciente.get("nome","Paciente")
    cpf  = paciente.get("cpf","")
    data = datetime.now().strftime("%d/%m/%Y %H:%M")
    doc = _doctor()

    file = Path(out_dir) / f"atestado_{_safe(nome)}_{_safe(cpf)}.pdf"
    c = canvas.Canvas(str(file), pagesize=A4)

    _draw_header(c, doc)
    y = 700
    c.setFont("Helvetica-Bold", 18); c.drawString(40, y, "Atestado Médico"); y -= 20
    c.setFont("Helvetica", 11); c.drawString(40, y, f"Emitido em {data}"); y -= 25

    text = (f"Atesto, para fins de direito, que {nome}, CPF {cpf}, foi atendido nesta unidade. "
            "Recomenda-se repouso por ____ dia(s), a contar desta data.")
    for line in _wrap(text, 110):
        c.drawString(40, y, line); y -= 16

    _draw_footer_sign(c, doc)
    c.showPage(); c.save()
    return str(file)

def generate_receita_pdf(paciente: dict, visita: dict, out_dir: str = "saida") -> str:
    _ensure_reportlab()
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    Path(out_dir).mkdir(parents=True, exist_ok=True)
    nome = paciente.get("nome","Paciente")
    cpf  = paciente.get("cpf","")
    data = datetime.now().strftime("%d/%m/%Y %H:%M")
    doc = _doctor()

    medicamentos = visita.get("medicamentos","(preencha no sistema)")
    orientacoes  = visita.get("conduta","")

    file = Path(out_dir) / f"receita_{_safe(nome)}_{_safe(cpf)}.pdf"
    c = canvas.Canvas(str(file), pagesize=A4)

    _draw_header(c, doc)
    y = 700
    c.setFont("Helvetica-Bold", 18); c.drawString(40, y, "RECEITUÁRIO"); y -= 22
    c.setFont("Helvetica", 10); c.drawString(40, y, "PRESCREVER PELO NOME GENÉRICO EM CUMPRIMENTO DA LEI 9787/99"); y -= 20
    c.setFont("Helvetica", 11); c.drawString(40, y, f"Paciente: {nome} — CPF {cpf}"); y -= 18
    c.setFont("Helvetica", 11); c.drawString(40, y, f"Data: {datetime.now().strftime('%d/%m/%Y')} — Jandira"); y -= 22

    c.setFont("Helvetica-Bold", 12); c.drawString(40, y, "Medicamentos:"); y -= 16
    c.setFont("Helvetica", 11)
    for line in _wrap(medicamentos, 110):
        c.drawString(40, y, line); y -= 16
    y -= 8
    c.setFont("Helvetica-Bold", 12); c.drawString(40, y, "Orientações:"); y -= 16
    c.setFont("Helvetica", 11)
    for line in _wrap(orientacoes, 110):
        c.drawString(40, y, line); y -= 16

    _draw_footer_sign(c, doc)
    c.showPage(); c.save()
    return str(file)

def generate_laudo_pdf(paciente: dict, laudo_texto: str, out_dir: str = "saida") -> str:
    _ensure_reportlab()
    from reportlab.lib.pagesizes import A4
    from reportlab.pdfgen import canvas

    Path(out_dir).mkdir(parents=True, exist_ok=True)
    nome = paciente.get("nome","Paciente")
    cpf  = paciente.get("cpf","")
    doc = _doctor()

    file = Path(out_dir) / f"laudo_{_safe(nome)}_{_safe(cpf)}.pdf"
    c = canvas.Canvas(str(file), pagesize=A4)

    _draw_header(c, doc)
    y = 700
    c.setFont("Helvetica-Bold", 18); c.drawString(40, y, "LAUDO MÉDICO"); y -= 26
    c.setFont("Helvetica", 11); c.drawString(40, y, f"Paciente: {nome} — CPF {cpf}"); y -= 22

    c.setFont("Helvetica", 11)
    for line in _wrap(laudo_texto, 110):
        c.drawString(40, y, line); y -= 16

    _draw_footer_sign(c, doc)
    c.showPage(); c.save()
    return str(file)
