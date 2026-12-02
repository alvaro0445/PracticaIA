import random
import tkinter as tk
from tkinter import ttk,messagebox
import customtkinter
import json
from busq import calcular_mejor_ruta,imprimir_ruta,GRAFO_ACC,GRAFO_NORMAL, expandir_ruta, diagnostico_sin_ruta

#Cargamos datos del json
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)

#Variables globales
nombreOrigen=None
nombreDestino=None
nombreOrigenAnterior=None
nombreDestinoAnterior=None
cambioOrigen=False
cambioDestino=False
cambioHora=False
cambioMinuto=False
cambioBotonOrigen=False
cambioBotonDestino=False
cambioBotonHora=False
cambioBotonMinuto=False
horaActual=-1
minutoActual=-1


customtkinter.set_appearance_mode("dark")

ventana =  tk.Tk()
ventana.configure(bg="#121212")

#Dibujar grafo
ANCHO_MAPA, ALTO_MAPA, MARGEN = 1150,520,30
canvas = tk.Canvas(ventana, width=ANCHO_MAPA, height=ALTO_MAPA, bg="#1e1e1e", highlightthickness=0)
canvas.place(x=275, rely=1.0, anchor="sw", y=-15)
lats = [info["coordenadas"]["lat"] for info in datos["estaciones"].values()]
lons = [info["coordenadas"]["lon"] for info in datos["estaciones"].values()]
min_lat, max_lat = min(lats), max(lats)
min_lon, max_lon = min(lons), max(lons)


#dejamos q se pueda llamar sin linea para usar como getter
def coord_a_xy(estacion, linea=None):
   c = datos["estaciones"][estacion]["coordenadas"]
   x = MARGEN + (c["lon"] - min_lon) / (max_lon - min_lon) * (ANCHO_MAPA - 2 * MARGEN)
   y = ALTO_MAPA - MARGEN - (c["lat"] - min_lat) / (max_lat - min_lat) * (ALTO_MAPA - 77- MARGEN)

   if(linea and linea.startswith('B')):
      x = x+9
      y = y+9

   return x, y


def dibujar_grafo(ruta=None):
   canvas.delete("all")
   grafo = GRAFO_ACC if accesible.get() else GRAFO_NORMAL
   
   #aristas
   for (est1, linea1), (est2, linea2) in GRAFO_NORMAL.edges():
       if est1 != est2:

         x1, y1 = coord_a_xy(est1,linea1)
         x2, y2 = coord_a_xy(est2,linea2)

