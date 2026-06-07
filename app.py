from flask import Flask, render_template, request, jsonify, make_response
from flask_login import LoginManager, login_required, current_user
from ontology import query_disease, get_all_diseases, search_by_symptoms, get_all_symptoms
from functools import lru_cache
from models import db, User, SearchHistory, Appointment, MedicineReminder
from auth import auth
from doctor import doctor
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
from reportlab.lib.units import cm
import io
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'medassist-secret-2024'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///medassist.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'

app.register_blueprint(auth)
app.register_blueprint(doctor)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

DISEASE_META = {
    "Diabetes": {"icon": "🩸", "specialty": "Endocrinology"},
    "Hypertension": {"icon": "❤️", "specialty": "Cardiology"},
    "Asthma": {"icon": "🫁", "specialty": "Pulmonology"},
    "COVID-19": {"icon": "🦠", "specialty": "Infectious Disease"},
    "Migraine": {"icon": "🧠", "specialty": "Neurology"},
    "Depression": {"icon": "💊", "specialty": "Psychiatry"},
    "Pneumonia": {"icon": "🫁", "specialty": "Pulmonology"},
    "Anemia": {"icon": "🩺", "specialty": "Hematology"},
    "Arthritis": {"icon": "🦴", "specialty": "Rheumatology"},
    "Tuberculosis": {"icon": "🫁", "specialty": "Pulmonology"},
    "Malaria": {"icon": "🦟", "specialty": "Infectious Disease"},
    "Kidney Disease": {"icon": "🫘", "specialty": "Nephrology"},
    "Thyroid Disorder": {"icon": "⚗️", "specialty": "Endocrinology"},
    "Alzheimer": {"icon": "🧠", "specialty": "Neurology"},
    "Cancer": {"icon": "🎗️", "specialty": "Oncology"},
    "Hepatitis B": {"icon": "🟡", "specialty": "Hepatology"},
    "Epilepsy": {"icon": "⚡", "specialty": "Neurology"},
    "Stroke": {"icon": "🧠", "specialty": "Neurology"},
    "Dengue Fever": {"icon": "🦟", "specialty": "Infectious Disease"},
    "Psoriasis": {"icon": "🩹", "specialty": "Dermatology"},
}

@lru_cache(maxsize=50)
def cached_query_disease(disease_name):
    return query_disease(disease_name)

@lru_cache(maxsize=1)
def cached_get_all_diseases():
    return get_all_diseases()

@lru_cache(maxsize=1)
def cached_get_all_symptoms():
    return get_all_symptoms()

@app.route('/')
def index():
    disease_names = cached_get_all_diseases()
    diseases = [{"name": n, "icon": DISEASE_META.get(n, {}).get("icon", "🏥"),
                 "specialty": DISEASE_META.get(n, {}).get("specialty", "General")} for n in disease_names]
    stats = {"diseases": len(diseases), "drugs": 40, "doctors": len(diseases)}
    all_symptoms = cached_get_all_symptoms()
    user_info = None
    if current_user.is_authenticated:
        user_info = {"username": current_user.username, "role": current_user.role}
    return render_template('index.html', diseases=diseases, stats=stats,
                           all_symptoms=all_symptoms, user_info=user_info)

@app.route('/search', methods=['POST'])
def search():
    disease_name = request.json.get('disease', '')
    result = cached_query_disease(disease_name)
    if current_user.is_authenticated:
        try:
            history = SearchHistory(user_id=current_user.id, disease_name=disease_name)
            db.session.add(history)
            db.session.commit()
        except:
            db.session.rollback()
    return jsonify(result)

@app.route('/symptoms', methods=['POST'])
def symptoms():
    data = request.json.get('symptoms', '')
    symptom_list = tuple(s.strip() for s in data.split(',') if s.strip())
    results = search_by_symptoms(symptom_list)
    return jsonify(results)

@app.route('/upload', methods=['POST'])
def upload():
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"})
    file = request.files['file']
    filename = file.filename.lower()
    all_disease_names = cached_get_all_diseases()
    matched_diseases = []
    for name in all_disease_names:
        if any(word in filename for word in name.lower().split()):
            matched_diseases.append(name)
    return jsonify({
        "filename": file.filename,
        "matched_diseases": matched_diseases[:3],
        "message": f"Analyzed: {file.filename}"
    })

@app.route('/book_appointment', methods=['POST'])
def book_appointment():
    data = request.json
    if current_user.is_authenticated:
        try:
            apt = Appointment(
                user_id=current_user.id,
                doctor_name=data.get('doctor', ''),
                disease_name=data.get('disease', ''),
                date=data.get('date', ''),
                time=data.get('time', '')
            )
            db.session.add(apt)
            db.session.commit()
        except:
            db.session.rollback()
    return jsonify({'success': True, 'message': f"Appointment confirmed for {data.get('date')} at {data.get('time')}"})

@app.route('/my_appointments')
@login_required
def my_appointments():
    apts = Appointment.query.filter_by(user_id=current_user.id).order_by(Appointment.created_at.desc()).all()
    return jsonify([{
        'id': a.id,
        'doctor': a.doctor_name,
        'disease': a.disease_name,
        'date': a.date,
        'time': a.time,
        'status': a.status
    } for a in apts])

