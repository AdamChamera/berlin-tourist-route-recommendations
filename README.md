# Berlin Tourist Route Recommendations

## Project summary
Build an integrated street + POI + GTFS graph for Berlin (Mitte) and compute tourist routes.  
Processing is split into four Python scripts in `src/` that download or read data, enrich the street graph, integrate transit data, and produce a route map.

## New files in src/
- `src/step01_berlin_TEU_data.py`  
  - Downloads the Berlin (Mitte) street graph via OSMnx.  
  - Reads TEU CSV (`mq_hr_2024_12_file_mit_strasse_und_richtung.csv`).  
  - Groups TEU records by street and attaches them to matching graph edges as the `TEU_data` attribute.  
  - Saves intermediate GraphML and a PDF plot.

- `src/step02_berlin_POI_data.py`  
  - Fetches POIs from OpenStreetMap using OSMnx (default tags: `tourism` → `museum`, `gallery`).  
  - Filters point geometries and exports CSV / GPKG for inspection.  
  - Adds POIs as nodes (default: first 50) named `poi_<idx>` with attributes `x`, `y`, `poi_name`.  
  - Connects each POI to the nearest street edge by creating connecting edges.

- `src/step03_berlin_GTFS_data.py`  
  - Loads GTFS files (`stops.txt`, `stop_times.txt`, `trips.txt`, `shapes.txt`) and builds a directed GTFS graph.  
  - Maps `trip_id` → `shape_id`, constructs shape geometries and converts to WKT where applicable.  
  - Matches GTFS stops to nearest street nodes (KDTree) and integrates stops and transport edges into the city graph.

- `src/step04_berlin_tourist_route_recommendations.py`  
  - Loads the integrated graph (prefer `.gpickle` for complex attributes).  
  - Finds POI nodes by name and computes the shortest path (Dijkstra) between two POIs.  
  - Converts the path to lat/lon coordinates and saves an interactive Folium HTML map.

## Prerequisites
- OS: Linux (tested on Ubuntu)  
- Python: 3.8+  
- Recommended: use a virtual environment
```bash
python3 -m venv .venv
source .venv/bin/activate
```

## Dependencies (example)
```bash
pip install pandas networkx osmnx==2.0.4 geopandas shapely scipy matplotlib folium fiona pyproj rtree
```
Or use a `requirements.txt` and run:
```bash
pip install -r requirements.txt
```

## Input data (place in `src/` or run scripts from `src/`)
- TEU CSV: `mq_hr_2024_12_file_mit_strasse_und_richtung.csv`  
- GTFS folder: `src/GTFS/` containing:
  - `stops.txt`
  - `stop_times.txt`
  - `trips.txt`
  - `shapes.txt`

## Processing pipeline (run in order)
1. step01 — TEU and base graph
   ```bash
   cd src
   python3 step01_berlin_TEU_data.py
   ```
   Outputs:
   - `berlin_graf_Mitte_without_TEU.graphml`
   - `berlin_graph_Mitte_without_TEU.pdf`
   - `berlin_graf_Mitte_with_TEU.graphml`

2. step02 — POIs integration
   ```bash
   python3 step02_berlin_POI_data.py
   ```
   Outputs (examples):
   - `berlin_mitte_pois.csv`
   - `berlin_mitte_pois.gpkg`
   - `berlin_mitte_pois_points.csv` / `berlin_mitte_pois_points.gpkg`
   - `berlin_graf_Mitte_with_TEU_and_POI.graphml`

3. step03 — GTFS integration
   ```bash
   python3 step03_berlin_GTFS_data.py
   ```
   Outputs:
   - `berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.graphml`
   - `berlin_graph_with_gtfs_integrated.gpickle`

4. step04 — route computation and map
   ```bash
   python3 step04_berlin_tourist_route_recommendations.py
   ```
   Output:
   - `sciezka_na_mapie_berlina.html`

## Developer notes
- TEU data: attached to edge attribute `TEU_data` (list of dicts keyed by street name).  
- POIs: nodes named `poi_<idx>` with attributes `x`, `y`, `poi_name`.  
- GTFS stops: added as nodes with `type="gtfs_stop"` and zero-weight connection edges to nearest street nodes.  
- GTFS transport edges: marked `type="gtfs_transport"` and include `trip_id`, `shape_id`, `departure`, `arrival`, `geometry`.  
- Scripts unset `http_proxy` / `https_proxy` at start to avoid proxy issues with OSMnx.  
- If GraphML fails to serialize complex attributes, use the `.gpickle` binary output to preserve full Python objects.

## Troubleshooting
- OSMnx download failures: check network, proxy settings and OSMnx version.  
- Nearest-edge lookup may fail for some POIs — those POIs are logged and skipped.  
- GraphML read/write errors on complex attributes → use `.gpickle`.

## Customization
- Change `place_name` in scripts to process different area.  
- Edit `tags` in `step02_berlin_POI_data.py` to fetch other POI categories.  
- Remove `.head(50)` in `step02_berlin_POI_data.py` to include all POIs.

## License
- MIT