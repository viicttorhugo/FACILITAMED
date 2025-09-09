import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from datetime import datetime

# Pasta de saída
OUT_DIR = os.path.join(os.path.dirname(__file__), "data")

def _header(elems, doctor):
    styles = getSampleStyleSheet()
    title = f"<b>{doctor.get('unidade','Unidade de Saúde')}</b><br/>{doctor.get('nome','Médico(a)')} — CRM {doctor.get('crm','')}"
    elems.append(Paragraph(title, styles['Title']))
    elems.append(Spacer(1, 12))

def gerar_atestado(doctor: dict, patient: dict):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"atestado_{patient.get('nome','paciente')}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    elems = []
    _header(elems, doctor)
    texto = f"Atesto, para os devidos fins, que {patient.get('nome','o(a) paciente')} esteve em atendimento nesta data ({datetime.now().strftime('%d/%m/%Y')})."
    elems.append(Paragraph(texto, styles['BodyText']))
    doc.build(elems)
    return path

def gerar_receita(doctor: dict, patient: dict, medicamentos: str):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"receita_{patient.get('nome','paciente')}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    elems = []
    _header(elems, doctor)
    elems.append(Paragraph("<b>Receita Médica</b>", styles['Heading2']))
    for line in medicamentos.splitlines():
        if line.strip():
            elems.append(Paragraph(f"• {line.strip()}", styles['BodyText']))
    doc.build(elems)
    return path

def gerar_laudo_ia(doctor: dict, patient: dict, laudo_texto: str):
    os.makedirs(OUT_DIR, exist_ok=True)
    path = os.path.join(OUT_DIR, f"laudo_{patient.get('nome','paciente')}.pdf")
    doc = SimpleDocTemplate(path, pagesize=A4)
    styles = getSampleStyleSheet()
    elems = []
    _header(elems, doctor)
    elems.append(Paragraph("<b>Laudo (IA)</b>", styles['Heading2']))
    for para in laudo_texto.split("\n"):
        if para.strip():
            elems.append(Paragraph(para.strip(), styles['BodyText']))
            elems.append(Spacer(1, 8))
    doc.build(elems)
    return path
