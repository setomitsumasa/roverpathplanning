import numpy as np

def energy_consumption(dh, horiz_dist, **energy_params):
    """
    2点間の移動におけるエネルギー消費量を計算する。
    物理モデルに基づいており、アルゴリズムから独立している。
    """
    if horiz_dist < 1e-6:
        return np.inf
    
    # 傾斜のsinθを計算
    slope_sin = dh / np.sqrt(dh**2 + horiz_dist**2)
    
    # 傾斜角（度）を計算
    # np.arcsinはラジアンを返すため、np.degreesで度に変換
    slope_degrees = np.degrees(np.arcsin(slope_sin))

    # パラメータを取得（なければデフォルトで30度）
    max_slope_degrees = energy_params.get('max_slope_degrees', 30.0)

    # 制約チェック：最大傾斜角（登りも下りも）を超えていたらコストを無限大にする
    if abs(slope_degrees) > max_slope_degrees:
        return np.inf
        

    v = energy_params.get('v0', 1.5) * (1 - energy_params.get('beta', 0.5) * slope_sin)
    v = max(v, 0.1)
    
    p = v * (energy_params.get('M', 15000) * energy_params.get('g', 1.62) * energy_params.get('r_roll', 0.01) + \
             energy_params.get('M', 15000) * energy_params.get('g', 1.62) * max(slope_sin, 0))
    
    delta_t = horiz_dist / v
    return p * delta_t


def lonlat_to_pixel(lon, lat, transformer, affine_transform, scale=1):
    """緯度経度をピクセル座標に変換する"""
    try:
        proj_x, proj_y = transformer.transform(lon, lat)
        col, row = ~affine_transform * (proj_x, proj_y)
        return int(row // scale), int(col // scale)
    except Exception:
        # ダミーデータ用のフォールバック
        return int(lat), int(lon)

def pixels_to_lonlat_path(points_list, transform, map_to_lonlat_transformer, scale, using_dummy_data, cols=0, rows=0):
    """ピクセル座標のリストを緯度経度のリストに変換する"""
    if not points_list:
        return [], []
    r_pix, c_pix = zip(*points_list)
    if using_dummy_data:
        lon_path = np.array(c_pix) * (360.0 / cols) - 180
        lat_path = -82 - (np.array(r_pix) * (8.0 / rows))
    else:
        xs, ys = transform * (np.array(c_pix) * scale, np.array(r_pix) * scale)
        lon_path, lat_path = map_to_lonlat_transformer.transform(xs, ys)
    return lon_path, lat_path

# ▼▼▼ この関数が不足していました ▼▼▼
def line_pixels(p0, p1):
    """2点間を直線で結ぶピクセル座標のリストを返す"""
    r0, c0 = p0
    r1, c1 = p1
    length = int(max(abs(r1 - r0), abs(c1 - c0))) + 1
    if length <= 1:
        return [p0]
    rs = np.linspace(r0, r1, length).round().astype(int)
    cs = np.linspace(c0, c1, length).round().astype(int)
    path = list(zip(rs.tolist(), cs.tolist()))
    # 重複を削除
    compact_path = [path[0]]
    for point in path[1:]:
        if point != compact_path[-1]:
            compact_path.append(point)
    return compact_path
# ▲▲▲ 追加ここまで ▲▲▲