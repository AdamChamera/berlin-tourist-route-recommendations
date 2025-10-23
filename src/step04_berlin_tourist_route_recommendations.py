# import pickle

# # Wczytaj graf
# with open("berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle", "rb") as f:
#     G = pickle.load(f)

# # Lista node ID z Twojej ścieżki
# node_ids = [
#     "poi_('node', 1860480265)", "12348516940", "12348516941", "1208557853", "2455733697",
#     "2455733701", "6436137112", "6436137113", "6436137114", "6436137107", "11149152529",
#     "530683741", "9072887765", "530683744", "9072887766", "de:11000:900100502::2",
#     "de:11000:900003201::8", "de:11000:900001203::1", "de:11000:900001206::2",
#     "de:11000:900001252::1", "de:11000:900001202::2", "de:11000:900008104::5",
#     "de:11000:900009104::3", "de:11000:900009151::2", "de:11000:900009102::9",
#     "5109391646", "11942427672", "9350757710", "1373812115", "de:11000:900009102::7",
#     "de:11000:900009153::2", "de:11000:900009101::7", "de:11000:900009105::2",
#     "12846850634", "6623052080", "2309794986", "9921877938", "9921877939",
#     "11729096542", "9920668977", "9920668979", "poi_('node', 369037135)"
# ]

# # Sprawdź, które węzły nie mają współrzędnych
# for node_id in node_ids:
#     if node_id in G.nodes:
#         node_data = G.nodes[node_id]
#         lat = node_data.get('y')
#         lon = node_data.get('x')
#         if lat is None or lon is None:
#             print(f"⚠️ Brak współrzędnych dla węzła: {node_id}")
#             print("Dostępne atrybuty:", node_data)
#             print("-" * 40)
#     else:
#         print(f"❌ Węzeł {node_id} nie istnieje w grafie.")
#         print("-" * 40)

# /////////////////////////////////////////////////////////////

import pickle
import networkx as nx
import folium

# Wczytaj graf
with open("berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle", "rb") as f:
    G = pickle.load(f)

# Zdefiniuj POI
starting_poi = "Hamburger Bahnhof - Nationalgalerie der Gegenwart"
target_poi = "Anti-Kriegs-Museum"

# Znajdź wierzchołki odpowiadające POI
def find_poi_node(graph, poi_name):
    for node, data in graph.nodes(data=True):
        if data.get('poi_name') == poi_name:
            return node
    raise ValueError(f"Nie znaleziono POI o nazwie: {poi_name}")

source = find_poi_node(G, starting_poi)
target = find_poi_node(G, target_poi)

# Wyznacz najkrótszą ścieżkę
path = nx.dijkstra_path(G, source=source, target=target, weight='weight')


# Zamień node ID na współrzędne (lat, lon)
coordinates_path = []
for node_id in path:
    node_data = G.nodes[node_id]
    
    # Spróbuj najpierw 'y' i 'x'
    lat = node_data.get('y')
    lon = node_data.get('x')
    
    # Jeśli brak, spróbuj 'lat' i 'lon'
    if lat is None or lon is None:
        lat = node_data.get('lat')
        lon = node_data.get('lon')
    
    if lat is not None and lon is not None:
        coordinates_path.append((float(lat), float(lon)))
    else:
        print(f"Węzeł {node_id} nie ma żadnych współrzędnych.")


# Utwórz mapę folium
start_lat, start_lon = coordinates_path[0]
m = folium.Map(location=[start_lat, start_lon], zoom_start=14)

# Dodaj marker początkowy
folium.Marker(location=[start_lat, start_lon], popup="Start: " + starting_poi, icon=folium.Icon(color='green')).add_to(m)

# Dodaj marker końcowy
end_lat, end_lon = coordinates_path[-1]
folium.Marker(location=[end_lat, end_lon], popup="Koniec: " + target_poi, icon=folium.Icon(color='red')).add_to(m)