#pintamos cada linea de un color
         #if(linea1.startswith('B') and minusvalia.get()):
            #canvas.create_line(x1, y1, x2, y2, fill="#FF00DD", width=1.5)
         if(linea1 == 'L1'):
            canvas.create_line(x1, y1, x2, y2, fill="#F4D03F", width=1.5)
         if(linea1 == 'L2'):
            canvas.create_line(x1, y1, x2, y2, fill="#2ECC71", width=1.5)
         if(linea1 == 'L3'):
            canvas.create_line(x1, y1, x2, y2, fill="#E74C3C", width=1.5)
   if accesible.get():
         for (est1, linea1), (est2, linea2) in GRAFO_ACC.edges():
               if est1 != est2 and linea1.startswith('B'):
            
                  x1, y1 = coord_a_xy(est1,linea1)
                  x2, y2 = coord_a_xy(est2,linea2)
                  canvas.create_line(x1, y1, x2, y2, fill="#FF00DD", width=1.5)

         for est, linea in grafo.nodes():
            if linea.startswith('B'):
               x,y = coord_a_xy(est,linea)
               canvas.create_oval(x - 3, y - 3, x + 3, y + 3, fill="#999999", outline="")
               
   # Nodos y nombres del grafo
   ajustes = {
      "Talleres": (10, 0, "w"),
      "San Bernabe": (7, -5, "w"),
      "Unidad Modelo": (-7, 3, "e"),
      "Aztlan": (6, -3, "sw"),
      "Penitenciaria": (-7, 0, "e"),
      "Alfonso Reyes": (7, 0, "w"),
      "Mitras": (-7, 0, "e"),
      "Simon Bolivar": (7, 0, "w"),
      "Hospital": (-7, 0, "e"),
      "Edison": (0, 5, "n"),
      "Central": (0, -6, "s"),
      "Sendero": (-7, 0, "e"),
      "Santiago Tapia": (-7, 1, "e"),
      "San Nicolas": (7, 0, "w"),
      "Anahuac": (-7, -1, "e"),
      "Universidad": (7, 0, "w"),
      "Niños Heroes": (-7, 0, "e"),
      "Regina": (7, 0, "w"),
      "General Anaya": (-7, 0, "e"),
      "Cuauhtemoc": (-7, 5, "ne"),
      "Del Golfo": (0, -6, "s"),
      "Alameda": (-7, 0, "e"),
      "Fundadores": (-7, 0, "e"),
      "General I. Zaragoza": (-33, -9, "sw"),
      "Padre Mier": (-2, 7, "n"),
      "Santa Lucia": (0, 10, "n"),
      "Colonia Obrera": (7, 0, "w"),
      "Felix U. Gomez": (-7, 1, "ne"),
      "Metalúrgicos": (-7, -4, "e"),
      "Parque Fundidora": (0, -7, "s"),
      "Y Griega": (0, 10, "n"),
      "Eloy Cavazos": (0, -10, "s"),
      "Lerdo de Tejada": (0, 10, "n"),
      "Exposicion": (0, -9, "s"),
      "Colonia Moderna": (-7, 0, "e"),
      "Ruiz Cortines": (7, 5, "w"),
      "Los Angeles": (-7, -6, "e"),
      "Hospital Metropolitano": (0, -7, "s"),
   }

   estaciones_dibujadas = set()
   for est, linea in grafo.nodes():
      if est in estaciones_dibujadas:
         continue
      estaciones_dibujadas.add(est)
      x, y = coord_a_xy(est, linea)

      dx, dy, ancla = ajustes.get(est, (0, -8, "s"))
      canvas.create_text(x + dx, y + dy, text=est, fill="#EEEEEE", font=("Segoe UI", 8, "bold"), anchor=ancla)
      canvas.create_oval(x - 4, y - 4, x + 4, y + 4, fill="#00B4D8", outline="#FFFFFF", width=1)            


   
   if ruta:
      ruta_completa = expandir_ruta(ruta)
      for i in range(len(ruta_completa) - 1):
        est1, linea1 = ruta_completa[i]
        est2, linea2 = ruta_completa[i + 1]
        x1, y1 = coord_a_xy(est1,linea1)
        x2, y2 = coord_a_xy(est2,linea2)
        canvas.create_line(x1, y1, x2, y2, fill="#00FFFF", width=3.5)
      for est, linea in ruta_completa:
        x, y = coord_a_xy(est,linea)
        canvas.create_oval(x - 5, y - 5, x + 5, y + 5, fill="#F72585", outline="white", width=2)

   leyenda = [("Línea 1", "#F4D03F"), ("Línea 2", "#2ECC71"), ("Línea 3", "#E74C3C"), ("Bus (Acc.)", "#FF00DD"), ("Ruta óptima", "#00FFFF")]
   for idx, (nombre_l, color_l) in enumerate(leyenda):
      y_l = 18 + idx * 18
      canvas.create_line(ANCHO_MAPA - 135, y_l, ANCHO_MAPA - 110, y_l, fill=color_l, width=3)
      canvas.create_text(ANCHO_MAPA - 102, y_l, text=nombre_l, fill="#CCCCCC", font=("Segoe UI", 9), anchor="w")

def llegada(coste):
   global minutoActual
   global horaActual
   minuto=minutoActual
   hora=horaActual
   minuto= int(minuto)
   hora= int(hora)

   carreoHora=0
   minuto=minuto+coste
   while minuto>=60:
      minuto=minuto-60
      carreoHora+=1
   
   hora = (hora + carreoHora) % 24
   return hora,minuto

