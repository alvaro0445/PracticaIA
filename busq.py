import networkx as nx
import json
import math


#Parámetros fisicos
V_MAX = 70.0  # Velocidad máxima en km/h para el cálculo de la heurística
KM_POR_GRADO_LAT = 110.783  # km por grado de latitud en Monterrey
KM_POR_GRADO_LON = 100.355  # km por grado de longitud en Monterrey
TIEMPO_TRANSBORDO = 2       # minutos, para todos los transbordos

# Abrir el archivo JSON
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)

#Calculamos la distancia en línea recta entre dos puntos en Monterrey con una aproximación.
def distancia_linea_recta(lat1, lon1, lat2, lon2):
    dy = (lat2 - lat1) * KM_POR_GRADO_LAT
    dx = (lon2 - lon1) * KM_POR_GRADO_LON
    return math.sqrt(dx**2 + dy**2)

#Construimos el grafo completo sin restricciones de accesibiidad
def construir_grafo_normal (datos_json):
    Graph = nx.Graph()

    #Nodos: uno por cada (estación, línea). Para la heuristica no hay diferencia entre metro y bus, mismas coordenadas
    for nombre, info in datos_json['estaciones'].items():
        for linea in info['lineas']:
            Graph.add_node((nombre, linea),
                        lat=info['coordenadas']['lat'],
                        lon=info['coordenadas']['lon'])


    # Aristas de conexión (metro y bus)
    for nombre, info in datos_json['estaciones'].items():
        for conexion in info['conexiones']:
            if conexion['tipo'] not in ('metro','bus'):
                continue
            vecino = conexion['destino']
            linea = conexion['linea_horario']
            tiempo_base = conexion['tiempo_base']
            Graph.add_edge((nombre, linea), (vecino, linea), weight=tiempo_base)


    # Aristas de transbordo metro-metro 
    for nombre, info in datos_json['estaciones'].items():
        for transbordo in info.get('transbordos', []):
            Graph.add_edge((nombre, transbordo['desde']),
                        (nombre, transbordo['hasta']),
                        weight=TIEMPO_TRANSBORDO)


    # Aristas de transbordo metro-bus
    for nombre, info in datos_json['estaciones'].items():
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

    #transbordo bus-bus
    for nombre, info in datos_json['estaciones'].items():
        for bus_1 in info['lineas']:
            if bus_1.startswith('B'):
                for bus_2 in info['lineas']:
                    if bus_2.startswith('B') and bus_1 != bus_2:
                        Graph.add_edge((nombre,bus_1), (nombre, bus_2),weight=TIEMPO_TRANSBORDO*2)
        
    return Graph              


#Construimos el grafo solo con estaciones accesibles, buses y conexiones de  "metro accesible"
def construir_grafo_accesible(datos_json):
    Graph = nx.Graph()

    #Nodos solo los accesibles
    for nombre, info in datos_json['estaciones'].items():
        es_accesible = info['es_accesible']
        for linea in info['lineas']:
                if linea.startswith('B') or es_accesible:
                    Graph.add_node((nombre, linea),
                            lat=info['coordenadas']['lat'],
                            lon=info['coordenadas']['lon'])

    #Aristas de conexion entre accesibles
    for nombre, info in datos_json['estaciones'].items():
            es_accesible = info['es_accesible']

            for conexion in info['conexiones']:
                    vecino = conexion['destino']
                    linea = conexion['linea_horario']
                    destino_accesible = datos_json['estaciones'][vecino]['es_accesible']
                    tiempo_base = conexion['tiempo_base']
                    tipo = conexion['tipo']

                    if tipo == 'bus':
                        Graph.add_edge((nombre,linea),(vecino,linea),weight=tiempo_base)
                    elif tipo == 'metro_accesible':
                        Graph.add_edge((nombre,linea),(vecino,linea),weight=tiempo_base)
                    elif tipo == 'metro' and es_accesible and destino_accesible:
                        Graph.add_edge((nombre,linea),(vecino,linea),weight=tiempo_base)

    #Transbordos metro-metro
    for nombre, info in datos_json['estaciones'].items():
        if not info['es_accesible']:
            continue
        for transbordo in info.get('transbordos', []):
            Graph.add_edge((nombre, transbordo['desde']),
                        (nombre, transbordo['hasta']),
                        weight=TIEMPO_TRANSBORDO) 

    #transbordo metro-bus       
    for nombre, info in datos_json['estaciones'].items():
            if not info['es_accesible']:
                continue

            for linea_metro in info['lineas']:
                if linea_metro.startswith('L'):
                    for linea_bus in info['lineas']:
                        if linea_bus.startswith('B'):
                            Graph.add_edge((nombre, linea_metro),
                                            (nombre, linea_bus),
                                            weight=TIEMPO_TRANSBORDO) 

    #transbordo bus-bus
    for nombre, info in datos_json['estaciones'].items():
        for bus_1 in info['lineas']:
            if bus_1.startswith('B'):
                for bus_2 in info['lineas']:
                    if bus_2.startswith('B') and bus_1 != bus_2:
                        Graph.add_edge((nombre,bus_1), (nombre, bus_2),weight=TIEMPO_TRANSBORDO*2)

    return Graph


