from flask import Blueprint, render_template, request, redirect, url_for, flash, send_file
from flask_login import login_required
from sqlalchemy import func
from io import BytesIO
import xlsxwriter
from reportlab.pdfgen import canvas
from .. import db, socketio
from ..models import User, Peripherique, Impression, Document, TypeDocument
from ..utils.auth import roles_required

admin_bp = Blueprint('admin', __name__)


@admin_bp.before_request
@roles_required('admin')
def _admin_guard():
    pass


@admin_bp.route('/')
@login_required
@roles_required('admin')
def dashboard():
    total_impressions = db.session.query(func.count(Impression.id)).scalar() or 0
    by_type = db.session.query(TypeDocument.nom, func.count(Document.id)).join(Document, Document.type_id == TypeDocument.id).group_by(TypeDocument.nom).all()
    by_teacher = db.session.query(User.nom, User.prenom, func.count(Impression.id)).join(Impression, Impression.user_id == User.id).group_by(User.id).all()
    return render_template('admin/dashboard.html', total_impressions=total_impressions, by_type=by_type, by_teacher=by_teacher)


def paginate(query, page, per_page=10):
    items = query.limit(per_page).offset((page-1)*per_page).all()
    total = query.order_by(None).count()
    return items, total


# Teachers management
@admin_bp.route('/teachers')
@login_required
@roles_required('admin')
def teachers_list():
    q = request.args.get('q', '').strip()
    page = int(request.args.get('page', 1))
    base = User.query.filter_by(role='teacher')
    if q:
        like = f"%{q.lower()}%"
        base = base.filter(func.lower(User.nom).like(like) | func.lower(User.prenom).like(like) | func.lower(User.email).like(like))
    teachers, total = paginate(base.order_by(User.nom.asc()), page)
    return render_template('admin/teachers/list.html', teachers=teachers, q=q, page=page, total=total)


@admin_bp.route('/teachers/add', methods=['GET', 'POST'])
@login_required
@roles_required('admin')
def teachers_add():
    if request.method == 'POST':
        nom = request.form.get('nom')
        prenom = request.form.get('prenom')
        email = request.form.get('email').lower()
        user = User(nom=nom, prenom=prenom, email=email, role='teacher', statut='active')
        user.set_password('Password123!')
        db.session.add(user)
        db.session.commit()
        flash('Enseignant ajouté.', 'success')
        return redirect(url_for('admin.teachers_list'))
    return render_template('admin/teachers/add.html')


@admin_bp.route('/teachers/<int:user_id>/edit', methods=['GET', 'POST'])
@login_required
@roles_required('admin')
def teachers_edit(user_id):
    user = User.query.get_or_404(user_id)
    if request.method == 'POST':
        user.nom = request.form.get('nom')
        user.prenom = request.form.get('prenom')
        user.email = request.form.get('email').lower()
        user.statut = request.form.get('statut')
        db.session.commit()
        flash('Enseignant modifié.', 'success')
        return redirect(url_for('admin.teachers_list'))
    return render_template('admin/teachers/edit.html', user=user)


@admin_bp.route('/teachers/<int:user_id>/delete', methods=['POST'])
@login_required
@roles_required('admin')
def teachers_delete(user_id):
    user = User.query.get_or_404(user_id)
    db.session.delete(user)
    db.session.commit()
    flash('Enseignant supprimé.', 'info')
    return redirect(url_for('admin.teachers_list'))


# Devices management
@admin_bp.route('/devices')
@login_required
@roles_required('admin')
def devices_list():
    q = request.args.get('q', '').strip()
    page = int(request.args.get('page', 1))
    base = Peripherique.query
    if q:
        like = f"%{q.lower()}%"
        base = base.filter(func.lower(Peripherique.nom).like(like) | func.lower(Peripherique.type).like(like))
    devices, total = paginate(base.order_by(Peripherique.nom.asc()), page)
    return render_template('admin/devices/list.html', devices=devices, q=q, page=page, total=total)


@admin_bp.route('/devices/add', methods=['GET', 'POST'])
@login_required
@roles_required('admin')
def devices_add():
    if request.method == 'POST':
        dev = Peripherique(
            nom=request.form.get('nom'),
            type=request.form.get('type'),
            description=request.form.get('description'),
            statut=request.form.get('statut', 'available')
        )
        db.session.add(dev)
        db.session.commit()
        flash('Périphérique ajouté.', 'success')
        return redirect(url_for('admin.devices_list'))
    return render_template('admin/devices/add.html')


