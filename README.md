# Plateforme de détection de similarités entre rapports d'étudiants

Projet de Fin d'Études (PFE) — DUT Ingénierie des Données, École Supérieure de Technologie d'El Kelâa des Sraghna (UCA), année universitaire 2025/2026.

Application web intelligente de gestion des rapports académiques et de détection automatique du plagiat, réalisée en équipe de trois étudiants.

## Fonctionnalités
- Dépôt sécurisé des rapports étudiants au format PDF (extraction PDF/DOCX)
- Interface administrative pour les enseignants : consultation, recherche, filtrage et gestion des documents
- Moteur d'analyse NLP : nettoyage/normalisation du texte, suppression des mots vides, tokenisation
- Vectorisation **TF-IDF** et calcul de **similarité cosinus** (scikit-learn) avec score de similarité en pourcentage
- Alertes visuelles (badges) selon des seuils de tolérance pour guider la vérification humaine

## Stack technique
- Python, Flask
- scikit-learn (TF-IDF, cosine similarity)
- Traitement automatique du langage naturel (NLP)

## Auteur
Soufiane El Moadine (avec Mohammed-Elhabib Elouahidy et Mohammed Bouallala), encadré par Pr. Hamza Er-Rahmouny.
