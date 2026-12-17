import os
import PyPDF2
from flask import Flask, render_template, request, redirect, url_for
from werkzeug.utils import secure_filename
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from models import db, Etudiant, Document

app = Flask(__name__)

# --- CONFIGURATIONS ---
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///projet_pfe.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'

# Now 'os' is imported, so this won't crash:
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

db.init_app(app)
with app.app_context():
    db.create_all()

# --- FONCTIONS IA ET PDF ---
def extraire_texte_pdf(chemin_fichier):
    """Ouvre un PDF et extrait tout le texte."""
    texte = ""
    try:
        with open(chemin_fichier, 'rb') as fichier:
            lecteur = PyPDF2.PdfReader(fichier)
            for page in lecteur.pages:
                if page.extract_text():
                    texte += page.extract_text() + " "
    except Exception as e:
        print(f"Erreur de lecture PDF: {e}")
    return texte

def calculer_similarite(texte1, texte2):
    """Compare deux textes et retourne un pourcentage de ressemblance."""
    if not texte1.strip() or not texte2.strip():
        return 0.0 
        
    vectorizer = TfidfVectorizer()
    vecteurs = vectorizer.fit_transform([texte1, texte2])
    score_math = cosine_similarity(vecteurs[0:1], vecteurs[1:2])
    return round(score_math[0][0] * 100, 2)

# --- ROUTES ---
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    nom_etudiant = request.form.get('nom')
    email_etudiant = request.form.get('email')
    nom_module = request.form.get('module')
    fichier = request.files['fichier']

    # On vérifie que c'est bien un fichier PDF
    if fichier and fichier.filename.endswith('.pdf'):
        nom_securise = secure_filename(fichier.filename)
        chemin_sauvegarde = os.path.join(app.config['UPLOAD_FOLDER'], nom_securise)
        fichier.save(chemin_sauvegarde)

        # 1. On extrait le texte du nouveau PDF
        nouveau_texte = extraire_texte_pdf(chemin_sauvegarde)

        # 2. On compare avec tous les anciens PDF de la base de données
        score_max = 0.0
        anciens_docs = Document.query.all()
        for ancien in anciens_docs:
            if ancien.texte_extrait:
                score = calculer_similarite(nouveau_texte, ancien.texte_extrait)
                if score > score_max:
                    score_max = score # On garde le score le plus élevé

        # 3. Sauvegarder l'étudiant
        nouvel_etudiant = Etudiant(nom=nom_etudiant, email=email_etudiant)
        db.session.add(nouvel_etudiant)
        db.session.commit()

        # 4. Sauvegarder le document avec le texte et le score
        nouveau_doc = Document(
            nom_fichier=nom_securise,
            chemin=chemin_sauvegarde,
            etudiant_id=nouvel_etudiant.id,
            module=nom_module,
            texte_extrait=nouveau_texte, 
            score_plagiat=score_max      
        )
        db.session.add(nouveau_doc)
        db.session.commit()

        return redirect(url_for('dashboard'))
    
    return "Erreur : Veuillez uploader un fichier PDF valide."

@app.route('/dashboard')
def dashboard():
    search_query = request.args.get('search', '')
    module_filter = request.args.get('module', '')
    filiere_filter = request.args.get('filiere', '')

    query = Document.query.join(Etudiant)

    #  Filter by student name
    if search_query:
        query = query.filter(Etudiant.nom.ilike(f'%{search_query}%'))

    #  Filter by module
    if module_filter:
        query = query.filter(Document.module == module_filter)

    #  Filter by filiere
    if filiere_filter:
        query = query.filter(Document.filiere == filiere_filter)

    tous_les_documents = query.all()

    #  Get distinct modules & filieres for dropdowns
    modules = db.session.query(Document.module).distinct().all()
    filieres = db.session.query(Document.filiere).distinct().all()

    modules = [m[0] for m in modules if m[0]]
    filieres = [f[0] for f in filieres if f[0]]

    return render_template(
        'dashboard.html',
        documents=tous_les_documents,
        modules=modules,
        filieres=filieres,
        current_search=search_query,
        current_module=module_filter,
        current_filiere=filiere_filter
    )

# --- 5. ANALYSE DÉTAILLÉE D'UN ÉTUDIANT ---
@app.route('/analyse/<int:doc_id>')
def analyse_detaillee(doc_id):
    # On récupère le document sur lequel le prof a cliqué
    doc_cible = Document.query.get_or_404(doc_id)
    
    # On récupère TOUS les autres documents (sauf lui-même)
    autres_docs = Document.query.filter(Document.id != doc_id).all()
    
    pire_score = 0.0
    pire_etudiant = "Personne"
    
    # On compare en direct !
    for autre in autres_docs:
        if autre.texte_extrait and doc_cible.texte_extrait:
            score = calculer_similarite(doc_cible.texte_extrait, autre.texte_extrait)
            if score > pire_score:
                pire_score = score
                pire_etudiant = autre.auteur.nom # On mémorise le nom du tricheur !
                
    return render_template('analyse.html', 
                           doc=doc_cible, 
                           pire_score=pire_score, 
                           pire_etudiant=pire_etudiant)
# --- 6. SUPPRIMER UN DOCUMENT ---
@app.route('/delete/<int:doc_id>', methods=['POST'])
def supprimer_document(doc_id):
    # On cherche le document dans la base de données
    doc_a_supprimer = Document.query.get_or_404(doc_id)
    
    # 1. On supprime le fichier physique (le PDF) du dossier uploads
    if os.path.exists(doc_a_supprimer.chemin):
        os.remove(doc_a_supprimer.chemin)
        
    # 2. On supprime l'enregistrement de la base de données
    db.session.delete(doc_a_supprimer)
    db.session.commit()
    
    # On recharge le tableau de bord
    return redirect(url_for('dashboard'))
from flask import send_from_directory

@app.route('/uploads/<nom_fichier>')
def telecharger_fichier(nom_fichier):
    return send_from_directory(app.config['UPLOAD_FOLDER'], nom_fichier)
if __name__ == '__main__':
    app.run(debug=True)