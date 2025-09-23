import numpy as np
from utils import lonlat_to_pixel

# --- ▼▼▼ 修正点：すべてのアルゴリズムを直接的かつ静的にインポートする ▼▼▼ ---
from algorithms.dijkstra import find_path as dijkstra_find_path
from algorithms.a_star import find_path as a_star_find_path
from algorithms.ga import find_path as ga_find_path
from algorithms.iterative_dijkstra import find_path as iterative_dijkstra_find_path
# --- ▲▲▲ 修正ここまで ▲▲▲ ---

def find_optimal_path(run_params, config, shared_data):
    """
    configに基づきアルゴリズムを呼び出す。
    静的インポートと辞書による確実なアルゴリズム選択。
    """
    dem = shared_data['dem']
    pixel_size_m = shared_data['pixel_size_m']
    energy_params = shared_data['energy_params']
    
    start_pixel = lonlat_to_pixel(run_params['start_lonlat'][0], run_params['start_lonlat'][1], shared_data['lonlat_to_map_transformer'], shared_data['transform'], config['scale'])
    goal_pixel = lonlat_to_pixel(run_params['goal_lonlat'][0], run_params['goal_lonlat'][1], shared_data['lonlat_to_map_transformer'], shared_data['transform'], config['scale'])
    start_pixel = (max(0, min(start_pixel[0], dem.shape[0]-1)), max(0, min(start_pixel[1], dem.shape[1]-1)))
    goal_pixel = (max(0, min(goal_pixel[0], dem.shape[0]-1)), max(0, min(goal_pixel[1], dem.shape[1]-1)))

    algorithm_name = run_params.get('algorithm', 'dijkstra').lower()
    algo_params = run_params.get('algorithm_params', {})

    # --- ▼▼▼ 修正点：インポート済みの関数を辞書から選択する ▼▼▼ ---
    algo_functions = {
        'dijkstra': dijkstra_find_path,
        'a_star': a_star_find_path,
        'ga': ga_find_path,
        'iterative_dijkstra': iterative_dijkstra_find_path,
    }
    
    if algorithm_name in algo_functions:
        algo_function = algo_functions[algorithm_name]
        print(f"[{run_params['run_id']}] アルゴリズム '{algorithm_name.upper()}' を使用して探索を開始します。")
    else:
        print(f"警告: アルゴリズム '{algorithm_name}' が見つかりません。Dijkstraを使用します。")
        algo_function = dijkstra_find_path
    # --- ▲▲▲ 修正ここまで ▲▲▲ ---
    
    full_path, total_energy, via_points_pixels = [], 0.0, []

    if algorithm_name == 'iterative_dijkstra':
        kwargs = algo_params.copy()
        kwargs['shared_data'] = shared_data
        kwargs['num_psra_waypoints'] = run_params.get('num_psra_waypoints', 0)
        full_path, total_energy, via_points_pixels = algo_function(
            dem, start_pixel, goal_pixel, pixel_size_m, energy_params, **kwargs
        )
    else:
        if shared_data.get('psra_list') and run_params.get('num_psra_waypoints', 0) > 0:
            temp_path, _ = dijkstra_find_path(dem, start_pixel, goal_pixel, pixel_size_m, energy_params)
            if temp_path:
                def calculate_psra_score(dist,area,perimeter):
                    ideal_log_area, ideal_log_perimeter = np.log10(50), np.log10(30); sigma_log_area, sigma_log_perimeter = np.log10(5), np.log10(5); w_dist, w_area, w_peri = 0.5, 0.25, 0.25; epsilon=1e-9;
                    score_dist = 1.0 / max(dist, epsilon); score_area = np.exp(-0.5 * ((np.log10(max(area, epsilon)) - ideal_log_area) / sigma_log_area)**2); score_perimeter = np.exp(-0.5 * ((np.log10(max(perimeter, epsilon)) - ideal_log_perimeter) / sigma_log_perimeter)**2)
                    return (score_dist**w_dist) * (score_area**w_area) * (score_perimeter**w_peri)
                temp_path_np = np.array(temp_path)
                psra_list_copy = shared_data.get('psra_list', []).copy()
                psra_candidates = [{'score': calculate_psra_score(np.min(np.linalg.norm(temp_path_np - np.array(psra['pixel']), axis=1)), psra['area'], psra['perimeter']), 'point': psra['pixel'], 'path_index': np.argmin(np.linalg.norm(temp_path_np - np.array(psra['pixel']), axis=1))} for psra in psra_list_copy]
                psra_candidates.sort(key=lambda x: x['score'], reverse=True)
                selected_psras = psra_candidates[:run_params['num_psra_waypoints']]
                selected_psras.sort(key=lambda x: x['path_index'])
                via_points_pixels = [psra['point'] for psra in selected_psras]
        
        all_points = [start_pixel] + via_points_pixels + [goal_pixel]
        for i in range(len(all_points) - 1):
            segment_start, segment_goal = all_points[i], all_points[i+1]
            print(f"  セグメント {i+1}/{len(all_points)-1}: {segment_start} -> {segment_goal} を探索中...")
            path_segment, energy_segment = algo_function(
                dem, segment_start, segment_goal, pixel_size_m, energy_params, **algo_params
            )
            if not path_segment:
                print(f"エラー: セグメント {segment_start} -> {segment_goal} の経路が見つかりませんでした。")
                full_path = []
                break
            full_path.extend(path_segment if not full_path else path_segment[1:])
            total_energy += energy_segment

    total_distance_m = 0
    if full_path:
        for i in range(len(full_path) - 1):
            p1, p2 = full_path[i], full_path[i+1]
            horiz_dist = pixel_size_m * np.sqrt((p2[1] - p1[1])**2 + (p2[0] - p1[0])**2)
            elev1, elev2 = dem[p1], dem[p2]
            dh = elev2 - elev1 if not np.isnan(elev1) and not np.isnan(elev2) else 0
            total_distance_m += np.sqrt(horiz_dist**2 + dh**2)

    path_found = bool(full_path)
    return {'path_found': path_found, 'full_path': full_path, 'total_energy': total_energy if path_found else 0, 'total_distance_m': total_distance_m, 'via_points_pixels': via_points_pixels, 'start_pixel': start_pixel, 'goal_pixel': goal_pixel}