@app.route('/save_reminder', methods=['POST'])
def save_reminder():
    data = request.json
    if current_user.is_authenticated:
        try:
            rem = MedicineReminder(
                user_id=current_user.id,
                drug_name=data.get('drug', ''),
                disease_name=data.get('disease', ''),
                reminder_time=data.get('time', '')
            )
            db.session.add(rem)
            db.session.commit()
        except:
            db.session.rollback()
    return jsonify({'success': True})

@app.route('/my_reminders')
@login_required
def my_reminders():
    rems = MedicineReminder.query.filter_by(user_id=current_user.id).all()
    return jsonify([{
        'id': r.id,
        'drug': r.drug_name,
        'disease': r.disease_name,
        'time': r.reminder_time
    } for r in rems])

@app.route('/my_history')
@login_required
def my_history():
    history = SearchHistory.query.filter_by(user_id=current_user.id)\
              .order_by(SearchHistory.searched_at.desc()).limit(10).all()
    return jsonify([{
        'disease': h.disease_name,
        'date': h.searched_at.strftime('%Y-%m-%d %H:%M')
    } for h in history])

@app.route('/export_pdf', methods=['POST'])
def export_pdf():
    data = request.json
    disease_name = data.get('disease', 'Unknown')
    description = data.get('description', '')
    severity = data.get('severity', '')
    affected_age = data.get('affected_age', '')
    prevention = data.get('prevention', '')
    symptoms_list = data.get('symptoms', [])
    drugs = data.get('drugs', [])
    doctors = data.get('doctors', [])

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer, pagesize=A4,
        rightMargin=2*cm, leftMargin=2*cm,
        topMargin=2*cm, bottomMargin=2*cm
    )
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph("Smart Medical Assistant", ParagraphStyle('t', parent=styles['Title'], fontSize=20, textColor=colors.HexColor('#1a1a6e'))))
    story.append(Paragraph("Medical Report — Semantic Web Technology", ParagraphStyle('s', parent=styles['Normal'], fontSize=9, textColor=colors.gray)))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#1a1a6e')))
    story.append(Spacer(1, 10))
    story.append(Paragraph(f"Disease: {disease_name}", ParagraphStyle('h', parent=styles['Heading1'], fontSize=15, textColor=colors.HexColor('#1a1a6e'))))
    story.append(Spacer(1, 6))
    story.append(Paragraph(f"Severity: {severity}   |   Affected Age: {affected_age}", ParagraphStyle('m', parent=styles['Normal'], fontSize=9, textColor=colors.gray)))
    story.append(Spacer(1, 8))

    if description:
        story.append(Paragraph("Description", styles['Heading2']))
        story.append(Paragraph(description, styles['Normal']))
        story.append(Spacer(1, 8))

    if symptoms_list:
        story.append(Paragraph("Symptoms", ParagraphStyle('h2g', parent=styles['Heading2'], textColor=colors.HexColor('#2e7d32'))))
        for s in symptoms_list:
            story.append(Paragraph(f"• {s}", styles['Normal']))
        story.append(Spacer(1, 8))

    if drugs:
        story.append(Paragraph("Medications", ParagraphStyle('h2r', parent=styles['Heading2'], textColor=colors.HexColor('#c62828'))))
        drug_data = [['Medication', 'Warning']]
        for d in drugs:
            drug_data.append([str(d.get('name', '')), str(d.get('warning', ''))])
        t = Table(drug_data, colWidths=[8*cm, 9*cm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#1a1a6e')),
            ('TEXTCOLOR', (0,0), (-1,0), colors.white),
            ('FONTNAME', (0,0), (-1,0), 'Helvetica-Bold'),
            ('FONTNAME', (0,1), (-1,-1), 'Helvetica'),
            ('FONTSIZE', (0,0), (-1,-1), 9),
            ('PADDING', (0,0), (-1,-1), 6),
            ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, colors.HexColor('#f5f5f5')]),
            ('GRID', (0,0), (-1,-1), 0.5, colors.lightgrey),
        ]))
        story.append(t)
        story.append(Spacer(1, 8))

    if doctors:
        story.append(Paragraph("Specialist", ParagraphStyle('h2o', parent=styles['Heading2'], textColor=colors.HexColor('#e65100'))))
        for d in doctors:
            story.append(Paragraph(f"• {d}", styles['Normal']))
        story.append(Spacer(1, 8))

    if prevention:
        story.append(Paragraph("Prevention", ParagraphStyle('h2b', parent=styles['Heading2'], textColor=colors.HexColor('#1565c0'))))
        story.append(Paragraph(prevention, styles['Normal']))
        story.append(Spacer(1, 8))

    story.append(HRFlowable(width="100%", thickness=0.5, color=colors.lightgrey))
    story.append(Spacer(1, 6))
    story.append(Paragraph("This report is for informational purposes only. Consult a qualified healthcare professional.",
                            ParagraphStyle('f', parent=styles['Normal'], fontSize=7, textColor=colors.gray)))

    doc.build(story)
    pdf_data = buffer.getvalue()
    buffer.close()

    response = make_response(pdf_data)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'attachment; filename=Medical_Report_{disease_name.replace(" ", "_")}.pdf'
    response.headers['Content-Length'] = len(pdf_data)
    return response

with app.app_context():
    db.create_all()

if __name__ == '__main__':
    app.run(debug=True)