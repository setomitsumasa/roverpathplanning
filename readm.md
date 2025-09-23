# 🌙Lunar Rover Path Planning & Evaluation Tool

- [🌙Lunar Rover Path Planning \& Evaluation Tool](#lunar-rover-path-planning--evaluation-tool)
  - [1. Overview](#1-overview)
  - [2. Features](#2-features)
  - [3. Directory Structure](#3-directory-structure)
  - [4. Module Descriptions](#4-module-descriptions)
  - [5. Setup](#5-setup)
  - [6. Usage](#6-usage)
    - [Configuration File](#configuration-file)
  - [7. Outputs](#7-outputs)
    - [1. Path Visualization Map (PNG)](#1-path-visualization-map-png)
    - [2. Summary Results (CSV)](#2-summary-results-csv)
- [🌙日本語ver.](#月面探査ローバー経路探索評価ツール-lunar-rover-path-planning--evaluation-tool)


## 1. Overview

This project is a simulation tool for calculating and evaluating optimal traverse paths for a rover exploring the south polar region of the Moon.Based on lunar Digital Elevation Model (DEM) data and a list of Permanently Shadowed Regions (PSRs), this tool finds an optimal path from a given start point to a goal point, considering the following constraints:

-   **Minimization of Energy Consumption:** Selects a path that minimizes the rover's total energy consumption, calculated using a physics-based model that accounts for slope and distance.
-   **Achievement of Scientific Objectives:** The path must visit a specified number of **Permanently Shadowed Regions (PSRs)**.
-   **Safety Assurance:** The rover avoids terrain that exceeds its maximum traversable slope angle.

The tool also supports the comparison of multiple pathfinding algorithms, such as Dijkstra's and A*.



## 2. Features

-   **Realistic Cost Function:** Utilizes an energy model that considers lunar gravity, rover mass, and terrain slope.
-   **Multi-Algorithm Support:** Capable of executing pathfinding using various algorithms like Dijkstra, A*, and Genetic Algorithm (GA).
-   **Waypoint Navigation:** Supports complex path planning that includes visits to multiple scientifically valuable PSRs.
-   **Configuration File Driven:** Allows for batch execution of multiple scenarios (start/goal points, algorithms, etc.) using a single JSON configuration file.
-   **Automated Visualization and Summary:** Automatically generates PNG images of the planned paths and a CSV file summarizing key metrics (computation time, total energy, total distance, etc.) for all scenarios.

## 3. Directory Structure

```
.
├── algorithms/               # Pathfinding algorithm implementations
│   ├── dijkstra.py
│   ├── a_star.py
│   ├── ga.py
│   └── iterative_dijkstra.py
├── configs/                  # Execution configuration files
│   └── config_dijkstra_10.json
├── data/                     # Input data
│   ├── LDEM_85S_40M.JP2      # Lunar south pole DEM
│   └── PSRA_ver1.csv         # List of PSRs
├── outputs/                  # Output results
│   ├── path_run_01_dijkstra_10.png
│   └── summary_results.csv
├── roverpathplanning/        # Main source code
│   ├── __init__.py
│   ├── data_handler.py       # Data loading and preprocessing
│   ├── main.py               # Main execution script
│   ├── pathfinder.py         # Pathfinding execution management
│   └── visualizer.py         # Results visualization
├── .gitignore
├── readme.md                 # This file
└── requirements.txt          # Python dependencies
```

## 4. Module Descriptions

-   **`main.py`**: The entry point for the project. It reads the configuration file and calls other modules in sequence to manage the entire process.
-   **`data_handler.py`**: Loads the `LDEM` (elevation) and `PSRA` (Permanently Shadowed Regions) data. It handles preprocessing tasks such as coordinate system transformations and data downsampling to prepare it for pathfinding.
-   **`pathfinder.py`**: The core of the pathfinding logic. It invokes the specified algorithm from the `algorithms` directory to compute the optimal path connecting the start, waypoints, and goal.
-   **`visualizer.py`**: Generates visualizations of the results using `matplotlib`. It plots the path computed by `pathfinder` over the DEM data and saves it as a PNG file.
-   **`utils.py`**: Contains utility functions shared across multiple modules, such as coordinate transformations and energy consumption calculations. The `energy_consumption` function is critical for defining the path cost.
-   **`algorithms/`**: Contains the specific implementations of the pathfinding algorithms. Each file provides a `find_path` function that searches for a route based on the given terrain data and cost function.

## 5. Setup

**Requirements:** Python 3.8 or higher

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/your-username/your-repository-name.git](https://github.com/your-username/your-repository-name.git)
    cd your-repository-name
    ```

2.  **Create and activate a virtual environment (recommended):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3.  **Install dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

## 6. Usage

Execute `main.py` as a module from the command line. Specify the desired configuration file using the `--config` argument.

```bash
python -m roverpathplanning.main --config configs/config_dijkstra_10.json
```

This command will run the pathfinding process for the 10 scenarios defined in `config_dijkstra_10.json`, using the Dijkstra algorithm. Upon completion, the results will be saved in the `outputs/` directory.

### Configuration File

You can customize experiments by editing the JSON files in the `configs/` directory.

-   `output_folder`: The name of the directory where results will be saved.
-   `scale`: The resolution scale for the DEM data (a larger value results in a coarser map but faster computation).
-   `runs`: A list of scenarios to execute.
    -   `run_id`: A unique identifier for each run.
    -   `algorithm`: The name of the algorithm to use (e.g., `dijkstra`, `a_star`).
    -   `start_lonlat`: The start coordinates as `[longitude, latitude]`.
    -   `goal_lonlat`: The goal coordinates as `[longitude, latitude]`.
    -   `num_psra_waypoints`: The number of PSRs to visit en route.

**▼ Example `config_dijkstra_10.json`:**
```json
{
    "output_folder": "outputs",
    "scale": 4,
    "runs": [
        {
            "run_id": "run_01_dijkstra_10",
            "algorithm": "dijkstra",
            "start_lonlat": [120.0, -88.0],
            "goal_lonlat": [-30.0, -89.0],
            "num_psra_waypoints": 2
        },
        {
            "run_id": "run_02_dijkstra_10",
            "algorithm": "dijkstra",
            "start_lonlat": [0.0, -89.5],
            "goal_lonlat": [150.0, -88.5],
            "num_psra_waypoints": 3
        }
    ]
}
```

## 7. Outputs

Two types of files are generated in the specified output folder (default is `outputs/`).

### 1. Path Visualization Map (PNG)

A polar plot visualizing the path is saved for each scenario (run).

-   **Background:** Lunar south pole elevation
-   **Red Line:** The generated optimal path
-   **Green 'P'**: Start point
-   **Yellow 'X'**: Goal point
-   **Magenta 'D'**: Visited PSR waypoints
-   **Cyan Dots:** All candidate PSR locations

![Example visualization of pathfinding results](./pathfinding_results_dijkstra_10/path_run_01_dijkstra_10.png)

### 2. Summary Results (CSV)

A `summary_results.csv` file is generated, containing a summary of all scenarios.

| run_id              | execution_time_s | total_energy_MJ | total_distance_km | path_found |
| :------------------ | :--------------- | :-------------- | :---------------- | :--------- |
| run_01_dijkstra_10  | 15.23            | 45.81           | 2.54              | Yes        |
| run_02_dijkstra_10  | 21.05            | 62.11           | 3.12              | Yes        |
| ...                 | ...              | ...             | ...               | ...        |

# 🌙月面探査ローバー経路探索・評価ツール (Lunar Rover Path Planning & Evaluation Tool)

- [🌙月面探査ローバー経路探索・評価ツール (Lunar Rover Path Planning \& Evaluation Tool)](#月面探査ローバー経路探索評価ツール-lunar-rover-path-planning--evaluation-tool)
  - [1. 概要](#1-概要-overview)
  - [2. 特徴](#2-特徴-features)
  - [3. ディレクトリ構造](#3-ディレクトリ構造-directory-structure)
  - [4. 実装モジュールの解説](#4-実装モジュールの解説)
  - [5. セットアップ](#5-セットアップ-setup)
  - [6. 使い方](#6-使い方-usage)
    - [設定ファイル](#設定ファイル)
  - [7. 出力結果](#7-出力結果-outputs)
    - [1. 経路可視化マップ](#1-経路可視化マップ-png)
    - [2. 集計結果](#2-集計結果-csv)

## 1. 概要 (Overview)

このプロジェクトは、月面の南極地域を探査するローバーのための最適な移動経路を計算・評価するためのシミュレーションツールです。月面地形データ(DEM)と永久影領域(PSRA)の情報を基に、指定されたスタート地点からゴール地点まで、以下の制約を考慮した最適な経路を探索します。

-   **エネルギー消費の最小化:** 傾斜や移動距離に基づく物理モデルを用いて、ローバーの総消費エネルギーが最も少なくなる経路を選択します。
-   **科学的探査目標の達成:** 経路の途中で、指定された数の**永久影領域 (PSRA)** を経由します。
-   **安全性の確保:** ローバーが移動可能な最大傾斜角を超える地形を避けます。

ダイクストラ法、A\*アルゴリズムなど、複数の経路探索アルゴリズムを比較・評価する機能も備えています。



## 2. 特徴 (Features)

-   **現実的なコスト関数:** 月の重力、ローバーの質量、地形の傾斜を考慮したエネルギーモデルを使用。
-   **複数アルゴリズム対応:** Dijkstra, A\*, Genetic Algorithm (GA) などのアルゴリズムを切り替えて経路探索を実行可能。
-   **経由地設定:** 科学的に価値の高い永久影領域(PSRA)を複数経由する複雑な経路計画に対応。
-   **設定ファイル駆動:** JSON形式の設定ファイル一つで、複数のシナリオ（スタート・ゴール地点、使用アルゴリズムなど）を一括実行可能。
-   **結果の自動可視化と集計:** 各シナリオの経路図をPNG画像として、全シナリオの統計データ（計算時間、総エネルギー、総距離など）をCSVファイルとして自動的に出力。

## 3. ディレクトリ構造 (Directory Structure)

```
.
├── algorithms/               # 経路探索アルゴリズムの実装
│   ├── dijkstra.py
│   ├── a_star.py
│   ├── ga.py
│   └── iterative_dijkstra.py
├── configs/                  # 実行設定ファイル
│   └── config_dijkstra_10.json
├── data/                     # 入力データ
│   ├── LDEM_85S_40M.JP2      # 月面南極の標高データ (DEM)
│   └── PSRA_ver1.csv         # 永久影領域のリスト (PSRA)
├── outputs/                  # 出力結果
│   ├── path_run_01_dijkstra_10.png
│   └── summary_results.csv
├── roverpathplanning/        # メインソースコード
│   ├── __init__.py
│   ├── data_handler.py       # データ読み込み・前処理
│   ├── main.py               # メイン実行スクリプト
│   ├── pathfinder.py         # 経路探索の実行管理
│   └── visualizer.py         # 結果の可視化
├── .gitignore
├── readme.md                 # このファイル
└── requirements.txt          # 依存ライブラリ
```

## 4. 実装モジュールの解説

-   **`main.py`**:
    プロジェクト全体のエントリーポイント。設定ファイルを読み込み、各モジュールを順に呼び出して処理全体を管理します。

-   **`data_handler.py`**:
    `LDEM` (標高)データと`PSRA` (永久影)データを読み込みます。座標系の変換やデータの間引きなど、経路探索に適した形式への前処理を担当します。

-   **`pathfinder.py`**:
    経路探索の心臓部。設定ファイルで指定されたアルゴリズムを `algorithms` ディレクトリから呼び出し、スタート、経由地、ゴールをつなぐ最適な経路を計算します。

-   **`visualizer.py`**:
    `pathfinder`によって計算された経路データとDEMデータを基に、`matplotlib`を用いて結果を可視化し、PNGファイルとして保存します。

-   **`utils.py`**:
    座標変換やエネルギー消費計算など、複数のモジュールから共通して利用される補助的な関数群。特に `energy_consumption` 関数が経路のコストを定義する上で重要です。

-   **`algorithms/`**:
    経路探索アルゴリズムの具体的な実装が格納されています。各ファイルは、与えられた地形データとコスト関数に基づいて経路を探索する`find_path`関数を提供します。

## 5. セットアップ (Setup)

**必要なもの:** Python 3.8以上

1.  **リポジトリをクローン:**
    ```bash
    git clone [https://github.com/your-username/your-repository-name.git](https://github.com/your-username/your-repository-name.git)
    cd your-repository-name
    ```

2.  **仮想環境の作成と有効化 (推奨):**
    ```bash
    python -m venv venv
    source venv/bin/activate  # Windowsの場合は venv\Scripts\activate
    ```

3.  **依存ライブラリのインストール:**
    ```bash
    pip install -r requirements.txt
    ```

## 6. 使い方 (Usage)

`main.py`をモジュールとして実行します。`--config`引数で実行したい設定ファイルを指定してください。

```bash
python -m roverpathplanning.main --config configs/config_dijkstra_10.json
```

このコマンドは、`config_dijkstra_10.json`ファイルに定義された10個のシナリオ（スタートとゴールのペア）に対して、Dijkstraアルゴリズムを用いた経路探索を順次実行します。
実行が完了すると、結果は`outputs/`ディレクトリに保存されます。

### 設定ファイル

`configs/`内のJSONファイルを編集することで、実験内容を自由にカスタマイズできます。

-   `output_folder`: 結果を保存するディレクトリ名。
-   `scale`: DEMデータの解像度スケール（値が大きいほど粗くなるが計算は速い）。
-   `runs`: 実行するシナリオのリスト。
    -   `run_id`: 各実行のユニークなID。
    -   `algorithm`: 使用するアルゴリズム名 (`dijkstra`, `a_star`など)。
    -   `start_lonlat`: スタート地点の [経度, 緯度]。
    -   `goal_lonlat`: ゴール地点の [経度, 緯度]。
    -   `num_psra_waypoints`: 経由するPSRAの数。

**▼ `config_dijkstra_10.json` の例:**
```json
{
    "output_folder": "outputs",
    "scale": 4,
    "runs": [
        {
            "run_id": "run_01_dijkstra_10",
            "algorithm": "dijkstra",
            "start_lonlat": [120.0, -88.0],
            "goal_lonlat": [-30.0, -89.0],
            "num_psra_waypoints": 2
        },
        {
            "run_id": "run_02_dijkstra_10",
            "algorithm": "dijkstra",
            "start_lonlat": [0.0, -89.5],
            "goal_lonlat": [150.0, -88.5],
            "num_psra_waypoints": 3
        }
    ]
}
```

## 7. 出力結果 (Outputs)

指定された出力フォルダ（デフォルトは `outputs/`）に以下の2種類のファイルが生成されます。

### 1. 経路可視化マップ (PNG)

各シナリオ（run）に対して、経路を可視化した極座標プロットの画像が保存されます。

-   **背景:** 月面南極の標高
-   **赤線:** 生成された最適経路
-   **緑の'P'**: スタート地点
-   **黄色の'X'**: ゴール地点
-   **マゼンタの'D'**: 経由したPSRA地点
-   **水色の点:** 全てのPSRA候補地

![結果の可視化例](./pathfinding_results_dijkstra_10/path_run_01_dijkstra_10.png)

### 2. 集計結果 (CSV)

全シナリオの結果をまとめた `summary_results.csv` が生成されます。

| run\_id | execution\_time\_s | total\_energy\_MJ | total\_distance\_km | path\_found |
| :--- | :--- | :--- | :--- | :--- |
| run\_01\_dijkstra\_10 | 15.23 | 45.81 | 2.54 | Yes |
| run\_02\_dijkstra\_10 | 21.05 | 62.11 | 3.12 | Yes |
| ... | ... | ... | ... | ... |