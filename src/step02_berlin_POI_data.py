import osmnx as ox
import networkx as nx
from shapely.geometry import Point
import os

print(ox.__version__)  # 2.0.4

# Wyłączenie proxy jeśli wymagane
os.environ["http_proxy"] = ""
os.environ["https_proxy"] = ""

# Wczytaj graf drogowy Berlina (dzielnica Mitte)
G = ox.load_graphml("berlin_graf_Mitte_with_TEU.graphml")
place_name = "Mitte, Berlin, Germany"
# G = ox.graph_from_place(place_name, network_type='all')

# Pobierz atrakcje turystyczne (POI) w dzielnicy Mitte z OpenStreetMap (i zapisz do wglądu)
# tags = {'tourism': True}
# tags = {'tourism': ['museum', 'gallery', 'attraction']}
tags = {'tourism': ['museum', 'gallery']}
pois = ox.features_from_place(place_name, tags)
pois.drop(columns='geometry').to_csv("berlin_mitte_pois.csv", index=False)
pois.to_file("berlin_mitte_pois.gpkg", driver="GPKG")

# Przefiltruj POI, które mają współrzędne punktowe
pois_points = pois[pois.geometry.type == 'Point']
pois_points.drop(columns='geometry').to_csv("berlin_mitte_pois_points.csv", index=False)
pois_points.head(50).drop(columns='geometry').to_csv("berlin_mitte_pois_points_head50.csv", index=False)
pois_points.to_file("berlin_mitte_pois_points.gpkg", driver="GPKG")
pois_points.head(50).to_file("berlin_mitte_pois_points_head50.gpkg", driver="GPKG")

# Dodaj POI jako nowe węzły do grafu
for idx, poi in pois_points.head(50).iterrows():
    poi_geom = poi.geometry
    poi_name = poi.get('name', f'POI_{idx}')
    print(poi_name, poi_geom)

    # Znajdź najbliższą krawędź w grafie
    try:
        u, v, key = ox.distance.nearest_edges(G, poi_geom.x, poi_geom.y)
    except Exception as e:
        print(f"!! Nie udało się znaleźć krawędzi dla POI {poi_name}: {e}")
        continue

    # Dodaj nowy węzeł POI
    new_node_id = f"poi_{idx}"
    G.add_node(new_node_id, x=poi_geom.x, y=poi_geom.y, poi_name=poi_name)

    dist_u = ox.distance.great_circle(G.nodes[u]['y'], G.nodes[u]['x'], poi_geom.y, poi_geom.x)
    dist_v = ox.distance.great_circle(poi_geom.y, poi_geom.x, G.nodes[v]['y'], G.nodes[v]['x'])

    G.add_edge(u, new_node_id, key=0, length=dist_u)
    G.add_edge(new_node_id, v, key=0, length=dist_v)

# Zapisz zmodyfikowany graf do pliku GraphML
ox.save_graphml(G, filepath="berlin_graf_Mitte_with_TEU_and_POI.graphml")
print("Atrakcje turystyczne zostały dodane do grafu i zapisane jako berlin_graf_Mitte_with_TEU_and_POI.graphml.")
