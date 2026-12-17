from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def calculer_similarite(texte1, texte2):
    # Create the AI tool that turns text into numbers
    vectorizer = TfidfVectorizer()
    
    # Give the AI both texts
    vecteurs = vectorizer.fit_transform([texte1, texte2])
    
    # Calculate the similarity score
    score_math = cosine_similarity(vecteurs[0:1], vecteurs[1:2])
    
    # Convert it to a percentage (like 85.5%)
    pourcentage = round(score_math[0][0] * 100, 2)
    return pourcentage

# --- QUICK TEST ---
doc_etudiant_A = "L'intelligence artificielle est le futur de l'informatique."
doc_etudiant_B = "L'intelligence artificielle est l'avenir de l'informatique."

score = calculer_similarite(doc_etudiant_A, doc_etudiant_B)
print(f"Ces deux textes sont similaires à {score}% !")