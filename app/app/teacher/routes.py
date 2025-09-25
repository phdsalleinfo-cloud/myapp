import os
import uuid
from flask import Blueprint, render_template, request, redirect, url_for, flash, current_app, send_from_directory
from flask_login import login_required, current_user
from werkzeug.utils import secure_filename
from .. import db, socketio
from ..models import Document, Impression, TypeDocument

teacher_bp = Blueprint('teacher', __name__)

ALLOWED_EXTENSIONS = {'.pdf', '.doc', '.docx', '.xls', '.xlsx'}
MAX_SIZE_BYTES = 25 * 1024 * 1024


def allowed_file(filename: str) -> bool:
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXTENSIONS


@teacher_bp.before_request
@login_required
def ensure_teacher():
    from flask_login import current_user as cu
    if cu.role not in ('teacher','admin'):
        return redirect(url_for('auth.login'))


@teacher_bp.route('/submit', methods=['GET', 'POST'])
@login_required
def submit():
    types = TypeDocument.query.all()
    if request.method == 'POST':
        doc_type = int(request.form.get('type_id'))
        nb_copies = int(request.form.get('nb_copies') or 1)
        options = {
            'color': request.form.get('color', 'bw'),
            'duplex': request.form.get('duplex', 'simplex')
        }
        file = request.files.get('file')
        if not file or file.filename == '':
            flash('Fichier requis.', 'warning')
            return render_template('teacher/submit.html', types=types)
        if not allowed_file(file.filename):
            flash('Type de fichier non autorisé.', 'danger')
            return render_template('teacher/submit.html', types=types)
        file.seek(0, os.SEEK_END)
        size = file.tell()
        file.seek(0)
        if size > MAX_SIZE_BYTES:
            flash('Fichier trop volumineux (max 25 Mo).', 'danger')
            return render_template('teacher/submit.html', types=types)

        original = secure_filename(file.filename)
        base, ext = os.path.splitext(original)
        unique_name = f"{base}-{uuid.uuid4().hex}{ext}"
        save_path = os.path.join(current_app.config['UPLOAD_FOLDER'], unique_name)
        file.save(save_path)

        doc = Document(nom=original, type_id=doc_type, chemin_fichier=unique_name)
        db.session.add(doc)
        db.session.flush()

        job = Impression(user_id=current_user.id, document_id=doc.id, nb_copies=nb_copies, options=options)
        db.session.add(job)
        db.session.commit()

        socketio.emit('job_submitted', {'job_id': job.id, 'user': current_user.email})
        flash('Demande d\'impression soumise.', 'success')
        return redirect(url_for('teacher.requests'))
    return render_template('teacher/submit.html', types=types)


@teacher_bp.route('/requests')
@login_required
def requests():
    page = int(request.args.get('page', 1))
    per_page = 10
    base = Impression.query.filter_by(user_id=current_user.id).order_by(Impression.date_demande.desc())
    jobs = base.limit(per_page).offset((page-1)*per_page).all()
    total = base.order_by(None).count()
    return render_template('teacher/requests.html', jobs=jobs, page=page, total=total)


@teacher_bp.route('/files/<path:filename>')
@login_required
def uploaded_file(filename):
    return send_from_directory(current_app.config['UPLOAD_FOLDER'], filename, as_attachment=True)
