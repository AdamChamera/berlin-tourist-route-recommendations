
import pandas as pd
import os
import osmnx as ox
import networkx as nx
import matplotlib.pyplot as plt
import folium

os.environ["http_proxy"] = ""
os.environ["https_proxy"] = ""

##### Pobieranie oryginalnego grafu miasta
# Pobierz graf drogowy Berlina i zapisz go jako graphml - sama dzielnica Mitte
place_name = "Mitte, Berlin, Germany"
G = ox.graph_from_place(place_name, network_type='all')
ox.save_graphml(G, filepath="berlin_graf_Mitte_without_TEU.graphml")

# Rysuj graf i zapisz go jako plik PDF
fig, ax = ox.plot_graph(G, node_size=1, edge_color='gray', edge_linewidth=0.5)
fig.savefig("berlin_graph_Mitte_without_TEU.pdf", dpi=300)
print("Zapisano wykres jako berlin_graph_Mitte_without_TEU.pdf")

##### Pobieranie i dodawanie danych TEU do grafu miasta
# Wczytanie danych TEU z pliku csv
csv_file = 'mq_hr_2024_12_file_mit_strasse_und_richtung.csv'
df = pd.read_csv(csv_file)
print(df.head())

# Grupuj dane TEU według nazwy ulicy
teu_grouped = df.groupby('strasse')

# Stwórz słownik: nazwa ulicy : lista słowników z danymi TEU
teu_dict = {}
for street, group in teu_grouped:
    teu_dict[street] = group.to_dict(orient='records')

# Dodaj dane TEU jako listę słowników do krawędzi w grafie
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

# Zapisz zmodyfikowany graf do pliku GraphML
ox.save_graphml(G, filepath="berlin_graf_Mitte_with_TEU.graphml")
print("Dane TEU zostały dodane do grafu i zapisane jako berlin_graf_Mitte_with_TEU.graphml.")







