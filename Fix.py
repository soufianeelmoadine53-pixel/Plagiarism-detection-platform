# fix.py
code_models = """from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Etudiant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100))
    documents = db.relationship('Document', backref='auteur', lazy=True)

class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom_fichier = db.Column(db.String(200), nullable=False)
    chemin = db.Column(db.String(300), nullable=False)
    date_depot = db.Column(db.DateTime, default=db.func.now())
    contenu_texte = db.Column(db.Text, nullable=True) 
    etudiant_id = db.Column(db.Integer, db.ForeignKey('etudiant.id'), nullable=False)
    module = db.Column(db.String(50), nullable=False)
"""

# This forces Windows to write the file perfectly
with open('models.py', 'w', encoding='utf-8') as f:
    f.write(code_models)

print("SUCCESS: models.py has been rewritten perfectly by Python!")