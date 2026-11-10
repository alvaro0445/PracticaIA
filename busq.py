# nx.astar_path(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve una lista con los nodos que forman la ruta más corta entre source y target usando el algoritmo A*.
# nx.astar_path_length(G, source, target, heuristic=None, weight='weight', *, cutoff=None): Devuelve la longitud numérica (suma de los pesos) de dicha ruta.
#haced el pip install mamonazos

import networkx as nx
import json

# Creamos el grafo de metro

# Abrir el archivo json
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)

# print(datos['estaciones'])

#Crear el grafo

nombres = datos['estaciones'].keys()
Graph = nx.Graph()

for nom in nombres:
    Graph.add_node(nom)

    # Nodos listos ahora aristas
print(Graph.nodes())


# L1
Graph.add_edge('Talleres','San Bernabe')
Graph.add_edge('San Bernabe','Unidad Modelo')
Graph.add_edge('Aztlan','Unidad Modelo')
Graph.add_edge('Aztlan','Penitenciaria')
Graph.add_edge('Alfonso Reyes','Penitenciaria')
Graph.add_edge('Alfonso Reyes','Mitras')
Graph.add_edge('Simon Bolivar','Mitras')
Graph.add_edge('Simon Bolivar','Hospital')
Graph.add_edge('Edison','Hospital')
Graph.add_edge('Edison','Central')
Graph.add_edge('Cuauhtemoc','Central')
Graph.add_edge('Cuauhtemoc','Del Golfo')
Graph.add_edge('Felix U.Gomez','Del Golfo')
Graph.add_edge('Felix U.Gomez','Parque Fundidora')
Graph.add_edge('Y Griega','Parque Fundidora')
Graph.add_edge('Y Griega','Eloy Cavazos')
Graph.add_edge('Lerdo de Tejeda','Eloy Cavazos')
Graph.add_edge('Lerdo de Tejeda','Exposicion')

print(Graph.edges())