"""
CVRP (Capacitated Vehicle Routing Problem)
Formulation « flot de véhicules à deux indices » + contraintes MTZ, avec CPMpy.

    min  sum_{i != j} c_ij x_ij
    s.c. sum_j x_ij = 1                    pour tout client i   (on quitte i une fois)
         sum_i x_ij = 1                    pour tout client j   (on arrive en j une fois)
         sum_j x_0j <= K                   (au plus K camions)
         sum_j x_0j  = sum_i x_i0          (autant de départs que de retours)
         u_j >= u_i + q_j - Q (1 - x_ij)   pour tous clients i != j  (MTZ)
         q_i <= u_i <= Q                   (u_i = charge livrée en arrivant chez i)
         x_ij dans {0, 1}

"""

from xml.parsers.expat import model

import cpmpy as cp
import instances as ProblemeCVRP


def modele_cvrp(ProblemeCVRP, mtz_style="bigM"):
    """
    On construit le modèle CPMpy et on retourne (model, x, u).
    """
    nb_client, demande_client, capacite_vehicule, nb_vehicules, c = ProblemeCVRP.nb_client, ProblemeCVRP.demande_client, ProblemeCVRP.capacite_vehicule, ProblemeCVRP.nb_vehicules, ProblemeCVRP.c
    clients = range(1, nb_client + 1)        
    noeuds = range(0, nb_client + 1)           

    # VARIABLES
  
    # x[i, j] = 1 si un camion va directement de i à j.

    x = {(i, j): cp.boolvar(name=f"x_{i}_{j}") for i in noeuds for j in noeuds if i != j}
    u = {i: cp.intvar(demande_client[i], capacite_vehicule, name=f"u_{i}") for i in clients}

    # CONTRAINTES

    modele = cp.Model()

    for i in clients:
        modele   += cp.sum([x[i, j] for j in noeuds if j != i]) == 1

    for j in clients:
        modele += cp.sum([x[i, j] for i in noeuds if i != j]) == 1

    departs = cp.sum([x[0, j] for j in clients])
    modele += departs <= nb_vehicules

    retours = cp.sum([x[i, 0] for i in clients])
    modele += departs == retours

    # (e) MTZ : si l'arc i -> j est utilisé, la charge cumulée en j est au
    #     moins la charge en i plus la demande de j.

    for i in clients:
        for j in clients:
            if i == j:
                continue
            if mtz_style == "bigM":
                modele += u[j] >= u[i] + demande_client[j] - capacite_vehicule * (1 - x[i, j])
            elif mtz_style == "implication":
                modele += x[i, j].implies(u[j] >= u[i] + demande_client[j])
            else:
                raise ValueError("mtz_style doit être 'bigM' ou 'implication'")

    # OBJECTIF : min sum_{i != j} c_ij x_ij
    modele.minimize(cp.sum([c[i][j] * x[i, j] for (i, j) in x]))

    return modele, x, u



# 4) EXTRACTION ET VÉRIFICATION DE LA SOLUTION
def extract_routes(inst, x):
    """Reconstruit les tournées à partir des valeurs des x_ij (après résolution)."""
    nb_client    = inst.nb_client
    # successeur de chaque noeud ; pour le dépôt on garde la LISTE des premiers clients
    succ = {i: j for (i, j), var in x.items() if i != 0 and var.value() == 1}
    starts = [j for (i, j), var in x.items() if i == 0 and var.value() == 1]

    routes = []
    for first in starts:
        route = [0, first]
        while route[-1] != 0:
            route.append(succ[route[-1]])
        routes.append(route)
    return routes


def check_solution(inst, routes):
    """Vérifie INDÉPENDAMMENT du modèle que la solution est valide. Retourne le coût."""
    visited = [i for r in routes for i in r[1:-1]]
    assert sorted(visited) == list(range(1, inst.nb_client + 1)), "chaque client exactement une fois"
    assert len(routes) <= inst.nb_vehicules, "trop de camions"

    for r in routes:
        assert sum(inst.demande_client[i] for i in r) <= inst.capacite_vehicule, f"capacité dépassée sur {r}"

    return sum(inst.c[r[k]][r[k + 1]] for r in routes for k in range(len(r) - 1))



# 5) RÉSOLUTION

def solve(inst, mtz_style="bigM", time_limit=30, solver="ortools", verbose=True):
    modele, x, u = modele_cvrp(inst, mtz_style)

    if verbose:
        print(f"Instance : n={inst.nb_client} clients, K={inst.nb_vehicules} camions, Q={inst.capacite_vehicule}, " f"demande totale={sum(inst.demande_client)}")
        print(f"Modèle   : {len(x)} variables x, {len(u)} variables u, " f"MTZ « {mtz_style} »")

    # modele.solve renvoie True si une solution a été trouvée.
    # solution trouvée (pas forcément optimale). On le détecte avec le statut.
    found = modele.solve(solver=solver, time_limit=time_limit)
    status = modele.status().exitstatus

    if not found:
        print("Aucune solution trouvée :", status)
        return None

    routes = extract_routes(inst, x)
    cost = check_solution(inst, routes)

    if verbose:
        print(f"Statut   : {status}   |   coût = {modele.objective_value()}   " f"|   temps = {modele.status().runtime:.2f}s")
        for k, r in enumerate(routes, 1):
            load = sum(inst.demande_client[i] for i in r)
            print(f"  Camion {k}: {' -> '.join(map(str, r))}   (charge {load}/{inst.capacite_vehicule})")
    assert cost == modele.objective_value()

    return routes, cost


if __name__ == "__main__":

    #inst = insts.small_test_instance()
    #solve(inst, mtz_style="bigM")
    print()

    n_generer = 20
    print(f"TEST avec instance générée (n = {n_generer})")
    print("=" * 70)
    solve(ProblemeCVRP.generate_instance(n_generer, seed=42), mtz_style="implication", time_limit=60)