GRAFO_NORMAL =  construir_grafo_normal(datos)
GRAFO_ACC =  construir_grafo_accesible(datos)

#Calcula la ruta optima mdiante A* tomando en cuenta lieas posibles, frecuencias, accesibilidad, lluvia y hora.
def calcular_mejor_ruta(datos_json, nombre_origen, nombre_destino, hora, minuto, solo_accesible = True, llueve = False):

    if(nombre_origen == None or nombre_destino == None): return None, 0

    minuto_salida = int(hora) * 60 + int(minuto)

    grafo = GRAFO_ACC if solo_accesible else GRAFO_NORMAL

    #Tiempo mínimo teórico en linea recta a velocidad maxima entre estaciones origen y destino
    def heuristica(origen, destino):
        lat_o = grafo.nodes[origen]['lat']
        lon_o = grafo.nodes[origen]['lon']
        lat_d = grafo.nodes[destino]['lat']
        lon_d = grafo.nodes[destino]['lon']
        return distancia_linea_recta(lat_o, lon_o, lat_d, lon_d) * 60 / V_MAX

    #Calcula el tiempo de espera medio (frecuencia/2) en los transbordos intermedios, segun la franja
    #de horrarios del json. Se hace el ceil para redondea
    def espera_media(linea):
        for franja in datos_json['Lineas_horarios'][linea]:
            h_ini, m_ini = map(int, franja['inicio'].split(':'))
            h_fin, m_fin = map(int, franja['fin'].split(':'))
            inicio = h_ini * 60 + m_ini
            fin = h_fin * 60 + m_fin

            if inicio <= minuto_salida < fin:
                return math.ceil(franja['frecuencia_min'] / 2)

        return float('inf') # Línea cerrada

    #Precalclamos esperas medias
    ESPERAS= {linea: espera_media(linea) for linea in datos_json['Lineas_horarios']}

    #Fucnion del coste g(n) dinamico con  la lluvia y esperas
    def peso_arista_lluvia (origen,destino, datos_arista ):
        peso = datos_arista['weight']

        estacion_origen, linea_origen = origen
        estacion_destino, linea_destino = destino

        #Si es una arista de transbordo sumamos espera media de frecuencia
        if estacion_origen == estacion_destino:
            return peso + ESPERAS[linea_destino]

        if not llueve:
            return peso

        #Con lluvia los tramos en autobus o entre estaciones no subterraneas (una de ella vale) se multiplican por 2 en tiempo
        if estacion_origen != estacion_destino:
            es_sub_origen = datos_json['estaciones'][estacion_origen]['es_subterranea']
            es_sub_destino = datos_json['estaciones'][estacion_destino]['es_subterranea']

            if linea_origen.startswith('B') or not es_sub_origen or not es_sub_destino:
                peso *=2

        return peso        

    lineas_origen = datos_json['estaciones'][nombre_origen]['lineas']
    lineas_destino = datos_json['estaciones'][nombre_destino]['lineas']

    mejor_ruta = None
    mejor_coste = float('inf')
    
    #Evaluamos combinaciones
    for org in lineas_origen:

        espera = None

        for franja in datos_json['Lineas_horarios'][org]:
            h_ini, m_ini = map(int, franja['inicio'].split(':'))
            h_fin, m_fin = map(int, franja['fin'].split(':'))
            inicio = h_ini * 60 + m_ini
            fin = h_fin * 60 + m_fin

            if inicio <= minuto_salida < fin:
                freq = franja['frecuencia_min']
                resto = (minuto_salida - inicio) % freq
                espera = 0 if resto == 0 else freq - resto
                break
            

        # Si ninguna franja cubre esa hora, la línea está cerrada
        if espera is None:
            continue

        for dest in lineas_destino:
            nodo_origen = (nombre_origen, org)
            nodo_destino = (nombre_destino, dest)

            # Si alguno de los nodos no existe en el grafo, saltamos
            if nodo_origen not in grafo or nodo_destino not in grafo:
                continue

            try:
                ruta = nx.astar_path(grafo, nodo_origen, nodo_destino,
                                     heuristic=heuristica, weight=peso_arista_lluvia)
                coste = nx.astar_path_length(grafo, nodo_origen, nodo_destino,
                                             heuristic=heuristica, weight=peso_arista_lluvia)

                coste += espera

                #Penalizacion de 2 minutos si se incia o termina en bus (tomamos como referencia la estacion de metro)
                if org.startswith('B'):
                    coste += TIEMPO_TRANSBORDO
                
                if dest.startswith('B'): 
                    coste += TIEMPO_TRANSBORDO

                #Ninguna linea del trayecto puede cerrar antes de la estimada de llegada
                minuto_llegada = minuto_salida + coste
                ruta_valida = True

                for estacion, linea in ruta:
                    franjas = datos_json['Lineas_horarios'][linea][-1]
                    hora_cierre, minuto_cierre = map(int, franjas['fin'].split(':'))
                    minuto_cierre_total = hora_cierre * 60 + minuto_cierre

                    if minuto_llegada > minuto_cierre_total:
                        ruta_valida = False
                        break

                if ruta_valida and coste < mejor_coste:
                    mejor_ruta = ruta
                    mejor_coste = coste

            except nx.NetworkXNoPath:
                continue

    #calculo de cuanto queda para el siguiente
    if mejor_ruta is None:
        return None, float('inf')
    return mejor_ruta, mejor_coste


