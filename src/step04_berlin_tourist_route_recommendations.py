import pickle
import networkx as nx
import folium

# Load graph
with open("berlin_graf_Mitte_with_TEU_and_POI_and_GTFS.gpickle", "rb") as f:
    G = pickle.load(f)

# Define POIs
starting_poi = "Hamburger Bahnhof - Nationalgalerie der Gegenwart"
target_poi = "Anti-Kriegs-Museum"

# Find nodes corresponding to POIs
def find_poi_node(graph, poi_name):
    for node, data in graph.nodes(data=True):
        if data.get('poi_name') == poi_name:
            return node
    raise ValueError(f"Nie znaleziono POI o nazwie: {poi_name}")

source = find_poi_node(G, starting_poi)
target = find_poi_node(G, target_poi)

# Compute shortest path
path = nx.dijkstra_path(G, source=source, target=target, weight='weight')


# Convert node IDs to coordinates (lat, lon)
coordinates_path = []
for node_id in path:
    node_data = G.nodes[node_id]
    
    # Try 'y' and 'x' first
    lat = node_data.get('y')
    lon = node_data.get('x')
    
    # If missing, try 'lat' and 'lon'
    if lat is None or lon is None:
        lat = node_data.get('lat')
        lon = node_data.get('lon')
    
    if lat is not None and lon is not None:
        coordinates_path.append((float(lat), float(lon)))
    else:
        print(f"Węzeł {node_id} nie ma żadnych współrzędnych.")


# Create folium map
start_lat, start_lon = coordinates_path[0]
m = folium.Map(location=[start_lat, start_lon], zoom_start=14)

# Add start marker
folium.Marker(location=[start_lat, start_lon], popup="Start: " + starting_poi, icon=folium.Icon(color='green')).add_to(m)

# Add end marker
end_lat, end_lon = coordinates_path[-1]
folium.Marker(location=[end_lat, end_lon], popup="Koniec: " + target_poi, icon=folium.Icon(color='red')).add_to(m)

# Add polyline for path
folium.PolyLine(locations=coordinates_path, color='blue', weight=5).add_to(m)

# Save map to HTML file
m.save("sciezka_na_mapie_berlina.html")
print("Mapa została zapisana jako 'sciezka_na_mapie_berlina.html'.")