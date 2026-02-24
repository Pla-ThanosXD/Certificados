import os
import base64
from flask import Flask, request, jsonify
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import TableStyle
from PyPDF2 import PdfReader, PdfWriter

app = Flask(__name__)

SECRET_TOKEN = os.environ.get("SECRET_TOKEN")

@app.route("/generar", methods=["POST"])
def generar():

    
    auth = request.headers.get("Authorization")
    if auth != f"Bearer {SECRET_TOKEN}":
        return "Unauthorized", 401

    data = request.json

    cedula = data["cedula"]
    nombre = data["nombre"]
    codigo = data["codigo"]
    conceptos = data["conceptos"]

    filename = f"{cedula}.pdf"

    # 📄 Crear PDF
    doc = SimpleDocTemplate(filename, pagesize=letter)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>CERTIFICADO DE AUXILIOS</b>", styles["Title"]))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(f"Nombre: {nombre}", styles["Normal"]))
    elements.append(Paragraph(f"Cédula: {cedula}", styles["Normal"]))
    elements.append(Paragraph(f"Código Trabajador: {codigo}", styles["Normal"]))
    elements.append(Spacer(1, 20))

    table_data = [["Nombre Concepto", "Valor"]]

    total = 0
    for c in conceptos:
        total += float(c["valor"])
        table_data.append([
            c["nombre_concepto"],
            f"${float(c['valor']):,.0f}"
        ])

    table_data.append(["TOTAL", f"${total:,.0f}"])

    table = Table(table_data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (-1,0), colors.grey),
        ("GRID", (0,0), (-1,-1), 1, colors.black),
    ]))

    elements.append(table)
    doc.build(elements)

    # 🔐 Proteger PDF con contraseña = cédula
    reader = PdfReader(filename)
    writer = PdfWriter()

    for page in reader.pages:
        writer.add_page(page)

    writer.encrypt(cedula)

    protected_name = f"{cedula}_protected.pdf"
    with open(protected_name, "wb") as f:
        writer.write(f)

    # Convertir a base64
    with open(protected_name, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()

    os.remove(filename)
    os.remove(protected_name)

    return jsonify({"pdf_base64": encoded})


if __name__ == "__main__":
    app.run(debug=True)
