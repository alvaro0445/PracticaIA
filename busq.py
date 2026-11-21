# nx.astar_path(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve una lista con los nodos que forman la ruta más corta entre source y target usando el algoritmo A*.
# nx.astar_path_length(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve la longitud numérica (suma de los pesos) de dicha ruta.

import networkx as nx
import json
import matplotlib.pyplot as plt
import math

V_MAX = 70.0  # Velocidad máxima en km/h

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

#Crear el grafo. Tiene un nodo por (estacion,linea), asi al 
#al hacer un transborod cuesta 3 minutos (peso de la arista)
Graph = nx.Graph()

#nodos, uno por cada estacion y linea
for nombre, info in datos['estaciones'].items():

    for linea in info['lineas']:
        Graph.add_node((nombre,linea), lat=info['coordenadas']['lat'], lon=info['coordenadas']['lon'])

#aristas de conexion entre mismas lineas
for nombre, info in datos['estaciones'].items():
    for vecino, conexion in info['conexiones'].items():
       linea = conexion['linea_horario']
       tiempo_base = conexion['tiempo_base']
       Graph.add_edge((nombre,linea), (vecino,linea), weight=tiempo_base)

#aristas de transbordo entre misma estacion, distinta linea
for nombre, info in datos['estaciones'].items():
    for transbordo in info.get('transbordos', []):
        desde = transbordo['desde']
        hasta = transbordo['hasta']
        tiempo_transbordo = transbordo['tiempo_transbordo']
        Graph.add_edge((nombre, desde), (nombre, hasta), weight=tiempo_transbordo)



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
