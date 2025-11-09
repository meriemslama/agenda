import csv
from datetime import datetime

# Nom du fichier
filename = "progress.csv"

# Données à écrire (exemple)
data = [
]

# Création et écriture du fichier CSV
with open(filename, mode='w', newline='', encoding='utf-8') as csvfile:
    fieldnames = ["Date", "Task", "Status"]
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

    # Écrire l'en-tête
    writer.writeheader()

    # Écrire les données
    for row in data:
        writer.writerow(row)

print(f"Fichier '{filename}' créé avec succès !")