# Dodaj linię ścieżki
folium.PolyLine(locations=coordinates_path, color='blue', weight=5).add_to(m)

# Zapisz mapę do pliku HTML
m.save("sciezka_na_mapie_berlina.html")
print("Mapa została zapisana jako 'sciezka_na_mapie_berlina.html'.")

# //////////////////////////////////////////////

# import networkx as nx
# import pickle
# import folium
# from shapely.geometry import LineString
# from shapely import wkt

# # Wczytaj graf z pliku .gpickle
# with open("berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle", "rb") as f:
#     G = pickle.load(f)

# # Zdefiniuj punkty POI
# starting_poi = "Hamburger Bahnhof - Nationalgalerie der Gegenwart"
# target_poi = "Anti-Kriegs-Museum"

# # Znajdź wierzchołki odpowiadające POI
# def find_poi_node(graph, poi_name):
#     for node, data in graph.nodes(data=True):
#         if data.get('poi_name') == poi_name:
#             return node
#     raise ValueError(f"Nie znaleziono POI o nazwie: {poi_name}")

# source = find_poi_node(G, starting_poi)
# target = find_poi_node(G, target_poi)

# # Wyznacz najkrótszą ścieżkę
# path = nx.dijkstra_path(G, source=source, target=target, weight='weight')

# # Wyciągnij geometrię krawędzi w ścieżce
# segments = []
# for i in range(len(path) - 1):
#     u, v = path[i], path[i + 1]
#     if G.has_edge(u, v):
#         edge_data = G.get_edge_data(u, v)
#         if isinstance(edge_data, dict):
#             edge_data = edge_data[list(edge_data.keys())[0]]
#         geom = edge_data.get("geometry")
#         if isinstance(geom, str):
#             try:
#                 geom = wkt.loads(geom)
#             except Exception:
#                 geom = None
#         if isinstance(geom, LineString):
#             segments.append(list(geom.coords))
#         elif isinstance(geom, list):
#             segments.append(geom)

# # Połącz wszystkie punkty w jedną trasę
# full_path_coords = []
# for segment in segments:
#     full_path_coords.extend([(pt[1], pt[0]) for pt in segment])  # Folium: (lat, lon)

# # Utwórz mapę
# if full_path_coords:
#     m = folium.Map(location=full_path_coords[0], zoom_start=14)
#     folium.PolyLine(full_path_coords, color='green', weight=5, opacity=0.8).add_to(m)
#     folium.Marker(location=full_path_coords[0], popup="Start", icon=folium.Icon(color='blue')).add_to(m)
#     folium.Marker(location=full_path_coords[-1], popup="Koniec", icon=folium.Icon(color='red')).add_to(m)
#     m.save("berlin_path_map_with_geometry.html")
#     print("Mapa ścieżki została zapisana jako berlin_path_map_with_geometry.html")
# else:
#     print("Brak geometrii krawędzi do wizualizacji.")

# /////////////////////////////////////////////


# import networkx as nx
# import pickle
# from shapely.geometry import LineString
# import osmnx as ox
# import folium

# # Wczytaj graf
# USE_GPICKLE = True

# if USE_GPICKLE:
#     with open("berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle", "rb") as f:
#         G = pickle.load(f)
# else:
#     G = nx.read_graphml("berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.graphml")

# # Wyświetl węzły z nazwami POI
# for node, data in G.nodes(data=True):
#     if 'poi_name' in data:
#         print(f"{node}: {data['poi_name']}")

# # Zdefiniuj punkty POI, między którymi chcesz znaleźć trasę
# starting_poi = "Hamburger Bahnhof - Nationalgalerie der Gegenwart"
# target_poi = "Anti-Kriegs-Museum"

# # Znajdź wierzchołki odpowiadające POI
# def find_poi_node(graph, poi_name):
#     for node, data in graph.nodes(data=True):
#         if data.get('poi_name') == poi_name:
#             return node
#     raise ValueError(f"Nie znaleziono POI o nazwie: {poi_name}")

