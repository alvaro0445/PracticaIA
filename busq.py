# nx.astar_path(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve una lista con los nodos que forman la ruta más corta entre source y target usando el algoritmo A*.
# nx.astar_path_length(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve la longitud numérica (suma de los pesos) de dicha ruta.

import networkx as nx
import json
import matplotlib.pyplot as plt



# Creamos el grafo de metro

# Abrir el archivo json
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)


#Crear el grafo
Graph = nx.Graph()

#nodos
for nombre, info in datos['estaciones'].items():

    Graph.add_node(nombre, lat=info['coordenadas']['lat'], lon=info['coordenadas']['lon'])
    
    # aristas
    for vecino, datos_conexion in info['conexiones'].items():
        # el tiempo será nuestro peso
        tiempo = datos_conexion['tiempo_base']
        
        # Metemos la arista con el peso
        Graph.add_edge(nombre, vecino, weight=tiempo)


print(f"Número de estaciones (nodos): {Graph.number_of_nodes()}")
print(f"Número de conexiones (aristas): {Graph.number_of_edges()}")

#Dibujamos el mapa
posiciones = {}
for nodo, datos in Graph.nodes(data=True):
    posiciones[nodo] = (datos['lon'], datos['lat'])

plt.figure(figsize=(12, 8))
plt.title("Mapa del Metrorey")

nx.draw(Graph, posiciones, with_labels=True, node_size=100, node_color="skyblue", font_size=7, font_weight="bold", edge_color="gray")

plt.show()