from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class Etudiant(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), nullable=False)
    # The 'backref' here creates a virtual 'documents' list on the Etudiant object
    # So you can do: some_etudiant.documents

class Document(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nom_fichier = db.Column(db.String(255), nullable=False)
    chemin = db.Column(db.String(255), nullable=False)
    module = db.Column(db.String(100), nullable=False)
    filiere = db.Column(db.String(50))  # IID, RCIA, etc.
    
    # IA Fields
    texte_extrait = db.Column(db.Text, nullable=True) 
    score_plagiat = db.Column(db.Float, default=0.0)  
    
    # Relationship
    etudiant_id = db.Column(db.Integer, db.ForeignKey('etudiant.id'), nullable=False)
    auteur = db.relationship('Etudiant', backref=db.backref('documents', lazy=True))