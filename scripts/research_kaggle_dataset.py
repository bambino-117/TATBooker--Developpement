import kagglehub

# Script de recherche pour l'Objectif 25 (Open Data)
# Télécharge la dernière version du dataset "tourism-and-hospitality-industry-analysis-dataset"

print("Initialisation du téléchargement via kagglehub...")
path = kagglehub.dataset_download("smithmurphy/tourism-and-hospitality-industry-analysis-dataset")

print("Chemin vers les fichiers du dataset :", path)