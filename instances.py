import random
from dataclasses import dataclass
from math import ceil, hypot


@dataclass
class Instance:
    nb_client: int            # nombre de clients (le dépôt n'est pas compté)
    coords: list      # coords[i] = (x, y), coords[0] = dépôt
    demande_client: list           # q[i] = demande du client i, q[0] = 0 (le dépôt ne demande rien)
    capacite_vehicule: int            # capacité d'un camion
    nb_vehicules: int            # nombre maximum de camions
    c: list  



def distance_matrix(coords):
    """Matrice des distances euclidiennes ARRONDIES à l'entier."""
    N = len(coords)
    return [
        [round(hypot(coords[i][0] - coords[j][0], coords[i][1] - coords[j][1]))
         for j in range(N)]
        for i in range(N)
    ]

# instance de test
def small_test_instance():
    coords = [
        (50, 50),                          # 0 : dépôt
        (60, 80), (70, 90), (80, 75),      # 1,2,3 : quartier nord-est
        (20, 70), (10, 85),                # 4,5   : quartier nord-ouest
        (45, 15), (65, 10),                # 6,7   : quartier sud
    ]
    demande_client = [0, 5, 6, 4, 7, 6, 5, 8]
    return Instance(nb_client=7, coords=coords, demande_client=demande_client, capacite_vehicule=15, nb_vehicules=3, c=distance_matrix(coords))


# Génération d'instances aléatoires
def generate_instance(n, seed=0, grid=100, demand_range=(1, 9), Q=None, K=None):
    """
    Génère une instance aléatoire de CVRP avec n clients.

    - Dépôt au centre de la grille [0, grid] x [0, grid].
    - Clients placés uniformément au hasard, demandes entières dans demand_range.
    - Q (capacité) : par défaut, choisie pour qu'un camion serve environ 4-5 clients.
    - K (nb max de camions) : par défaut, borne inférieure ceil(sum q / Q) + 1.
      Le +1 de marge évite une instance infeasible à cause du « bin packing »
      (la somme des demandes tient dans K*Q, mais pas forcément en répartissant
      des demandes indivisibles).
    - `seed` rend l'instance reproductible.
    """
    rng = random.Random(seed)

    coords = [(grid // 2, grid // 2)]                                  # dépôt
    coords += [(rng.randint(0, grid), rng.randint(0, grid)) for _ in range(n)]

    demande_client = [0] + [rng.randint(*demand_range) for _ in range(n)]           # q[0] = 0

    if Q is None:
        mean_q = sum(demand_range) / 2
        Q = max(max(demande_client), ceil(4.5 * mean_q))   # Q >= q_i obligatoire, sinon infeasible
    if K is None:
        K = ceil(sum(demande_client) / Q) + 1

    return Instance(nb_client=n, coords=coords, demande_client=demande_client, capacite_vehicule=Q, nb_vehicules=K, c=distance_matrix(coords))
