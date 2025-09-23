import os
import time
import pandas as pd
import json
import argparse

from roverpathplanning import data_handler, pathfinder, visualizer

def main():
    """
    メイン実行関数
    """
    parser = argparse.ArgumentParser(description="Lunar Rover Path Planning")
    parser.add_argument(
        "--config",
        type=str,
        default="configs/config_dijkstra_10.json",  # デフォルトをconfigsに変更
        help="使用する設定ファイル (例: configs/config_dijkstra_10.json)"
    )
    args = parser.parse_args()

    script_start_time = time.time()

    # 1. 設定ファイルの読み込み
    print("--- 1. 設定ファイルの読み込み ---")
    try:
        with open(args.config, 'r') as f:
            config = json.load(f)
    except FileNotFoundError:
        print(f"エラー: {args.config} が見つかりません。")
        return


    # 2. 共通データの一括読み込みと前処理
    print("--- 2. 共通データ（DEM, PSRA）の読み込みと前処理 ---")
    shared_data = data_handler.load_and_prepare_data(config)
    print(f"-> 前処理完了 (処理時間: {time.time() - script_start_time:.2f} 秒)\n")

    # 3. 各シナリオをループ実行
    print(f"--- 3. {len(config['runs'])}件のシナリオを順次実行 ---")
    all_run_results = []
    
    for i, run_params in enumerate(config['runs']):
        run_start_time = time.time()
        print(f"\n({i+1}/{len(config['runs'])}) シナリオ '{run_params['run_id']}' を開始...")

        # 経路探索の実行
        path_results = pathfinder.find_optimal_path(run_params, config, shared_data)

        # 結果の可視化
        visualizer.create_and_save_plot(path_results, run_params, config, shared_data)

        # 結果の集計
        execution_time = time.time() - run_start_time
        summary = {
            "run_id": run_params['run_id'],
            "execution_time_s": round(execution_time, 2),
            "total_energy_MJ": round(path_results['total_energy'] / 1e6, 2) if path_results['path_found'] else 0,
            "total_distance_km": round(path_results['total_distance_m'] / 1000, 2) if path_results['path_found'] else 0,
            "start_lonlat": run_params['start_lonlat'],
            "goal_lonlat": run_params['goal_lonlat'],
            "num_psra_waypoints": run_params['num_psra_waypoints'],
            "path_found": "Yes" if path_results['path_found'] else "No"
        }
        all_run_results.append(summary)
        print(f"シナリオ '{run_params['run_id']}' 完了 (処理時間: {summary['execution_time_s']:.2f} 秒)")

    # 4. 全結果をCSVに保存
    # print("\n--- 4. 全結果をCSVファイルに集計 ---")
    # results_df = pd.DataFrame(all_run_results)
    # summary_path = os.path.join(output_folder, "summary_results.csv")
    # results_df.to_csv(summary_path, index=False, encoding='utf-8-sig')
    # print(f"集計結果を '{summary_path}' に保存しました。")

    # --- 4. 全結果をCSVに保存 ---
    print("\n--- 4. 全結果をCSVファイルに集計 ---")

    # config内の output_folder を使用
    output_folder = config.get("output_folder", "results")
    os.makedirs(output_folder, exist_ok=True)  # フォルダがなければ作成

    summary_path = os.path.join(output_folder, "summary_results.csv")
    results_df = pd.DataFrame(all_run_results)
    results_df.to_csv(summary_path, index=False, encoding='utf-8-sig')
    print(f"集計結果を '{summary_path}' に保存しました。")

    
    print(f"\n=== 全ての処理が完了しました | 総実行時間: {time.time() - script_start_time:.2f} 秒 ===")

if __name__ == "__main__":
    main()