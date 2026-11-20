# nx.astar_path(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve una lista con los nodos que forman la ruta más corta entre source y target usando el algoritmo A*.
# nx.astar_path_length(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve la longitud numérica (suma de los pesos) de dicha ruta.

import networkx as nx
import json
import matplotlib.pyplot as plt
import math

V_MAX = 80.0  # Velocidad máxima en km/h

KM_POR_GRADO_LAT = 110.783 #km por grado de latitud en monterrey (dato de calculadora CSGNetwork)
KM_POR_GRADO_LON = 100.355 #km por grado de longitud en monterrey (dato de calculadora CSGNetwork)
# Creamos el grafo de metro

# Abrir el archivo json
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)

def distancia_linea_recta(lat1, lon1, lat2, lon2):
    """ Usamos una aproxiamcion plana para calcular distancias cortas sobre la Tierra"""
    dy = (lat2 - lat1) * KM_POR_GRADO_LAT
    dx = (lon2 - lon1) * KM_POR_GRADO_LON
    return math.sqrt(dx**2 + dy**2)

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
plt.title("Mapa del Metrorrey")

nx.draw(Graph, posiciones, with_labels=True, node_size=100, node_color="skyblue", font_size=7, font_weight="bold", edge_color="gray")

plt.show()


def heuristica(origen, destino):
    """
    h(n): tiempo minimo teorico para ir del origen al destino
    """
    #sacamos coordenadas del grafo
    lat_origen = Graph.nodes[origen]['lat']
    lon_origen = Graph.nodes[origen]['lon']
    lat_destino = Graph.nodes[destino]['lat']
    lon_destino = Graph.nodes[destino]['lon']


    return distancia_linea_recta(lat_origen, lon_origen, lat_destino, lon_destino)*60 / V_MAX
