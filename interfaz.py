import tkinter as tk
from tkinter import ttk
import json
from busq import calcular_mejor_ruta,imprimir_ruta
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)


nombreOrigen=None
nombreDestino=None
cambioOrigen=False
cambioDestino=False


def calculo():
   rutaprueba,coste=calcular_mejor_ruta(datos,nombreOrigen,nombreDestino,minusvalia.get(),lluvia.get())
   imprimir_ruta(rutaprueba,coste,minusvalia)

ventana =  tk.Tk()
ventana.title("Aplicación Metro Monterrey")
ventana.geometry("1920x1080")
ventana.configure(bg="#1e1e1e")

titulo = tk.Frame(ventana)
titulo.configure(bg="#1e1e1e")
titulo.pack(fill="x")
tk.Label(titulo, text="Metro Monterrey",bg="#0a38ae",font=("Lexend",30,"bold")).pack(pady=(10,0))

subtit = tk.Frame(ventana)
subtit.configure(bg="#1e1e1e")
subtit.pack(fill="x")
tk.Label(subtit,text="Encuentra la mejor ruta de forma rápida",bg="#AB0808",font=("Lexend",25)).pack(pady=(0,10))

busq = tk.Frame(ventana)
busq.configure(bg="#1e1e1e")
busq.pack(pady=(40,0))
tk.Label(busq,text="Origen",font=("Arial",18),fg="#ffffff",bg="#1e1e1e").grid(row=0,column=0,sticky="w",padx=10)
textoOrigen = ttk.Entry(busq, width=35,font=("Arial",15))
textoOrigen.grid(row=1,column=0,padx=10,pady=(0,5))
tk.Label(busq,text="Destino",font=("Arial",18),fg="#ffffff",bg="#1e1e1e").grid(row=0,column=1,sticky="w",padx=10)
textoDestino = ttk.Entry(busq,width=35,font=("Arial",15))
textoDestino.grid(row=1,column=1,padx=10,pady=(0,5))

opciones = tk.Frame(ventana)
opciones.configure(bg="#1e1e1e")
opciones.pack(pady=(20,0))
tk.Label(opciones,text="Hora de salida",font=("Arial",16),bg="#1e1e1e",fg="#ffffff").grid(row=0,sticky="w",padx=10)
textoHora=ttk.Entry(opciones,width="25",font=("Arial",10,"bold"))
textoHora.grid(row=1,column=0,padx=10,pady=(0,5))

estiloCheck = ttk.Style()
estiloCheck.configure("A.TCheckbutton",font=("Arial",14),background="#1e1e1e",foreground="#ffffff")

minusvalia = tk.BooleanVar()
acces = ttk.Checkbutton(opciones,text="Minusvalía",variable=minusvalia,style="A.TCheckbutton")
acces.grid(row=1,column=1,padx=10,pady=(0,5))


lluvia=tk.BooleanVar()
llueve = ttk.Checkbutton(opciones,text="Está lloviendo",variable=lluvia,style="A.TCheckbutton")
llueve.grid(row=1,column=2,padx=10,pady=(0,5))

def confirmar():
   print("Origen: "+ textoOrigen.get() + "  Destino: "+ textoDestino.get() + "  Horario: "+ textoHora.get() + "  Esta lloviendo: " + str(lluvia.get()))

btnConfirm=tk.Button(ventana,text="Buscar Ruta",font=("Arial",16,"bold"),bg="#3498db",activebackground="#2980b9",cursor="hand2",command=calculo)
btnConfirm.pack(pady=(30,0))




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





def encontrarNombreOrigen(event):
   global nombreOrigen
   global cambioOrigen
   global listaOrigen
   global origenEscogido
   indice=listaOrigen.curselection()
   nombreOrigen=listaOrigen.get(indice)
   cambioOrigen=True
   marcoOrigen.place_forget()
   textoOrigen.delete(0,"end")
   textoOrigen.insert(0,nombreOrigen)
   #origenEscogido.insert(nombreOrigen)
   #origenEscogido.pack()

def encontrarNombreDestino(event):
   global nombreDestino
   global cambioDestino
   global listaDestino
   indice=listaDestino.curselection()
   nombreDestino=listaDestino.get(indice)
   cambioDestino=True
   marcoDestino.place_forget()
   textoDestino.delete(0,"end")
   textoDestino.insert(0,nombreDestino)

def listaseleccionOrigen(event):
   marcoOrigen.place(in_=textoOrigen,relx=0,rely=1,relwidth=1)
   marcoOrigen.lift()


def listaseleccionDestino(event):
   marcoDestino.place(in_=textoDestino,relx=0,rely=1,relwidth=1)
   marcoDestino.lift



listaOrigen.bind("<<ListboxSelect>>",encontrarNombreOrigen)
listaDestino.bind("<<ListboxSelect>>",encontrarNombreDestino)
textoOrigen.bind("<Button-1>",listaseleccionOrigen)
textoDestino.bind("<Button-1>",listaseleccionDestino)
imagen=tk.PhotoImage(file="MapaMetro.png")
imagen= imagen.subsample(23,23)
mapa = tk.Label(ventana,image=imagen)
mapa.place(relx=0.5,rely=1.0,anchor="s", y=-20)
mapa.lower()

    
    

ventana.mainloop()