def calculo():
   global cambioOrigen
   global cambioDestino
   global cambioHora
   global cambioMinuto
   global nombreOrigen
   global nombreDestino
   global horaActual
   global minutoActual
   global resumenHoraLlegada
   global resumenHoraSalida
   global resumenTiempo
   if cambioOrigen==False and cambioDestino==False:
      messagebox.showerror("Error en Paradas","No se ha introducido ningún origen ni destino")
   elif cambioOrigen==False:
      messagebox.showerror("Error en Origen","No se ha introducido ningún origen")
   elif cambioDestino==False:
      messagebox.showerror("Error en Destino","No se ha introducido ningún destino")
   elif cambioHora==False and cambioMinuto==False:
      messagebox.showerror("Error de la hora de salida","No se ha introducido ni la hora ni el minuto de salida")
   elif cambioHora==False:
      messagebox.showerror("Error en la hora","No se ha introducido la hora de salida")
   elif cambioMinuto==False:
      messagebox.showerror("Error en el minuto","No se ha introducido el minuto de salida")
   else:
      hora_sel = int(horaActual)
      minuto_sel = int(minutoActual)

      rutaprueba,coste=calcular_mejor_ruta(datos,nombreOrigen,nombreDestino,hora_sel,minuto_sel,accesible.get(),lluvia.get())

      if coste == float('inf'): 
         diagnostico = diagnostico_sin_ruta(datos, nombreOrigen, nombreDestino, hora_sel, minuto_sel, accesible.get())
         messagebox.showwarning("Ruta no disponible", diagnostico)
      else:
         imprimir_ruta(rutaprueba,coste,accesible.get())
         dibujar_grafo(rutaprueba)
         horaLlegada,minutoLlegada=llegada(coste)
         if horaLlegada < 10:
            horaLlegada=f"0{horaLlegada}"

         if minutoLlegada < 10:
            minutoLlegada=f"0{minutoLlegada}"

         messagebox.showinfo("Tiempo de ruta",f"El trayecto de {nombreOrigen} a {nombreDestino} va a tardar {coste} minutos. Se estima la hora de llegada a {horaLlegada}:{minutoLlegada}")
      
         resumenTrayecto.configure(text=f"Trayecto: {nombreOrigen} → {nombreDestino}")
         resumenHoraLlegada.configure(text=f"Hora de Llegada: {horaLlegada}:{minutoLlegada}")
         resumenHoraSalida.configure(text=f"Hora de Salida: {horaActual}:{minutoActual}")
         resumenTiempo.configure(text=f"Tiempo: {coste} minutos")
         ruta_expandida = imprimir_ruta(rutaprueba, coste, accesible.get())

         lineas_texto = []
         for estacion, linea in ruta_expandida:
            if linea in datos['nombres_lineas_bus']:
               nombre_linea = datos['nombres_lineas_bus'][linea]
            elif linea.startswith('L'):
               nombre_linea = f"Línea {linea[1]}"
            else:
               nombre_linea = linea
                     
            lineas_texto.append(f"{estacion} ({nombre_linea})")


         textoItinerario.configure(state="normal")
         textoItinerario.delete("1.0", "end")
         textoItinerario.insert("1.0", "\n".join(lineas_texto))
         textoItinerario.configure(state="disabled")   
        

