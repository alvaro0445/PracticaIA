import networkx as nx
import json
import matplotlib.pyplot as plt
import math
import tkinter as app
from tkinter import ttk, messagebox

V_MAX = 70.0  # Velocidad máxima en km/h
KM_POR_GRADO_LAT = 110.783  # km por grado de latitud en Monterrey
KM_POR_GRADO_LON = 100.355  # km por grado de longitud en Monterrey
TIEMPO_TRANSBORDO = 2       # minutos, para todos los transbordos

# Abrir el archivo JSON
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)


def distancia_linea_recta(lat1, lon1, lat2, lon2):
    """Aproximación plana para distancias cortas en Monterrey."""
    dy = (lat2 - lat1) * KM_POR_GRADO_LAT
    dx = (lon2 - lon1) * KM_POR_GRADO_LON
    return math.sqrt(dx**2 + dy**2)


Graph = nx.Graph()


#Nodos: uno por cada (estación, línea).
for nombre, info in datos['estaciones'].items():
    for linea in info['lineas']:
        Graph.add_node((nombre, linea),
                       lat=info['coordenadas']['lat'],
                       lon=info['coordenadas']['lon'])


# Aristas de conexión (metro y bus)

for nombre, info in datos['estaciones'].items():
    for conexion in info['conexiones']:
        vecino = conexion['destino']
        linea = conexion['linea_horario']
        tiempo_base = conexion['tiempo_base']
        Graph.add_edge((nombre, linea), (vecino, linea), weight=tiempo_base)


# Aristas de transbordo metro-metro 
for nombre, info in datos['estaciones'].items():
    for transbordo in info.get('transbordos', []):
        Graph.add_edge((nombre, transbordo['desde']),
                       (nombre, transbordo['hasta']),
                       weight=TIEMPO_TRANSBORDO)


# Aristas de transbordo metro-bus
for nombre, info in datos['estaciones'].items():
    for conexion in info['conexiones']:
        if conexion['tipo'] != 'bus':
            continue
        linea_bus = conexion['linea_horario']
        vecino = conexion['destino']

        # Subida: metro de 'nombre' <-> bus en 'nombre'
        for linea_metro in info['lineas']:
            if linea_metro.startswith('L'):
                Graph.add_edge((nombre, linea_metro),
                               (nombre, linea_bus),
                               weight=TIEMPO_TRANSBORDO)

        # Bajada: bus en 'vecino' <-> metro de 'vecino'
        for linea_metro in datos['estaciones'][vecino]['lineas']:
            if linea_metro.startswith('L'):
                Graph.add_edge((vecino, linea_bus),
                               (vecino, linea_metro),
                               weight=TIEMPO_TRANSBORDO)


print(f"Número de nodos: {Graph.number_of_nodes()}")
print(f"Número de aristas: {Graph.number_of_edges()}")


def heuristica(origen, destino):
    """h(n): tiempo mínimo teórico (distancia en línea recta / v_max)."""
    lat_o = Graph.nodes[origen]['lat']
    lon_o = Graph.nodes[origen]['lon']
    lat_d = Graph.nodes[destino]['lat']
    lon_d = Graph.nodes[destino]['lon']
    return distancia_linea_recta(lat_o, lon_o, lat_d, lon_d) * 60 / V_MAX


def calcular_mejor_ruta(grafo, datos_json, nombre_origen, nombre_destino, accesible):
    # Probamos todas las combinaciones de líneas del origen y del destino.
    # Incluimos metro y bus, porque el grafo ahora tiene nodos de ambos.
    lineas_origen = datos_json['estaciones'][nombre_origen]['lineas']
    lineas_destino = datos_json['estaciones'][nombre_destino]['lineas']

    mejor_ruta = None
    mejor_coste = float('inf')

    for org in lineas_origen:
        for dest in lineas_destino:
            nodo_origen = (nombre_origen, org)
            nodo_destino = (nombre_destino, dest)

            # Si alguno de los nodos no existe en el grafo, saltamos
            if nodo_origen not in grafo or nodo_destino not in grafo:
                continue

            if accesible and (not datos_json['estaciones'][nombre_origen]['es_accesible'] or datos_json['estaciones'][nombre_destino]['es_accesible']):
                continue

            try:
                ruta = nx.astar_path(grafo, nodo_origen, nodo_destino,
                                     heuristic=heuristica, weight='weight')
                coste = nx.astar_path_length(grafo, nodo_origen, nodo_destino,
                                             heuristic=heuristica, weight='weight')

                if org.startswith('B') and (not accesible or not datos_json['estaciones'][nombre_origen]['es_accesible']):
                    coste += TIEMPO_TRANSBORDO
                
                if dest.startswith('B') and (not accesible or not datos_json['estaciones'][nombre_destino]['es_accesible']):
                    coste += TIEMPO_TRANSBORDO

                if coste < mejor_coste:
                    mejor_ruta = ruta
                    mejor_coste = coste
            except nx.NetworkXNoPath:
                continue

            


    if mejor_ruta is None:
        return None, 0
    return mejor_ruta, mejor_coste


def dibujar_mapa_con_ruta(ruta, coste, origen, destino):
    if not ruta:
        print("No hay ruta que dibujar.")
        return

    posiciones = {nodo: (d['lon'], d['lat']) for nodo, d in Graph.nodes(data=True)}
    etiquetas = {nodo: nodo[0] for nodo in Graph.nodes()}

    plt.figure(figsize=(12, 8))
    plt.title(f"Ruta: {origen} -> {destino} ({coste:.1f} min)")

    # Grafo completo en gris
    nx.draw(Graph, posiciones, with_labels=False, node_size=80,
            node_color="lightgray", edge_color="lightgray")

    # Ruta en rojo
    subgrafo_ruta = Graph.subgraph(ruta)
    nx.draw(subgrafo_ruta, posiciones, with_labels=False, node_size=150,
            node_color="red", edge_color="red", width=2.5)

    nx.draw_networkx_labels(Graph, posiciones, labels=etiquetas, font_size=7)

    plt.gca().set_aspect('equal', adjustable='datalim')
    plt.show()



ruta_prueba, coste_prueba = calcular_mejor_ruta(Graph, datos, "Aztlan", "Alfonso Reyes", False)
print(f"\nRuta: {ruta_prueba}")
print(f"Coste: {coste_prueba} minutos")
# dibujar_mapa_con_ruta(ruta_prueba, coste_prueba, "Talleres", "Hospital Metropolitano")


def seleccionOrigen(evento):
    print("Hola")


ventana = app.Tk()
ventana.geometry("500x300")
ventana.title("Aplicación Grupo 212 Metrorrey")
textoOrigen = app.Entry(ventana)
textoOrigen.bind("<Button>", seleccionOrigen)
textoOrigen.pack()
ventana.mainloop()