#Mensaje cuando no hay ruta disponible
def diagnostico_sin_ruta(datos_json, nombre_origen,nombre_destino,hora,minuto,solo_accesible=True):
    if nombre_origen == nombre_destino:
        return "El origen y destino elegidos son la misma estación"

    minuto_salida = int(hora) * 60 + int(minuto)

    def esta_abierta(linea):
        for franja in datos_json['Lineas_horarios'][linea]:
            h_ini, m_ini = map(int, franja['inicio'].split(':'))
            h_fin, m_fin = map(int, franja['fin'].split(':'))
            inicio = h_ini * 60 + m_ini
            fin = h_fin * 60 + m_fin

            if inicio <= minuto_salida < fin:
                return True
        return False

    def info_horario(linea):
        franjas = datos_json['Lineas_horarios'][linea]
        hora_apertura = franjas[0]['inicio']
        hora_cierre = franjas[-1]['fin']

        if linea in datos_json['nombres_lineas_bus']:
            nombre_bus = datos_json['nombres_lineas_bus'][linea]
            return f"{linea} ({nombre_bus}) abre de {hora_apertura} a {hora_cierre}"
        else:
            return f"Línea {linea} abre de {hora_apertura} a {hora_cierre}"
    
    
    cerradas=[]
    for linea in datos_json['Lineas_horarios']:
        if not esta_abierta(linea):
            cerradas.append(info_horario(linea))
    
    cierran_pronto = []
    for linea in datos_json['Lineas_horarios']:
        franjas = datos_json['Lineas_horarios'][linea][-1]
        hora_cierre, minuto_cierre = map(int, franjas['fin'].split(':'))
        minuto_cierre = hora_cierre * 60 + minuto_cierre

        if minuto_salida < minuto_cierre <= minuto_salida + 60:
            cierran_pronto.append(info_horario(linea))

    todo = cerradas + cierran_pronto
    if len(todo) > 0:
        mensaje = "No hay ruta disponible (líneas cerradas o próximas al cierre):\n\n"
        mensaje += "\n".join(todo)
        return mensaje
    
    return "No existe conexión disponible entre estas estaciones con las opciones seleccionadas."

#Reconstruye la ruta entera con las paradas quitadas en modo accesible para dibujar e imprimir el recorrido completo
def expandir_ruta(ruta):
    if not ruta:
        return [] 

    ruta_completa = [ruta[0]]
    anterior = ruta[0]

    #Si dos nodos consecutivos pertenecen a la misma linea pero no son vecinas en grafo normal
    #metemos las estaciones intermedias q se han quitado
    for actual in ruta[1:]:
        if anterior[1] == actual[1] and not GRAFO_NORMAL.has_edge(anterior,actual):
            tramo_intermedio = nx.shortest_path(GRAFO_NORMAL,anterior,actual,weight='weight')

            for parada in tramo_intermedio[1:]:
                ruta_completa.append(parada)

        else:
            ruta_completa.append(actual)

        anterior=actual    
    return ruta_completa 

#Imprime por consola el itinerario completo que luego se plasma en la interfaz
def imprimir_ruta(ruta, coste, solo_accesible= False):
    if not ruta:
        print("No se encontró ninguna ruta.")
        return
    ruta_real = expandir_ruta(ruta)
    ruta_mostrar = []
    
    for estacion, linea in ruta_real:
        ruta_mostrar.append((estacion, linea))


    # Si empieza en bus, indicamos que sale desde la estación hacia la parada
    if ruta_mostrar[0][1].startswith('B'):
        ruta_mostrar.insert(0, (ruta_mostrar[0][0], 'Estación de metro'))

    # Si termina en bus, indicamos el paseo final hasta la estación de metro
    if ruta_mostrar[-1][1].startswith('B'):
        ruta_mostrar.append((ruta_mostrar[-1][0], 'Estación de metro'))

    print(f"\nRuta: {ruta_mostrar}")
    print(f"Coste: {coste} minutos")
    return ruta_mostrar

