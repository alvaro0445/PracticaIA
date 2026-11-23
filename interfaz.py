import tkinter as tk
from tkinter import ttk

ventana =  tk.Tk()
ventana.title("Aplicación Metro Monterrey")
ventana.geometry("1000x720")

titulo = tk.Frame(ventana)
titulo.pack(fill="x")
tk.Label(titulo, text="Metro Monterrey",font=("Arial",20,"bold")).pack(pady=(10,0))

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
def confirmar():
   print("Origen: "+ textoOrigen.get() + "  Destino: "+ textoDestino.get())

btnConfirm=tk.Button(ventana,text="Buscar Ruta",font=("Arial",16,"bold"),bg="#3498db",activebackground="#2980b9",cursor="hand2",command=confirmar)
btnConfirm.pack(pady=(50,0))

imagen=tk.PhotoImage(file="MapaMetro.png")
imagen= imagen.subsample(23,23)
tk.Label(ventana,image=imagen).pack(pady=20)





ventana.mainloop()