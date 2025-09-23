import numpy as np
import rasterio
import pandas as pd
from pyproj import Proj, Transformer
import os
from utils import lonlat_to_pixel

def load_and_prepare_data(config):
    """
    DEM, PSRAなどの共通データを読み込み、前処理を行う
    """
    scale = config['scale']
    
    # --- DEMデータの読み込み ---
    jp2_file = os.path.join("data", "LDEM_85S_40M.JP2")
    if os.path.exists(jp2_file):
        with rasterio.open(jp2_file) as src:
            dem_full = src.read(1).astype(np.float32)
            transform = src.transform
            src_crs = src.crs
        moon_geo_crs = rasterio.crs.CRS.from_string("+proj=longlat +a=1737400 +b=1737400 +no_defs")
        using_dummy_data = False
    else:
        print(f"警告: DEMファイル '{jp2_file}' が見つかりません。ダミーデータを使用します。")
        dem_full = np.random.rand(2000, 2000) * 1000 - 500
        transform = rasterio.transform.from_origin(-180, -80, 0.08, 0.08)
        src_crs = "EPSG:4326"; moon_geo_crs = src_crs
        using_dummy_data = True

    # --- 座標参照系の設定 ---
    try:
        csv_crs_proj = Proj(moon_geo_crs); map_crs_proj = Proj(src_crs)
        lonlat_to_map_transformer = Transformer.from_proj(csv_crs_proj, map_crs_proj, always_xy=True)
        map_to_lonlat_transformer = Transformer.from_proj(map_crs_proj, csv_crs_proj, always_xy=True)
    except Exception as e:
        print(f"CRS初期化失敗({e})。ダミーTransformerを使用。")
        class DummyTransformer:
            def transform(self, x, y): return x, y
        lonlat_to_map_transformer = DummyTransformer(); map_to_lonlat_transformer = DummyTransformer()

    # --- DEMデータの前処理 ---
    dem = dem_full[::scale, ::scale]
    dem[dem == -32768] = np.nan

    # --- PSRAリストの読み込み ---
    psra_list = []
    psra_file = os.path.join("data", "PSRA_ver1.csv")
    if os.path.exists(psra_file):
        try:
            psra_data = pd.read_csv(psra_file)
            psra_data.columns = psra_data.columns.str.strip()
            psra_data = psra_data[psra_data['Cent. Lat.'] < 0].copy()
            for _, row in psra_data.iterrows():
                r_pix, c_pix = lonlat_to_pixel(row['Cent. Long.'], row['Cent. Lat.'], lonlat_to_map_transformer, transform, scale)
                if 0 <= r_pix < dem.shape[0] and 0 <= c_pix < dem.shape[1]:
                    psra_list.append({'pixel': (r_pix, c_pix), 'area': row['Area (km2)'], 'perimeter': row['Perimeter (km)']})
            print(f"PSRAリスト読み込み完了: {len(psra_list)} 個")
        except Exception as e:
            print(f"PSRAリスト読み込み失敗: {e}")
    else:
        print(f"警告: PSRAファイル '{psra_file}' が見つかりません。")
        
    # --- パラメータ設定 ---
    energy_params = {'M': 15000, 'g': 1.62, 'r_roll': 0.01, 'v0': 1.5, 'beta': 0.5,'max_slope_degrees': 30.0}
    pixel_size_m = abs(transform.a) * scale if not using_dummy_data else 40 * scale
    
    # 共有データを辞書にまとめて返す
    return {
        'dem': dem, 'dem_full': dem_full, 'transform': transform,
        'lonlat_to_map_transformer': lonlat_to_map_transformer,
        'map_to_lonlat_transformer': map_to_lonlat_transformer, 
        'psra_list': psra_list, 'pixel_size_m': pixel_size_m, 
        'energy_params': energy_params, 'using_dummy_data': using_dummy_data
    }