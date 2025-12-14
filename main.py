import os
import subprocess

# Définir le chemin de base
base_path = os.path.dirname(__file__)

# Définir les chemins des scripts
scripts = {
    "Scraping Reviews": os.path.join(base_path, "scrapping", "scrape_reviews.py"),
    "Sentiment Analysis": os.path.join(base_path, "sentimentAnalysis", "sentiment_analyzer.py")
}

def execute_script(script_name, script_path):
    """ Exécute un script et affiche son statut """
    if not os.path.exists(script_path):
        print(f"Erreur: Le fichier {script_name} n'existe pas ({script_path})")
        return False

    try:
        result = subprocess.run(["python", script_path], check=True, capture_output=True, text=True)
        print(f"{script_name} exécuté avec succès.\n{result.stdout}")
        return True
    except subprocess.CalledProcessError as e:
        print(f"Erreur lors de l'exécution de {script_name}.\n{e.stderr}")
        return False

# Exécuter les scripts
for name, path in scripts.items():
    execute_script(name, path)