@admin_bp.route('/devices/<int:dev_id>/edit', methods=['GET', 'POST'])
@login_required
@roles_required('admin')
def devices_edit(dev_id):
    dev = Peripherique.query.get_or_404(dev_id)
    if request.method == 'POST':
        dev.nom = request.form.get('nom')
        dev.type = request.form.get('type')
        dev.description = request.form.get('description')
        dev.statut = request.form.get('statut')
        db.session.commit()
        flash('Périphérique modifié.', 'success')
        return redirect(url_for('admin.devices_list'))
    return render_template('admin/devices/edit.html', dev=dev)


@admin_bp.route('/devices/<int:dev_id>/delete', methods=['POST'])
@login_required
@roles_required('admin')
def devices_delete(dev_id):
    dev = Peripherique.query.get_or_404(dev_id)
    db.session.delete(dev)
    db.session.commit()
    flash('Périphérique supprimé.', 'info')
    return redirect(url_for('admin.devices_list'))


# Impressions management
@admin_bp.route('/impressions')
@login_required
@roles_required('admin')
def impressions_list():
    q = request.args.get('q', '').strip()
    statut = request.args.get('statut', '').strip()
    page = int(request.args.get('page', 1))
    base = Impression.query.join(User, Impression.user_id==User.id).join(Document, Impression.document_id==Document.id)
    if q:
        like = f"%{q.lower()}%"
        base = base.filter(func.lower(User.nom).like(like) | func.lower(User.prenom).like(like) | func.lower(Document.nom).like(like))
    if statut:
        base = base.filter(Impression.statut==statut)
    jobs, total = paginate(base.order_by(Impression.date_demande.desc()), page)
    return render_template('admin/impressions/list.html', jobs=jobs, q=q, statut=statut, page=page, total=total)


@admin_bp.route('/impressions/<int:job_id>/status', methods=['POST'])
@login_required
@roles_required('admin')
def impressions_status(job_id):
    job = Impression.query.get_or_404(job_id)
    new_status = request.form.get('statut')
    if new_status not in {'pending','processing','done','cancelled'}:
        flash('Statut invalide', 'danger')
        return redirect(url_for('admin.impressions_list'))
    job.statut = new_status
    db.session.commit()
    socketio.emit('job_status_update', {'job_id': job.id, 'status': job.statut, 'user_id': job.user_id})
    flash('Statut mis à jour.', 'success')
    return redirect(url_for('admin.impressions_list'))


# Exports
@admin_bp.route('/export/excel')
@login_required
@roles_required('admin')
def export_excel():
    output = BytesIO()
    workbook = xlsxwriter.Workbook(output, {'in_memory': True})
    sheet = workbook.add_worksheet('Impressions')
    headers = ['ID','Utilisateur','Document','Copies','Statut','Date']
    for col, h in enumerate(headers):
        sheet.write(0, col, h)
    rows = Impression.query.join(User, Impression.user_id==User.id).join(Document, Impression.document_id==Document.id).add_columns(User.nom, User.prenom, Document.nom).order_by(Impression.id).all()
    for idx, row in enumerate(rows, start=1):
        job = row[0]
        nom = row[1]
        prenom = row[2]
        doc_nom = row[3]
        sheet.write(idx, 0, job.id)
        sheet.write(idx, 1, f"{prenom} {nom}")
        sheet.write(idx, 2, doc_nom)
        sheet.write(idx, 3, job.nb_copies)
        sheet.write(idx, 4, job.statut)
        sheet.write(idx, 5, job.date_demande.strftime('%Y-%m-%d %H:%M'))
    workbook.close()
    output.seek(0)
    return send_file(output, as_attachment=True, download_name='impressions.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


@admin_bp.route('/export/pdf')
@login_required
@roles_required('admin')
def export_pdf():
    output = BytesIO()
    c = canvas.Canvas(output)
    c.setTitle('Statistiques Impressions')
    text = c.beginText(40, 800)
    text.textLine('Statistiques Impressions')
    total = Impression.query.count()
    text.textLine(f'Total impressions: {total}')
    counts = db.session.query(Impression.statut, func.count(Impression.id)).group_by(Impression.statut).all()
    for statut, cnt in counts:
        text.textLine(f'{statut}: {cnt}')
    c.drawText(text)
    c.showPage()
    c.save()
    output.seek(0)
    return send_file(output, as_attachment=True, download_name='statistiques.pdf', mimetype='application/pdf')
