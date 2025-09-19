import numpy as np
import heapq
from utils import energy_consumption

def find_path(dem, start, goal, pixel_size, energy_params, **kwargs):
    """ダイクストラ法でエネルギー消費ベースの最短経路を探索する（単純なS→G）"""
    rows, cols = dem.shape
    dist = np.full((rows, cols), np.inf)
    parent = np.full((rows, cols, 2), -1, dtype=int)
    dist[start] = 0
    pq = [(0, start)]
    path_found = False

    while pq:
        d, (r, c) = heapq.heappop(pq)
        if d > dist[r, c]: continue
        if (r, c) == goal:
            path_found = True
            break
        for dr, dc in [(0,1), (0,-1), (1,0), (-1,0), (1,1), (1,-1), (-1,1), (-1,-1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if np.isnan(dem[nr, nc]) or np.isnan(dem[r,c]): continue
                horiz_dist = pixel_size * np.sqrt(dr**2 + dc**2)
                dh = dem[nr, nc] - dem[r, c]
                move_energy_cost = energy_consumption(dh, horiz_dist, **energy_params)
                if np.isinf(move_energy_cost): continue
                new_dist = dist[r,c] + move_energy_cost
                if new_dist < dist[nr, nc]:
                    dist[nr, nc] = new_dist
                    parent[nr, nc] = [r, c]
                    heapq.heappush(pq, (new_dist, (nr, nc)))
    
    path = []
    if not path_found: return [], np.inf
    
    curr = goal
    while tuple(curr) != tuple(start):
        path.append(curr)
        parent_coords = parent[curr[0], curr[1]]
        if parent_coords[0] == -1: break
        curr = (parent_coords[0], parent_coords[1])
    path.append(start)
    path.reverse()
    
    return path, dist[goal]