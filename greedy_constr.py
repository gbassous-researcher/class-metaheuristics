from base import load_instance_from_txt
from copy import deepcopy
from solution import Solution
import numpy as np
from random_operations import RNGesus

INSTANCE_PATH = "toy.txt"

def build_facilities_then_clients_greedy(s:Solution):
    # build minimum necessary facilities greedily
    while not s.check_total_capacity():
        s.open_next_cheapest_facility()

    # build clients greedily, starting from restricted clients, expanding facilities if necessary
    tally_demanda:np.ndarray = deepcopy(s.demandas)
    tally_capacidade:np.ndarray = deepcopy(s.capacidades) * s.facilities

    # assign restricted clients greedily first
    for i in {x for pair in s.pares_conflitantes_0based for x in pair}:
        sorted_j = s.get_x_next_cheapest_vcost(i,np.flatnonzero(tally_capacidade),s.J)
        for j in sorted_j:
            over = s.assign_demand(j,i,tally_demanda[i])
            if any(s.check_conflitos([j])):
                s.unassign_demand(j,i,tally_demanda[i])
            else:
                tally_capacidade[j] -= (tally_demanda[i] - over)
                tally_demanda[i] -= (tally_demanda[i] - over)
                if tally_demanda[i] == 0: break

    # assign other clients greedily
    while not s.check_total_demand():
        # open new facility if demand not met and no more capacity is available
        if tally_capacidade.sum() == 0:
            opened = s.open_next_cheapest_facility()
            tally_capacidade[opened] += s.capacidades[opened]

        for i in np.flatnonzero(tally_demanda):
            nonzeros = np.flatnonzero(tally_capacidade)
            sorted_j = s.get_x_next_cheapest_vcost(i,nonzeros,len(nonzeros))
            for j in sorted_j:
                over = s.assign_demand(j,i,tally_demanda[i])
                if any(s.check_conflitos([j])):
                    s.unassign_demand(j,i,tally_demanda[i])
                else:
                    tally_capacidade[j] -= (tally_demanda[i] - over)
                    tally_demanda[i] -= (tally_demanda[i] - over)
                    if tally_demanda[i] == 0: break

def build_solution_greedy(instance:Solution):
    s = Solution(instance)
    build_facilities_then_clients_greedy(s)
    name = f"solution_greedy_{INSTANCE_PATH.split('.')[0]}"
    s.save(f"{name}.npz")
    s.plot(path=f"{name}.png")
    print(s.total_cost())

def build_solution_greedy_random(instance:Solution, seed:int = 0, MAX_J = 2, MAX_I = 4, ALPHA_J = 0.5, ALPHA_X = 0.5):
    rng = RNGesus(seed)
    s = Solution(instance)
    while not s.check_total_demand():
        tally_demanda:np.ndarray = deepcopy(s.demandas)
        tally_capacidade:np.ndarray = deepcopy(s.capacidades) * s.facilities

        # assign restricted clients first
        conflict_clients = np.array(list({x for pair in s.pares_conflitantes_0based for x in pair}))
        while len(conflict_clients)>0:
            if tally_capacidade.sum() == 0 or tally_demanda[conflict_clients].sum() > 0:
                if tally_capacidade.sum() == 0 and all(s.facilities == 1): raise s.InfeasibleDemand()
                sorted_j = s.get_x_next_cheapest_fcost(np.flatnonzero(tally_capacidade), MAX_J)
                to_open = rng.pop_random(sorted_j, rng.get_random_int(len(sorted_j)))
                s.open_facility(to_open)
                tally_capacidade[to_open] += s.capacidades[to_open]

            i = rng.pop_random(conflict_clients, rng.get_random_int(len(conflict_clients)))
            sorted_j = s.get_x_next_cheapest_vcost(i,np.flatnonzero(tally_capacidade), MAX_J)
            while len(sorted_j)>0:
                j = rng.pop_random(sorted_j, rng.get_random_int(len(sorted_j)))
                over = s.assign_demand(j,i,tally_demanda[i])
                if any(s.check_conflitos([j])):
                    s.unassign_demand(j,i,tally_demanda[i])
                else:
                    tally_capacidade[j] -= (tally_demanda[i] - over)
                    tally_demanda[i] -= (tally_demanda[i] - over)
                    if tally_demanda[i] == 0: break

        # assign other clients greedily
        while not s.check_total_demand():
            # open new facility if demand not met and no more capacity is available
            if tally_capacidade.sum() == 0:
                if all(s.facilities == 1): raise s.InfeasibleDemand()
                sorted_j = s.get_x_next_cheapest_fcost(i,np.flatnonzero(tally_capacidade), MAX_J)
                to_open = rng.pop_random(sorted_j, rng.get_random_int(len(sorted_j)))
                s.open_facility(to_open)
                tally_capacidade[to_open] += s.capacidades[to_open]

            nonzero_clients = np.flatnonzero(tally_demanda)
            while len(nonzero_clients)>0:
                i = rng.pop_random(nonzero_clients, rng.get_random_int(len(nonzero_clients)))
                nonzeros = np.flatnonzero(tally_capacidade)
                sorted_j = s.get_x_next_cheapest_vcost(i,nonzeros, MAX_J)
                while len(sorted_j)>0:
                    j = rng.pop_random(sorted_j, rng.get_random_int(len(sorted_j)))
                    over = s.assign_demand(j,i,tally_demanda[i])
                    if any(s.check_conflitos([j])):
                        s.unassign_demand(j,i,tally_demanda[i])
                    else:
                        tally_capacidade[j] -= (tally_demanda[i] - over)
                        tally_demanda[i] -= (tally_demanda[i] - over)
                        if tally_demanda[i] == 0: break
    
    name = f"solution_greedy_random_{INSTANCE_PATH.split('.')[0]}"
    s.save(f"{name}.npz")
    s.plot(path=f"{name}.png")
    print(s.total_cost())


def build_solution_greedy_random_adaptive(instance:Solution):
    pass

if __name__ == "__main__":
    instance = load_instance_from_txt(INSTANCE_PATH)
    # build_solution_greedy(instance=instance)
    build_solution_greedy_random(instance)