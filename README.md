# CVRP avec CPMpy

Petit projet Python qui modélise le **problème de tournées de véhicules avec capacité (CVRP)**. Le modèle minimise la distance totale parcourue, respecte la capacité des camions et utilise des contraintes MTZ pour éviter les sous-tours.

## Prérequis

- Python 3.10 ou plus récent
- CPMpy et OR-Tools

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install cpmpy ortools
```

## Lancer le programme

Depuis le dossier du projet :

```powershell
python .\cvrp_cpmpy.py
```

Le programme génère une instance de 20 clients (graine `42`), puis affiche le statut du solveur, le coût et les tournées trouvées. La formulation MTZ peut être choisie avec `bigM` ou `implication`.

## Fichiers

- `cvrp_cpmpy.py` : construction du modèle, résolution et affichage des tournées.
- `instances.py` : définition des instances, génération aléatoire et calcul des distances.