# source = find_poi_node(G, starting_poi)
# target = find_poi_node(G, target_poi)

# # Wyznacz najkrótszą ścieżkę za pomocą algorytmu Dijkstry
# try:
#     path = nx.dijkstra_path(G, source=source, target=target, weight='weight')
# except nx.NetworkXNoPath:
#     raise ValueError("Brak ścieżki między podanymi POI.")

# # Wyświetl ścieżkę z nazwami POI (jeśli dostępne)
# print("Najlepsza ścieżka:")
# for node in path:
#     name = G.nodes[node].get('d11')
#     if name:
#         print(f"- {name}")
#     else:
#         print(f"- Node ID: {node}")

# # Utwórz nowy graf z trasą
# G_path = nx.DiGraph()

# # Dodaj wierzchołki
# for node in path:
#     G_path.add_node(node, **G.nodes[node])

# # Dodaj krawędzie
# for i in range(len(path) - 1):
#     u, v = path[i], path[i + 1]
#     if G.has_edge(u, v):
#         edge_data = G.get_edge_data(u, v)
#         if isinstance(edge_data, dict):
#             edge_data = edge_data[list(edge_data.keys())[0]]
#         # Konwersja geometry do WKT
#         geom = edge_data.get("geometry")
#         if isinstance(geom, list):
#             try:
#                 edge_data["geometry"] = LineString(geom).wkt
#             except Exception:
#                 del edge_data["geometry"]
#         G_path.add_edge(u, v, **edge_data)

# # Zapisz trasę jako .graphml
# nx.write_graphml(G_path, "shortest_path_between_POI.graphml")
# print("Zapisano trasę jako shortest_path_between_POI.graphml")

# import folium

# def visualize_path_on_real_map(graph, path_node_ids, output_filename="berlin_path_map.html"):
#     coords = []
#     for node_id in path_node_ids:
#         node_data = graph.nodes.get(node_id)
#         if node_data and 'x' in node_data and 'y' in node_data:
#             coords.append((float(node_data['y']), float(node_data['x'])))  # Folium: (lat, lon)

#     if not coords:
#         print("Brak współrzędnych do wizualizacji.")
#         return

#     m = folium.Map(location=coords[0], zoom_start=14)
#     folium.PolyLine(coords, color='green', weight=5, opacity=0.8).add_to(m)
#     folium.Marker(location=coords[0], popup="Start", icon=folium.Icon(color='blue')).add_to(m)
#     folium.Marker(location=coords[-1], popup="Koniec", icon=folium.Icon(color='red')).add_to(m)
#     m.save(output_filename)
#     print(f"Mapa ścieżki została zapisana jako {output_filename}")

# visualize_path_on_real_map(G, path)



# # # filtruj tylko node'y z współrzędnymi
# # nodes_with_coords = [n for n in G_path.nodes if 'x' in G_path.nodes[n] and 'y' in G_path.nodes[n]]
# # G_path_filtered = G_path.subgraph(nodes_with_coords).copy()


# # # Konwersja geometrii
# # for u, v, data in G_path_filtered.edges(data=True):
# #     geom = data.get('geometry')
# #     if isinstance(geom, str):
# #         try:
# #             data['geometry'] = wkt.loads(geom)
# #         except Exception as e:
# #             print(f"Błąd konwersji geometrii dla krawędzi {u}-{v}: {e}")



# # # Ustaw CRS i konwertuj do MultiDiGraph
# # G_path_filtered.graph['crs'] = 'EPSG:4326'
# # if not isinstance(G_path_filtered, nx.MultiDiGraph):
# #     G_path_filtered = nx.MultiDiGraph(G_path_filtered)


# # # Rysuj graf i zapisz go jako plik PDF
# # fig, ax = ox.plot_graph(G_path_filtered, node_size=1, edge_color='green', edge_linewidth=0.5)
# # fig.savefig("shortest_path_between_POI.pdf", dpi=300)
# # print("Zapisano wykres jako shortest_path_between_POI.pdf")
