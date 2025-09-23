import matplotlib.pyplot as plt
import numpy as np
import os
from utils import pixels_to_lonlat_path

def create_and_save_plot(path_results, run_params, config, shared_data):
    run_id = run_params['run_id']
    
    # configで指定された短い名前を取得
    algo_short_name = run_params.get('algorithm', 'unknown').upper()

    output_folder = config['output_folder']
    dem = shared_data['dem']
    transform = shared_data['transform']
    map_to_lonlat_transformer = shared_data['map_to_lonlat_transformer']
    scale = config['scale']
    using_dummy_data = shared_data['using_dummy_data']
    psra_list = shared_data.get('psra_list', [])

    full_path = path_results['full_path']
    start_pixel = path_results['start_pixel']
    goal_pixel = path_results['goal_pixel']
    via_points_pixels = path_results['via_points_pixels']
    
    rows, cols = dem.shape
    c_coords, r_coords = np.meshgrid(np.arange(cols), np.arange(rows))
    
    if using_dummy_data:
        lon, lat = c_coords * (360.0/cols) - 180, -82 - (r_coords * (8.0/rows))
    else:
        xs, ys = transform * (c_coords * scale, r_coords * scale)
        lon, lat = map_to_lonlat_transformer.transform(xs, ys)
    
    theta, r_polar = np.deg2rad(lon), 90 + lat
    
    fig, ax = plt.subplots(figsize=(13, 13), subplot_kw={'projection': 'polar'})
    
    im = ax.pcolormesh(theta, r_polar, dem, cmap="terrain", shading='auto', vmin=np.nanmin(dem), vmax=np.nanmax(dem))
    
    if psra_list:
        all_psra_pixels = [p['pixel'] for p in psra_list]
        lon_pts, lat_pts = pixels_to_lonlat_path(
            all_psra_pixels, transform, map_to_lonlat_transformer, scale, using_dummy_data, dem.shape[1], dem.shape[0]
        )
        ax.scatter(np.deg2rad(lon_pts), 90 + lat_pts,
                   c='cyan', s=20, marker='o', label='All PSRA Locations', alpha=0.6, zorder=3)

    if full_path:
        lon_pts, lat_pts = pixels_to_lonlat_path(full_path, transform, map_to_lonlat_transformer, scale, using_dummy_data, dem.shape[1], dem.shape[0])
        ax.plot(np.deg2rad(lon_pts), 90 + lat_pts, c="red", lw=2.5, label=f"Final Path ({algo_short_name})", zorder=5)

    plot_points = {
        'Start': ([start_pixel], 'lime', 'P'), 
        'Goal': ([goal_pixel], 'yellow', 'X'), 
        'Waypoints': (via_points_pixels, 'magenta', 'D')
    }
    for label, (points, color, marker) in plot_points.items():
        if points:
            lon_pts, lat_pts = pixels_to_lonlat_path(points, transform, map_to_lonlat_transformer, scale, using_dummy_data, dem.shape[1], dem.shape[0])
            ax.scatter(np.deg2rad(lon_pts), 90 + lat_pts, c=color, s=150, marker=marker, label=label, zorder=10, edgecolors='black')

    # --- ▼▼▼ 問題3の修正：警告が出ない推奨される書き方へ変更 ▼▼▼ ---
    ax.set_rlim(0, 8)
    ax.set_theta_zero_location('N')
    ax.set_theta_direction(-1)
    
    # 緯度の目盛りとラベルを設定
    ax.set_rgrids(
        radii=[2, 4, 6, 8], 
        labels=['-88°S', '-86°S', '-84°S', '-82°S'],
        angle=22.5  # ラベルの位置を調整
    )
    # 経度の目盛りを設定
    ax.set_thetagrids(np.arange(0, 360, 45))
    # --- ▲▲▲ 修正ここまで ▲▲▲ ---

    ax.set_title(f"Path Planning for '{run_id}' using {algo_short_name}", pad=25)
    ax.legend(loc='upper right', bbox_to_anchor=(1.15, 1.05))
    fig.colorbar(im, ax=ax, orientation="vertical", pad=0.1, shrink=0.7).set_label("Elevation (m)")
    
    plt.tight_layout(pad=2.0)
    output_filename = os.path.join(output_folder, f"path_{run_id}.png")
    plt.savefig(output_filename, dpi=200)
    plt.close()
    
    print(f"[{run_id}] 結果を '{output_filename}' として保存しました。")