from datetime import datetime
from flask_login import UserMixin
from sqlalchemy.dialects.mysql import JSON as MySQLJSON
from . import db, bcrypt, login_manager


class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    prenom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(190), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    role = db.Column(db.Enum('admin', 'teacher'), nullable=False, default='teacher')
    date_creation = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    statut = db.Column(db.Enum('active', 'inactive'), nullable=False, default='active')

    impressions = db.relationship('Impression', back_populates='user', cascade='all, delete')

    def set_password(self, raw_password: str) -> None:
        self.password = bcrypt.generate_password_hash(raw_password).decode('utf-8')

    def check_password(self, raw_password: str) -> bool:
        return bcrypt.check_password_hash(self.password, raw_password)

    @property
    def is_active(self):  # type: ignore[override]
        return self.statut == 'active'


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


class TypeDocument(db.Model):
    __tablename__ = 'types_document'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), unique=True, nullable=False)
    description = db.Column(db.String(255))

    documents = db.relationship('Document', back_populates='type_document')


class Document(db.Model):
    __tablename__ = 'documents'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(255), nullable=False)
    type_id = db.Column(db.Integer, db.ForeignKey('types_document.id'), nullable=False)
    chemin_fichier = db.Column(db.String(255), nullable=False)
    date_soumission = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)

    type_document = db.relationship('TypeDocument', back_populates='documents')
    impressions = db.relationship('Impression', back_populates='document', cascade='all, delete')


class Peripherique(db.Model):
    __tablename__ = 'peripheriques'
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    type = db.Column(db.String(100), nullable=False)
    description = db.Column(db.String(255))
    statut = db.Column(db.Enum('available', 'unavailable'), nullable=False, default='available')


class Impression(db.Model):
    __tablename__ = 'impressions'
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False)
    nb_copies = db.Column(db.Integer, nullable=False, default=1)
    options = db.Column(MySQLJSON)
    statut = db.Column(db.Enum('pending', 'processing', 'done', 'cancelled'), nullable=False, default='pending')
    date_demande = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)
    date_fin = db.Column(db.DateTime)

    user = db.relationship('User', back_populates='impressions')
    document = db.relationship('Document', back_populates='impressions')
