import numpy as np
import random
from utils import energy_consumption, line_pixels

def _decode_individual_to_path(individual, start, goal, rows, cols):
    pts = [start] + [(int(round(r)), int(round(c))) for (r, c) in individual] + [goal]
    clipped = [(max(0, min(rows-1, r)), max(0, min(cols-1, c))) for r, c in pts]
    full_path = []
    for a, b in zip(clipped[:-1], clipped[1:]):
        segment = line_pixels(a, b)
        full_path.extend(segment if not full_path else segment[1:])
    return full_path

def _compute_path_energy(path, dem, pixel_size, energy_params):
    total = 0.0
    for (r0, c0), (r1, c1) in zip(path[:-1], path[1:]):
        if np.isnan(dem[r0, c0]) or np.isnan(dem[r1, c1]): return np.inf
        dh = dem[r1, c1] - dem[r0, c0]
        horiz = pixel_size * np.sqrt((r1-r0)**2 + (c1-c0)**2)
        e = energy_consumption(dh, horiz, **energy_params)
        if np.isinf(e) or np.isnan(e): return np.inf
        total += e
    return total

def find_path(dem, start, goal, pixel_size, energy_params, **ga_params):
    """遺伝的アルゴリズムでエネルギー消費ベースの最適経路を探索する"""
    params = {
        'pop_size': 60, 'gens': 200, 'num_ctrl_pts': 8, 'crossover_rate': 0.8,
        'mutation_rate': 0.2, 'w_energy': 0.9, 'w_length': 0.1, 'verbose': False
    }
    params.update(ga_params)

    rows, cols = dem.shape
    minr, maxr = min(start[0], goal[0]), max(start[0], goal[0])
    minc, maxc = min(start[1], goal[1]), max(start[1], goal[1])
    padr = max(10, int(0.1*(maxr-minr+1))+1); padc = max(10, int(0.1*(maxc-minc+1))+1)
    rlo, rhi = max(0, minr-padr), min(rows-1, maxr+padr)
    clo, chi = max(0, minc-padc), min(cols-1, maxc+padc)

    def fitness_of(ind):
        path = _decode_individual_to_path(ind, start, goal, rows, cols)
        energy = _compute_path_energy(path, dem, pixel_size, energy_params)
        if np.isinf(energy): return np.inf, np.inf, path
        length = sum(np.hypot(r1-r0, c1-c0) for (r0,c0), (r1,c1) in zip(path[:-1], path[1:]))
        score = params['w_energy'] * energy + params['w_length'] * (length * pixel_size)
        return score, energy, path

    population = [[(random.uniform(rlo, rhi), random.uniform(clo, chi)) for _ in range(params['num_ctrl_pts'])] for _ in range(params['pop_size'])]
    pop_fitness = [fitness_of(ind) for ind in population]
    best_overall = None

    for gen in range(params['gens']):
        sorted_idx = sorted(range(len(population)), key=lambda i: pop_fitness[i][0])
        elites_n = max(1, int(0.05 * params['pop_size']))
        new_pop = [population[i] for i in sorted_idx[:elites_n]]
        
        best_idx = sorted_idx[0]
        if best_overall is None or pop_fitness[best_idx][1] < best_overall[1]:
            best_overall = (population[best_idx], pop_fitness[best_idx][1], pop_fitness[best_idx][2])
            if params['verbose']: print(f"  Gen {gen}: New best energy = {best_overall[1]/1e6:.2f} MJ")

        while len(new_pop) < params['pop_size']:
            p1 = population[min(random.sample(range(len(population)), k=3), key=lambda i: pop_fitness[i][0])]
            p2 = population[min(random.sample(range(len(population)), k=3), key=lambda i: pop_fitness[i][0])]
            
            if random.random() < params['crossover_rate']:
                cxpt = random.randint(1, params['num_ctrl_pts'] - 1)
                c1, c2 = p1[:cxpt] + p2[cxpt:], p2[:cxpt] + p1[cxpt:]
            else: c1, c2 = p1[:], p2[:]

            def mutate(ind):
                return [(r + random.gauss(0, 0.05*(rhi-rlo)), c + random.gauss(0, 0.05*(chi-clo))) if random.random() < params['mutation_rate'] else (r,c) for r,c in ind]
            
            new_pop.extend([mutate(c1), mutate(c2)])
        
        population = new_pop[:params['pop_size']]
        pop_fitness = [fitness_of(ind) for ind in population]
    
    return (best_overall[2], best_overall[1]) if best_overall else ([], np.inf)