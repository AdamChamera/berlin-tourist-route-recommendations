# Berlin Tourist Route Recommendations

This project provides a set of tools for planning tourist routes in Berlin using a graph-based approach. It leverages the NetworkX library to manage graph data and Folium for visualizing routes on a map.

## Project Structure

- `src/step01_load_graph.py`: Loads graph data from specified file formats (e.g., .gpickle or .graphml) into a NetworkX graph object.
- `src/step02_find_poi_nodes.py`: Contains functions to search for Points of Interest (POIs) within the graph and retrieve their node IDs.
- `src/step03_shortest_path.py`: Implements Dijkstra's algorithm to calculate the shortest path between two specified POIs, including error handling for cases with no available path.
- `src/step04_berlin_tourist_route_recommendations.py`: Integrates the previous steps to load the graph, find POIs, calculate the shortest path, and generate a visual representation of the route on a map.

## Requirements

To run this project, you need to install the following dependencies:

- NetworkX
- Folium
- Pickle (standard library)

You can install the required packages using pip:

```
pip install -r requirements.txt
```

## Usage

1. Load the graph data using `step01_load_graph.py`.
2. Find the desired POIs using `step02_find_poi_nodes.py`.
3. Calculate the shortest path between the POIs using `step03_shortest_path.py`.
4. Visualize the route on a map with `step04_berlin_tourist_route_recommendations.py`.

## Example

To find the shortest path between "Hamburger Bahnhof - Nationalgalerie der Gegenwart" and "Anti-Kriegs-Museum", you would follow these steps in your scripts.

## License

This project is licensed under the MIT License.