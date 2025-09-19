import numpy as np
import heapq
from utils import energy_consumption

def _heuristic_energy_cost(p1, p2, pixel_size_m, energy_params):
    distance_m = np.hypot(p1[0]-p2[0], p1[1]-p2[1]) * pixel_size_m
    flat_energy_per_meter = energy_params['M'] * energy_params['g'] * energy_params['r_roll']
    return distance_m * flat_energy_per_meter

def find_path(dem, start, goal, pixel_size, energy_params, **kwargs):
    """A*アルゴリズムでエネルギー消費ベースの最短経路を探索する"""
    rows, cols = dem.shape
    g_score = np.full((rows, cols), np.inf)
    g_score[start] = 0
    f_score = np.full((rows, cols), np.inf)
    f_score[start] = _heuristic_energy_cost(start, goal, pixel_size, energy_params)
    parent = np.full((rows, cols, 2), -1, dtype=int)
    pq = [(f_score[start], start)]
    path_found = False

    while pq:
        _, current = heapq.heappop(pq)
        if current == goal:
            path_found = True
            break
        (r, c) = current
        for dr, dc in [(0,1), (0,-1), (1,0), (-1,0), (1,1), (1,-1), (-1,1), (-1,-1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if np.isnan(dem[nr, nc]) or np.isnan(dem[r,c]): continue
                horiz_dist = pixel_size * np.sqrt(dr**2 + dc**2)
                dh = dem[nr, nc] - dem[r, c]
                move_energy_cost = energy_consumption(dh, horiz_dist, **energy_params)
                if np.isinf(move_energy_cost): continue
                tentative_g_score = g_score[current] + move_energy_cost
                if tentative_g_score < g_score[nr, nc]:
                    parent[nr, nc] = [r, c]
                    g_score[nr, nc] = tentative_g_score
                    h_score = _heuristic_energy_cost((nr, nc), goal, pixel_size, energy_params)
                    f_score[nr, nc] = tentative_g_score + h_score
                    heapq.heappush(pq, (f_score[nr, nc], (nr, nc)))
    
    path = []
    if not path_found: return [], np.inf
    
    curr = goal
    while tuple(curr) != tuple(start):
        path.append(curr)
        curr = tuple(parent[curr[0], curr[1]])
    path.append(start)
    path.reverse()
    
    return path, g_score[goal]