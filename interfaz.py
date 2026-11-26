import tkinter as tk
from tkinter import ttk
import json
from busq import calcular_mejor_ruta
with open('fich.json', 'r', encoding='utf-8') as archivo:
    datos = json.load(archivo)


nombreOrigen=None
nombreDestino=None
cambioOrigen=False
cambioDestino=False


def calculo():
   rutaprueba,coste=calcular_mejor_ruta(datos,nombreOrigen,nombreDestino)
   print(rutaprueba)
   print(coste)

ventana =  tk.Tk()
ventana.title("Aplicación Metro Monterrey")
ventana.geometry("1000x720")

titulo = tk.Frame(ventana)
titulo.pack(fill="x")
tk.Label(titulo, text="Metro Monterrey",bg="#0a38ae",font=("Arial",20,"bold")).pack(pady=(10,0))

subtit = tk.Frame(ventana)
subtit.pack(fill="x")
tk.Label(subtit,text="Encuentra la mejor ruta de forma rápida",font=("Arial",17)).pack(pady=(0,10))

busq = tk.Frame(ventana)
busq.pack(pady=(40,0))
tk.Label(busq,text="Origen",font=("Arial",13)).grid(row=0,column=0,sticky="w",padx=10)
textoOrigen = ttk.Entry(busq, width=35,font=("Arial",10))
textoOrigen.grid(row=1,column=0,padx=10,pady=(0,5))
tk.Label(busq,text="Destino",font=("Arial",13)).grid(row=0,column=1,sticky="w",padx=10)
textoDestino = ttk.Entry(busq,width=35,font=("Arial",10))
textoDestino.grid(row=1,column=1,padx=10,pady=(0,5))

horario = tk.Frame(ventana)
horario.pack(pady=(20,0))
tk.Label(horario,text="Hora de salida",font=("Arial",13)).grid(row=0,sticky="w",padx=10)
textoHora=ttk.Entry(horario,width="25",font=("Arial",10,"bold"))
textoHora.grid(row=1,padx=10,pady=(0,5))

lluvia=tk.BooleanVar()
llueve = ttk.Checkbutton(ventana,text="Está lloviendo",variable=lluvia)
llueve.pack(pady=(10,10))
def confirmar():
   print("Origen: "+ textoOrigen.get() + "  Destino: "+ textoDestino.get() + "  Horario: "+ textoHora.get() + "  Esta lloviendo: " + str(lluvia.get()))

btnConfirm=tk.Button(ventana,text="Buscar Ruta",font=("Arial",16,"bold"),bg="#3498db",activebackground="#2980b9",cursor="hand2",command=calculo)
btnConfirm.pack(pady=(50,0))

origenEscogido=tk.Text(textoOrigen,width=35,font=("Arial",10))
DestinoEscogido=tk.Text(textoDestino,width=35,font=("Arial",10))


cont=1
marcoOrigen = ttk.Frame(ventana)
scrollOrigen = ttk.Scrollbar(marcoOrigen,orient="vertical")
listaOrigen=tk.Listbox(marcoOrigen,font=("Arial",16),cursor="hand2",selectmode="single",yscrollcommand=scrollOrigen.set)
for i in datos['estaciones']:
      listaOrigen.insert(cont,i)
      cont+=1

scrollOrigen.config(command=listaOrigen.yview)
scrollOrigen.pack(side="right",fill="y")
listaOrigen.pack(side="left",fill="both",expand=True)


cont=1
listaDestino=tk.Listbox(textoDestino,font=("Arial",16),cursor="hand2",selectmode="single")
for i in datos['estaciones']:
      listaDestino.insert(cont,i)
      cont+=1





def encontrarNombreOrigen(event):
   global nombreOrigen
   global cambioOrigen
   global listaOrigen
   global origenEscogido
   indice=listaOrigen.curselection()
   nombreOrigen=listaOrigen.get(indice)
   cambioOrigen=True
   marcoOrigen.pack_forget()
   #origenEscogido.insert(nombreOrigen)
   #origenEscogido.pack()

def encontrarNombreDestino(event):
   global nombreDestino
   global cambioDestino
   global listaDestino
   indice=listaDestino.curselection()
   nombreDestino=listaDestino.get(indice)
   cambioDestino=True
   listaDestino.destroy()

   DestinoEscogido.pack()

def listaseleccionOrigen(event):
   marcoOrigen.place(in_=textoOrigen,relx=0,rely=1,relwidth=1)
   marcoOrigen.lift()


def listaseleccionDestino(event):
   global listaDestino
   listaDestino.pack()



listaOrigen.bind("<<ListboxSelect>>",encontrarNombreOrigen)
listaDestino.bind("<<ListboxSelect>>",encontrarNombreDestino)
textoOrigen.bind("<Button-1>",listaseleccionOrigen)
textoDestino.bind("<Button-1>",listaseleccionDestino)
imagen=tk.PhotoImage(file="MapaMetro.png")
imagen= imagen.subsample(23,23)
tk.Label(ventana,image=imagen).pack(pady=20)
    
    

ventana.mainloop()