def mapa_amplio():
   ventana_mapa = tk.Toplevel(ventana)
   ventana_mapa.title("Mapa Oficial - Metro Monterrey")
   ventana_mapa.configure(bg="#1e1e1e")

   img_original = tk.PhotoImage(file="MapaMetro.png")
   alto_objetivo = int(ventana.winfo_screenheight() * 0.80)
   factor = (img_original.height() // alto_objetivo) + 1
   img_grande = img_original.subsample(factor, factor)

   etiqueta_mapa = tk.Label(ventana_mapa, image=img_grande, bg="#1e1e1e")
   etiqueta_mapa.image = img_grande
   etiqueta_mapa.pack(padx=15, pady=15)








#Diseño ventana

ventana.title("Aplicación Metro Monterrey")
ventana.geometry("1220x860")  #"1920x1080" valor original
ventana.configure(bg="#1e1e1e")

titulo = customtkinter.CTkLabel(ventana, text="Metro Monterrey", font=("Segoe UI", 36, "bold"), text_color="#00B4D8")
titulo.pack(pady=(20, 0))

subtit = customtkinter.CTkLabel(ventana, text="Encuentra la mejor ruta de forma rápida", font=("Segoe UI", 18), text_color="#A0A0A0")
subtit.pack(pady=(0, 20))

busq = tk.Frame(ventana, bg="#1e1e1e")
busq.pack(pady=10)
tk.Label(busq,text="Origen",font=("Segoe UI",16),fg="#ffffff",bg="#1e1e1e").grid(row=0,column=0,sticky="w",padx=10)


def listaseleccionOrigen():
   global cambioBotonOrigen
   if cambioBotonOrigen==True:
      marcoOrigen.place_forget()
      cambioBotonOrigen=False
   else:
      marcoOrigen.place(in_=textoOrigen,relx=0,rely=1,relwidth=1)
      marcoOrigen.lift()
      cambioBotonOrigen=True

def listaseleccionDestino():
   global cambioBotonDestino
   if cambioBotonDestino==True:
      marcoDestino.place_forget()
      cambioBotonDestino=False
   else:
      marcoDestino.place(in_=textoDestino,relx=0,rely=1,relwidth=1)
      marcoDestino.lift()
      cambioBotonDestino=True


def listaseleccionHora():
   global cambioBotonHora
   if cambioBotonHora==True:
      marcoHora.place_forget()
      cambioBotonHora=False
   else:
      marcoHora.place(in_=textoHora,relx=0,rely=1,relwidth=1)
      marcoHora.lift()
      cambioBotonHora=True

def listaseleccionMinuto():
   global cambioBotonMinuto
   if cambioBotonMinuto==True:
      marcoMinuto.place_forget()
      cambioBotonMinuto=False
   else:
      cambioBotonMinuto=True
      marcoMinuto.place(in_=textoMinuto,relx=0,rely=1,relwidth=1)
      marcoMinuto.lift()

textoOrigen = customtkinter.CTkButton(busq, width=295,text="Selecciona Origen",font=("Segoe UI",16),fg_color="#2B2B2B", hover_color="#3A3A3A", corner_radius=10, command=listaseleccionOrigen)
textoOrigen.grid(row=1,column=0,padx=10,pady=(0,5))
textoOrigen.grid_propagate(False)
tk.Label(busq,text="Destino",font=("Arial",18),fg="#ffffff",bg="#1e1e1e").grid(row=0,column=1,sticky="w",padx=10)
textoDestino = customtkinter.CTkButton(busq, width=295, text="Selecciona Destino", font=("Segoe UI", 16), fg_color="#2B2B2B", hover_color="#3A3A3A", corner_radius=10, command=listaseleccionDestino)
textoDestino.grid(row=1,column=1,padx=10,pady=(0,5))
textoDestino.grid_propagate(False)

opciones = tk.Frame(ventana)
opciones.configure(bg="#1e1e1e")
opciones.pack(pady=(20,0))
tk.Label(opciones,text="Hora de salida",font=("Segoe UI",16),bg="#1e1e1e",fg="#ffffff").grid(row=0,column=0, columnspan=3,sticky="w",padx=10)
#textoHora=ttk.Entry(opciones,width="25",font=("Arial",10,"bold"))
#textoHora.grid(row=1,column=0,padx=10,pady=(0,5))



textoHora= customtkinter.CTkButton(opciones, text="Hora", font=("Segoe UI", 14, "bold"), fg_color="#2B2B2B", hover_color="#3A3A3A", width=80, corner_radius=8, command=listaseleccionHora)
textoHora.grid(row=1,column=0,padx=10,pady=(0,5))
textoHora.grid_propagate(False)

tk.Label(opciones,text=":",font=("Segoe UI",16),bg="#1e1e1e",fg="#ffffff").grid(row=1,column=1,sticky="w",padx=2)

textoMinuto = customtkinter.CTkButton(opciones, text="Minuto", font=("Segoe UI", 14, "bold"), fg_color="#2B2B2B", hover_color="#3A3A3A", width=80, corner_radius=8, command=listaseleccionMinuto)
textoMinuto.grid(row=1,column=2,padx=(4, 10), pady=(0, 5))
textoMinuto.grid_propagate(False)

accesible = tk.BooleanVar()
acces = customtkinter.CTkCheckBox(opciones, text="Accesibilidad", variable=accesible, font=("Segoe UI", 14), text_color="#FFFFFF", fg_color="#00B4D8", hover_color="#0077B6", command=dibujar_grafo)
acces.grid(row=1, column=3, padx=10, pady=(0,5))

lluvia = tk.BooleanVar()
llueve = customtkinter.CTkCheckBox(opciones, text="Está lloviendo", variable=lluvia, font=("Segoe UI", 14), text_color="#FFFFFF", fg_color="#00B4D8", hover_color="#0077B6")
llueve.grid(row=1, column=4, padx=10, pady=(0,5))

def confirmar():
   print("Origen: "+ textoOrigen.get() + "  Destino: "+ textoDestino.get() + "  Horario: "+ textoHora.get() + "  Esta lloviendo: " + str(lluvia.get()))

zonabotones= tk.Frame(ventana)
zonabotones.configure(bg="#1e1e1e")
zonabotones.pack(pady=(30,0))

btnConfirm = customtkinter.CTkButton(zonabotones, text="Buscar Ruta", font=("Segoe UI", 16, "bold"), fg_color="#00B4D8", hover_color="#0077B6", height=40, width=150, corner_radius=10, command=calculo)
btnConfirm.grid(row=1,column=1,padx=10,pady=(0,5))

#botonAmpliaMapa = customtkinter.CTkButton(zonabotones, text="Ampliar mapa", font=("Segoe UI", 16, "bold"), fg_color="#2B2B2B", hover_color="#3A3A3A", height=40, width=150, corner_radius=10, command=mapa_amplio)
#botonAmpliaMapa.grid(row=1,column=2,padx=10,pady=(0,5))

cont=1
marcoOrigen = ttk.Frame(ventana)
scrollOrigen = ttk.Scrollbar(marcoOrigen,orient="vertical")
listaOrigen=tk.Listbox(marcoOrigen,font=("Arial",16),cursor="hand2",selectmode="single",exportselection=False,yscrollcommand=scrollOrigen.set)
for i in datos['estaciones']:
      listaOrigen.insert(cont,i)
      cont+=1

scrollOrigen.config(command=listaOrigen.yview)
scrollOrigen.pack(side="right",fill="y")
listaOrigen.pack(side="left",fill="both",expand=True)


cont=1
marcoDestino = ttk.Frame(ventana)
scrollDestino = ttk.Scrollbar(marcoDestino,orient="vertical")
listaDestino=tk.Listbox(marcoDestino,font=("Arial",16),cursor="hand2",selectmode="single",exportselection=False,yscrollcommand=scrollDestino.set)
for i in datos['estaciones']:
      listaDestino.insert(cont,i)
      cont+=1
scrollDestino.config(command=listaDestino.yview)
scrollDestino.pack(side="right",fill="y")
listaDestino.pack(side="left",fill="both",expand=True)

cont=1
marcoHora= ttk.Frame(ventana)
scrollHora= ttk.Scrollbar(marcoHora,orient="vertical")
listaHora=tk.Listbox(marcoHora,font=("Arial",16),cursor="hand2",selectmode="single",exportselection=False,yscrollcommand=scrollHora.set)
hora=0
while hora < 24:
   if hora < 10:
      listaHora.insert(cont,f"0{hora}")
   else:
      listaHora.insert(cont,hora)
   cont+=1
   hora+=1
scrollHora.config(command=listaHora.yview)
scrollHora.pack(side="right",fill="y")
listaHora.pack(side="left",fill="both",expand=True)

cont=1
marcoMinuto= ttk.Frame(ventana)
scrollMinuto= ttk.Scrollbar(marcoMinuto,orient="vertical")
listaMinuto= tk.Listbox(marcoMinuto,font=("Arial",16),cursor="hand2",selectmode="single",exportselection=False,yscrollcommand=scrollMinuto.set)
minuto=0
while minuto < 60:
   if minuto < 10:
      listaMinuto.insert(cont,f"0{minuto}")
   else:
      listaMinuto.insert(cont,minuto)
   cont+=1
   minuto+=1
scrollMinuto.config(command=listaMinuto.yview)
scrollMinuto.pack(side="right",fill="y")
listaMinuto.pack(side="left",fill="both",expand=True)

marcoResumen = customtkinter.CTkFrame(ventana, fg_color="#252525", corner_radius=10, border_width=1, border_color="#333333")
marcoResumen.place(x=20, rely=0.52, anchor="w")

customtkinter.CTkLabel(marcoResumen, text="Resumen", font=("Segoe UI", 18, "bold"), text_color="#00B4D8").grid(row=0, column=1, sticky="w", padx=15, pady=(10,5))

resumenTrayecto = customtkinter.CTkLabel(marcoResumen, text="Trayecto: -", font=("Segoe UI", 13, "bold"), text_color="#E0E0E0", wraplength=215, justify="left")
resumenTrayecto.grid(row=1, column=1, sticky="w", padx=15, pady=2)
resumenHoraSalida = customtkinter.CTkLabel(marcoResumen, text="Hora de Salida:", font=("Segoe UI", 14), text_color="#FFFFFF")
resumenHoraSalida.grid(row=2, column=1, sticky="w", padx=15, pady=2)
resumenHoraLlegada = customtkinter.CTkLabel(marcoResumen, text="Hora de Llegada:", font=("Segoe UI", 14), text_color="#FFFFFF")
resumenHoraLlegada.grid(row=3, column=1, sticky="w", padx=15, pady=2)
resumenTiempo = customtkinter.CTkLabel(marcoResumen, text="Tiempo:", font=("Segoe UI", 14), text_color="#FFFFFF")
resumenTiempo.grid(row=4, column=1, sticky="w", padx=15, pady=(2,10))

marcoItinerario = customtkinter.CTkFrame(ventana, fg_color="#252525", corner_radius=10, border_width=1, border_color="#333333")
marcoItinerario.place(x=20, rely=0.78, anchor="w")

customtkinter.CTkLabel(marcoItinerario, text="Itinerario", font=("Segoe UI", 18, "bold"), text_color="#00B4D8").pack(anchor="w", padx=15, pady=(10, 5))

textoItinerario = customtkinter.CTkTextbox(marcoItinerario, width=215, height=175, font=("Segoe UI", 12), fg_color="#1e1e1e", text_color="#FFFFFF", corner_radius=8)
textoItinerario.pack(padx=12, pady=(0, 12))
textoItinerario.configure(state="disabled")

def encontrarNombreOrigen(event):
   global nombreOrigen
   global cambioOrigen
   global listaOrigen
   global origenEscogido
   global cambioBotonOrigen
   indice=listaOrigen.curselection()
   nombreOrigen=listaOrigen.get(indice)
   cambioOrigen=True
   marcoOrigen.place_forget()
   textoOrigen.configure(text=nombreOrigen)
   cambioBotonOrigen=False
   #textoOrigen.delete(0,"end")

   #textoOrigen.insert(0,nombreOrigen)
   #origenEscogido.insert(nombreOrigen)
   #origenEscogido.pack()

def encontrarNombreDestino(event):
   global nombreDestino
   global cambioDestino
   global listaDestino
   global cambioBotonDestino
   indice=listaDestino.curselection()
   nombreDestino=listaDestino.get(indice)
   cambioDestino=True
   marcoDestino.place_forget()
   #textoDestino.delete(0,"end")
   #textoDestino.insert(0,nombreDestino)
   textoDestino.configure(text=nombreDestino)
   cambioBotonDestino=False

def encontrarHora(event):
   global horaActual
   global textoHora
   global cambioHora
   global cambioBotonHora
   indice=listaHora.curselection()
   horaActual = listaHora.get(indice)
   cambioHora=True
   marcoHora.place_forget()
   textoHora.configure(text=horaActual)
   cambioBotonHora=False

def encontrarMinuto(event):
   global minutoActual
   global textoMinuto
   global cambioMinuto
   global cambioBotonMinuto
   indice=listaMinuto.curselection()
   minutoActual= listaMinuto.get(indice)
   cambioMinuto=True
   marcoMinuto.place_forget()
   textoMinuto.configure(text=minutoActual)
   cambioBotonMinuto=False
#def listaseleccionOrigen(event):
#   marcoOrigen.place(in_=textoOrigen,relx=0,rely=1,relwidth=1)
#   marcoOrigen.lift()


#para poner estilo oscuro en la lista que se despliega
for lb in (listaOrigen, listaDestino, listaHora, listaMinuto):
   lb.configure(bg="#2B2B2B", fg="#FFFFFF", font=("Segoe UI",14),
                selectbackground="#00B4D8", selectforeground="#FFFFFF",
                highlightthickness=0, borderwidth=0, activestyle="none")

#def listaseleccionDestino(event):
#   marcoDestino.place(in_=textoDestino,relx=0,rely=1,relwidth=1)
#   marcoDestino.lift()
listaOrigen.bind("<<ListboxSelect>>",encontrarNombreOrigen)
listaDestino.bind("<<ListboxSelect>>",encontrarNombreDestino)
listaHora.bind("<<ListboxSelect>>",encontrarHora)
listaMinuto.bind("<<ListboxSelect>>",encontrarMinuto)
#textoOrigen.bind("<Button-1>",listaseleccionOrigen)
#textoDestino.bind("<Button-1>",listaseleccionDestino)
 
dibujar_grafo()
ventana.mainloop()