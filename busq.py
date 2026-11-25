# nx.astar_path(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve una lista con los nodos que forman la ruta más corta entre source y target usando el algoritmo A*.
# nx.astar_path_length(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve la longitud numérica (suma de los pesos) de dicha ruta.

import networkx as nx
import json
import matplotlib.pyplot as plt
import math
import tkinter as app
from tkinter import ttk, messagebox


V_MAX = 70.0  # Velocidad máxima en km/h

KM_POR_GRADO_LAT = 110.783 #km por grado de latitud en monterrey (dato de calculadora CSGNetwork)
KM_POR_GRADO_LON = 100.355 #km por grado de longitud en monterrey (dato de calculadora CSGNetwork)
# Creamos el grafo de metro

# Abrir el archivo json
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)

def distancia_linea_recta(lat1, lon1, lat2, lon2):
    """ Usamos una aproxiamcion plana para calcular distancias cortas """
    dy = (lat2 - lat1) * KM_POR_GRADO_LAT
    dx = (lon2 - lon1) * KM_POR_GRADO_LON
    return math.sqrt(dx**2 + dy**2)

#Crear el grafo. Tiene un nodo por (estacion,linea), asi al 
#al hacer un transborod cuesta 3 minutos (peso de la arista)
Graph = nx.DiGraph()


#nodos, uno por cada estacion y linea
for nombre, info in datos['estaciones'].items():
    for linea in info['lineas']:
        Graph.add_node((nombre,linea), lat=info['coordenadas']['lat'], lon=info['coordenadas']['lon'])

#aristas de conexion entre mismas lineas
for nombre, info in datos['estaciones'].items():
    for conexion in info['conexiones']:
       vecino = conexion['destino']
       linea = conexion['linea_horario']
       tiempo_base = conexion['tiempo_base']
       Graph.add_edge((nombre,linea), (vecino,linea), weight=tiempo_base)

#aristas de transbordo entre misma estacion de metro, distinta linea
for nombre, info in datos['estaciones'].items():
    for transbordo in info.get('transbordos', []):
        desde = transbordo['desde']
        hasta = transbordo['hasta']
        tiempo_transbordo = transbordo['tiempo_transbordo']
        Graph.add_edge((nombre, desde), (nombre, hasta), weight=tiempo_transbordo)


#aristas de transbordo metro-bus, añadimos subida/bajada
#si cambia de metro a bus, peso + subida, si cambia bus a metro (ya sea q sigue o termina) peso= + bajada
#si sigue en la misma linea de bus no suma nada

for nombre, info in datos['estaciones'].items():
    for conexion in info['conexiones']:
        if conexion['tipo'] != 'bus' :
            continue

        linea_bus = conexion['linea_horario']
        vecino = conexion['destino']

        subida = conexion['transbordo_subida']
        for linea_metro in info['lineas']: 
            if linea_metro.startswith('L'):
                Graph.add_edge((nombre,linea_metro),(nombre,linea_bus),weight=subida)

        bajada = conexion['transbordo_bajada']
        info_vecino = datos['estaciones'][vecino]

        for linea_metro in info_vecino['lineas']:
            if linea_metro.startswith('L'):
                Graph.add_edge((vecino,linea_bus),(nombre,linea_metro),weight=bajada)



print(f"Número de estaciones (nodos): {Graph.number_of_nodes()}")
print(f"Número de conexiones (aristas): {Graph.number_of_edges()}")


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


def calcular_mejor_ruta(grafo, datos_json, nombre_origen, nombre_destino):
    # buscamos en que linea esta el origen y el destino
    lineas_origen = []
    lineas_destino = []
    for l in datos_json['estaciones'][nombre_origen]['lineas']:
        if l.startswith('L'):
            lineas_origen.append(l)  
    
    for l in datos_json['estaciones'][nombre_destino]['lineas']:
        if l.startswith('L'):
            lineas_destino.append(l) 

    mejor_ruta = None
    mejor_coste = float('inf')

    #comprobamos cada posible camino (bus o metro)
    for origen in lineas_origen:
        for destino in lineas_destino:
            nodo_origen = (nombre_origen,origen)
            nodo_destino= (nombre_destino,destino)

            try:
        #  usamos A* con la heuristica
                ruta = nx.astar_path(grafo, nodo_origen, nodo_destino, heuristic=heuristica, weight='weight')
                coste = nx.astar_path_length(grafo, nodo_origen, nodo_destino, heuristic=heuristica, weight='weight')
                if coste < mejor_coste:
                    mejor_ruta=ruta
                    mejor_coste=coste


        # por si despues ponemos lo de accesibilidad y alguna estacion no se puede llegar con lo de accesibilidad tiene que devolver 0
            except nx.NetworkXNoPath:
                continue
    if mejor_ruta is None:
        return None,0
    return mejor_ruta, mejor_coste    



def dibujar_mapa_con_ruta(ruta, coste, origen, destino):

    # posiciones X Y para cada nodo
    posiciones = {}
    for nodo, datos_nodo in Graph.nodes(data=True):
        posiciones[nodo] = (datos_nodo['lon'], datos_nodo['lat'])
        
    # etiquetas sin linea para que no se sobreescriba la linea en los que tienen 2 lineas
    etiquetas = {}
    for nodo in Graph.nodes():
        etiquetas[nodo] = nodo[0] # nodo[0] es el nombre solo

    plt.figure(figsize=(12, 8))
    plt.title(f"Ruta: {origen} -> {destino} ({coste} min)")
    
    # dibujamos el grafo en gris
    nx.draw(Graph, posiciones, labels=etiquetas, with_labels=False, node_size=100, node_color="lightgray", font_size=7, edge_color="lightgray")

    # creamos un subgrafo con los nodos de la ruta
    subgrafo_ruta = Graph.subgraph(ruta)
    
    # dibujamos eel subgrafo en rojo y con mas grosor para resalltar la ruta
    nx.draw(subgrafo_ruta, posiciones, labels=etiquetas, with_labels=False, node_size=150, node_color="red",    font_size=8, font_weight="bold", edge_color="red", width=2.5)

    nx.draw_networkx_labels(Graph, posiciones, labels=etiquetas, font_size=7)

    #la mostramos
    plt.gca().set_aspect('equal', adjustable='datalim')
    plt.show()


# Prueba rápida para ver el dibujo
ruta_prueba, coste_prueba = calcular_mejor_ruta(Graph, datos, "Talleres", "Hospital Metropolitano")
#dibujar_mapa_con_ruta(ruta_prueba, coste_prueba, "Talleres", "Hospital Metropolitano")

def seleccionOrigen(evento):
    print("Hola")   


ventana = app.Tk()

ventana.geometry("500x300")

ventana.title("Aplicación Grupo 212 Metrorrey")
#imagen= app.PhotoImage(file="MapaMetroMonterrey.png")
textoOrigen = app.Entry(ventana)
textoOrigen.bind("<Button>",seleccionOrigen)
textoOrigen.pack()
ventana.mainloop()
