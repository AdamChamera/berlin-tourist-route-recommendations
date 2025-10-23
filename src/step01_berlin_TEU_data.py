import pandas as pd
import os
import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt
import folium

os.environ["http_proxy"] = ""
os.environ["https_proxy"] = ""

##### Downloading the original city graph
# Download Berlin's road network and save it as GraphML - only the Mitte district
place_name = "Mitte, Berlin, Germany"
G = ox.graph_from_place(place_name, network_type='all')
ox.save_graphml(G, filepath="berlin_graf_Mitte_without_TEU.graphml")

# Plot the graph and save it as a PDF file
fig, ax = ox.plot_graph(G, node_size=1, edge_color='gray', edge_linewidth=0.5)
fig.savefig("berlin_graph_Mitte_without_TEU.pdf", dpi=300)
print("Zapisano wykres jako berlin_graph_Mitte_without_TEU.pdf")

##### Downloading and adding TEU data to the city graph
# Read TEU data from CSV file
csv_file = 'mq_hr_2024_12_file_mit_strasse_und_richtung.csv'
df = pd.read_csv(csv_file)
print(df.head())

# Group TEU data by street name
teu_grouped = df.groupby('strasse')

# Create dictionary: street name -> list of TEU data dicts
teu_dict = {}
for street, group in teu_grouped:
    teu_dict[street] = group.to_dict(orient='records')

# Add TEU data (list of dicts) to edges in the graph
for u, v, k, data in G.edges(keys=True, data=True):
    street_name = data.get('name')
    if isinstance(street_name, list):
        for name in street_name:
            if name in teu_dict:
                data['TEU_data'] = teu_dict[name]
                break
    elif isinstance(street_name, str):
        if street_name in teu_dict:
            data['TEU_data'] = teu_dict[street_name]

# Save the modified graph to a GraphML file
ox.save_graphml(G, filepath="berlin_graf_Mitte_with_TEU.graphml")
print("Dane TEU zostały dodane do grafu i zapisane jako berlin_graf_Mitte_with_TEU.graphml.")