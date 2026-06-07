from flask import Blueprint, jsonify, request, render_template
from flask_login import login_required, current_user
from models import db, Appointment, User, SearchHistory

doctor = Blueprint('doctor', __name__)

@doctor.route('/doctor/dashboard')
@login_required
def dashboard():
    return render_template('doctor_dashboard.html')

@doctor.route('/doctor/appointments')
@login_required
def get_appointments():
    appointments = Appointment.query.order_by(Appointment.created_at.desc()).all()
    return jsonify([{
        'id': a.id,
        'patient': User.query.get(a.user_id).username,
        'doctor': a.doctor_name,
        'disease': a.disease_name,
        'date': a.date,
        'time': a.time,
        'status': a.status
    } for a in appointments])

@doctor.route('/doctor/appointment/<int:apt_id>/status', methods=['POST'])
@login_required
def update_appointment(apt_id):
    apt = Appointment.query.get_or_404(apt_id)
    data = request.json
    apt.status = data.get('status', apt.status)
    db.session.commit()
    return jsonify({'success': True})

@doctor.route('/doctor/stats')
@login_required
def get_stats():
    total = Appointment.query.count()
    confirmed = Appointment.query.filter_by(status='confirmed').count()
    cancelled = Appointment.query.filter_by(status='cancelled').count()
    patients = User.query.filter_by(role='patient').count()
    top_searches = db.session.query(
        SearchHistory.disease_name,
        db.func.count(SearchHistory.id).label('count')
    ).group_by(SearchHistory.disease_name).order_by(db.desc('count')).limit(5).all()
    return jsonify({
        'total_appointments': total,
        'confirmed': confirmed,
        'cancelled': cancelled,
        'total_patients': patients,
        'top_diseases': [{'disease': s[0], 'count': s[1]} for s in top_searches]
    })