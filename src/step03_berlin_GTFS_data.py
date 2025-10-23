import pandas as pd
import networkx as nx
from scipy.spatial import KDTree
import pickle

# Wczytaj dane GTFS
stops = pd.read_csv("GTFS/stops.txt")
stop_times = pd.read_csv("GTFS/stop_times.txt")
trips = pd.read_csv("GTFS/trips.txt")
shapes = pd.read_csv("GTFS/shapes.txt")
print(stops.head(10))
print(stop_times.head(10))
print(trips.head(10))
print(shapes.head(10))


# Zbuduj graf GTFS
G_gtfs = nx.DiGraph()
print("stworzono graf GTFS")

# Dodaj wierzcholki (przystanki)
for _, row in stops.iterrows():
    print(row["stop_name"])
    G_gtfs.add_node(row["stop_id"], 
                    name=row["stop_name"], 
                    lat=row["stop_lat"], 
                    lon=row["stop_lon"])
print("dodano wierzcholki GTFS - przystanki")

# Mapowanie trip_id na shape_id
trip_to_shape = trips.set_index("trip_id")["shape_id"].to_dict()

# Geometria shape_id na liste punktow
shape_geometries = shapes.sort_values("shape_pt_sequence").groupby("shape_id").apply(
    lambda df: list(zip(df["shape_pt_lat"], df["shape_pt_lon"]))
).to_dict()
print("geometrie shape_id zbudowane")

# Dodaj krawedzie miedzy przystankami # to zajmuje najwięcej czasu
for trip_id, group in stop_times.groupby("trip_id"):
    group_sorted = group.sort_values("stop_sequence")
    shape_id = trip_to_shape.get(trip_id)
    geometry = shape_geometries.get(shape_id, None)

    prev_row = None
    for _, row in group_sorted.iterrows():
        if prev_row is not None:
            G_gtfs.add_edge(prev_row["stop_id"], row["stop_id"],
                            trip_id=trip_id,
                            shape_id=shape_id,
                            departure=prev_row["departure_time"],
                            arrival=row["arrival_time"],
                            geometry=geometry)
        prev_row = row
print("dodano krawedzie GTFS piedzy przystankami")

# Wczytaj graf miasta
G_city = nx.read_graphml("berlin_graf_Mitte_with_TEU_and_POI.graphml")
print("wczytano graf miasta")

# Dopasuj przystanki GTFS do najbliższych węzłów ulicznych
city_coords = []
city_node_ids = []

for node_id, data in G_city.nodes(data=True):
    if "x" in data and "y" in data:
        city_coords.append((float(data["y"]), float(data["x"])))  # lat, lon
        city_node_ids.append(node_id)

tree = KDTree(city_coords)

stop_to_city_node = {}
for _, row in stops.iterrows():
    stop_coord = (row["stop_lat"], row["stop_lon"])
    dist, idx = tree.query(stop_coord)
    closest_node_id = city_node_ids[idx]
    stop_to_city_node[row["stop_id"]] = closest_node_id
print("dopasowano przystanki GTFS do najblizszych wezlow ulicznych")

# Dodaj przystanki do grafu miasta i polaczenia z ulicami
for stop_id, city_node_id in stop_to_city_node.items():
    stop_data = G_gtfs.nodes[stop_id]
    G_city.add_node(stop_id,
                    lat=stop_data["lat"],
                    lon=stop_data["lon"],
                    type="gtfs_stop")
    G_city.add_edge(stop_id, city_node_id, type="connection", weight=0)
    G_city.add_edge(city_node_id, stop_id, type="connection", weight=0)
print("dodano przystanki GTFS do grafu miasta i polaczenia z ulicami")

# Dodaj krawedzie transportowe miedzy przystankami
for u, v, data in G_gtfs.edges(data=True):
    if u in G_city.nodes and v in G_city.nodes:
        G_city.add_edge(u, v,
                        type="gtfs_transport",
                        trip_id=data.get("trip_id"),
                        shape_id=data.get("shape_id"),
                        departure=data.get("departure"),
                        arrival=data.get("arrival"),
                        geometry=data.get("geometry"))
print("dodano krawedzie transportowe miedzy przystankami GTFS w grafie miasta")

# # Zapisz wynikowy graf do .gpickle (pełne dane, bez modyfikacji, plik binarny)
# nx.write_gpickle(G_city, "berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle")
# print("Dane GTFS zostały dodane do grafu i zapisane jako berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle.")

# # Konwersja geometry do string (jeśli jest listą)
# for u, v, data in G_city.edges(data=True):
#     if isinstance(data.get("geometry"), list):
#         print(data["geometry"])
#         data["geometry"] = str(data["geometry"])
#         print(data["geometry"])

# Konwersja geometry do WKT (jeśli jest listą)
for u, v, data in G_city.edges(data=True):
    geom = data.get("geometry")
    if isinstance(geom, list):
        try:
            line = LineString(geom)
            data["geometry"] = line.wkt
        except Exception as e:
            print(f"Błąd konwersji geometrii dla krawędzi {u}-{v}: {e}")
            del data["geometry"]  # opcjonalnie usuń, jeśli nie da się skonwertować

# Zapisz wynikowy graf do .graphml (czytelny, zgodny z GIS)
nx.write_graphml(G_city, "berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.graphml")
print("Dane GTFS zostały dodane do grafu i zapisane jako berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.graphml.")

# Zapisz wynikowy graf do .gpickle (pełne dane, bez modyfikacji, plik binarny)
with open("berlin_graph_with_gtfs_integrated.gpickle", "wb") as f:
    pickle.dump(G_city, f)    
# nx.write_gpickle(G_city, "berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle")
print("Dane GTFS zostały dodane do grafu i zapisane jako berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle.")

