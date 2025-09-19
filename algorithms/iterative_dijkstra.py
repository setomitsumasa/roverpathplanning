import numpy as np
from algorithms.dijkstra import find_path as simple_dijkstra_find_path

def find_path(dem, start, goal, pixel_size, energy_params, **kwargs):
    """
    num_psra_waypointsで指定された回数だけ、経路計算と最寄りPSRAの中継点追加を繰り返す
    逐次改良型のダイクストラ法。
    """
    num_iterations = kwargs.get('num_psra_waypoints', 0)
    
    if num_iterations == 0:
        # 中継点を探さない場合、中継点リストは空
        path, energy = simple_dijkstra_find_path(dem, start, goal, pixel_size, energy_params)
        return path, energy, []

    shared_data = kwargs.get('shared_data', {})
    psra_list = shared_data.get('psra_list', []).copy()

    if not psra_list:
        print("警告: PSRAリストが空です。中継点を探さず、直接経路を計算します。")
        path, energy = simple_dijkstra_find_path(dem, start, goal, pixel_size, energy_params)
        return path, energy, []

    waypoints = []
    for i in range(num_iterations):
        print(f"  Iteration {i+1}/{num_iterations}: 中継点を探索中...")
        
        points_sequence = [start] + waypoints + [goal]
        current_path = []
        for j in range(len(points_sequence) - 1):
            p1, p2 = points_sequence[j], points_sequence[j+1]
            path_seg, _ = simple_dijkstra_find_path(dem, p1, p2, pixel_size, energy_params)
            if not path_seg:
                print(f"    エラー: {p1} -> {p2} の経路が見つかりません。探索を中断します。")
                return _calculate_final_path(dem, start, waypoints, goal, pixel_size, energy_params)
            current_path.extend(path_seg if not current_path else path_seg[1:])
        
        available_psras = [p for p in psra_list if p['pixel'] not in waypoints and p['pixel'] not in [start, goal]]
        if not available_psras:
            print("    利用可能なPSRAがなくなりました。繰り返しを終了します。")
            break

        best_psra_to_add = None
        min_dist = np.inf
        current_path_np = np.array(current_path)
        for psra in available_psras:
            dist = np.min(np.linalg.norm(current_path_np - np.array(psra['pixel']), axis=1))
            if dist < min_dist:
                min_dist = dist
                best_psra_to_add = psra['pixel']
        
        if best_psra_to_add:
            waypoints.append(best_psra_to_add)
            waypoints.sort(key=lambda p: simple_dijkstra_find_path(dem, start, p, pixel_size, energy_params)[1])
            print(f"    中継点を追加: {best_psra_to_add} -> 現在の中継点: {waypoints}")

    print("\n全中継点の探索が完了。最終経路を計算します。")
    return _calculate_final_path(dem, start, waypoints, goal, pixel_size, energy_params)

def _calculate_final_path(dem, start, waypoints, goal, pixel_size, energy_params):
    """最終的な中継点リストを使って、全長経路、総エネルギー、中継点リストを返す"""
    final_points = [start] + waypoints + [goal]
    final_path = []
    total_energy = 0
    for i in range(len(final_points) - 1):
        p1, p2 = final_points[i], final_points[i+1]
        path_seg, energy_seg = simple_dijkstra_find_path(dem, p1, p2, pixel_size, energy_params)
        if not path_seg: 
            # 失敗した場合も、それまでに見つけたwaypointsを返す
            return [], np.inf, waypoints
        final_path.extend(path_seg if not final_path else path_seg[1:])
        total_energy += energy_seg
    # ▼▼▼ ここを修正 ▼▼▼
    # 成功した場合、3つの値を返す
    return final_path, total_energy, waypoints
    # ▲▲▲ 修正ここまで ▲▲▲