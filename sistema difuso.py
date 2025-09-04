import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import tkinter as tk
from tkinter import ttk

# Configuración del sistema difuso
# Variables de entrada
edad = ctrl.Antecedent(np.arange(0, 101, 1), 'edad')
imc = ctrl.Antecedent(np.arange(10, 41, 0.1), 'imc')

# Variable de salida
actividad = ctrl.Consequent(np.arange(0, 11, 1), 'actividad')

# Definir funciones de membresía para edad
edad['joven'] = fuzz.trapmf(edad.universe, [0, 0, 25, 35])
edad['adulto'] = fuzz.trimf(edad.universe, [30, 45, 60])
edad['mayor'] = fuzz.trapmf(edad.universe, [55, 65, 100, 100])

# Definir funciones de membresía para IMC
imc['bajo'] = fuzz.trapmf(imc.universe, [10, 10, 18.5, 22])
imc['normal'] = fuzz.trimf(imc.universe, [20, 22, 25])
imc['alto'] = fuzz.trapmf(imc.universe, [24, 28, 40, 40])

# Definir funciones de membresía para actividad
actividad['baja'] = fuzz.trimf(actividad.universe, [0, 2, 4])
actividad['moderada'] = fuzz.trimf(actividad.universe, [3, 5, 7])
actividad['alta'] = fuzz.trimf(actividad.universe, [6, 8, 10])

# Crear reglas difusas
regla1 = ctrl.Rule(edad['joven'] & imc['bajo'], actividad['alta'])
regla2 = ctrl.Rule(edad['joven'] & imc['normal'], actividad['alta'])
regla3 = ctrl.Rule(edad['adulto'] & imc['normal'], actividad['moderada'])
regla4 = ctrl.Rule(edad['adulto'] & imc['alto'], actividad['baja'])
regla5 = ctrl.Rule(edad['mayor'] & imc['alto'], actividad['baja'])
regla6 = ctrl.Rule(edad['mayor'] & imc['normal'], actividad['moderada'])

# Sistema de control
sistema_ctrl = ctrl.ControlSystem([regla1, regla2, regla3, regla4, regla5, regla6])
sistema = ctrl.ControlSystemSimulation(sistema_ctrl)

# Interfaz gráfica
class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Sistema de Recomendación de Actividad Física")
        
        # Frame principal
        main_frame = ttk.Frame(root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Entrada de datos
        ttk.Label(main_frame, text="Edad:").grid(row=0, column=0, sticky=tk.W)
        self.edad_var = tk.DoubleVar(value=30)
        edad_spinbox = ttk.Spinbox(main_frame, from_=0, to=100, textvariable=self.edad_var, width=10)
        edad_spinbox.grid(row=0, column=1, sticky=tk.W)
        
        ttk.Label(main_frame, text="IMC:").grid(row=1, column=0, sticky=tk.W)
        self.imc_var = tk.DoubleVar(value=22)
        imc_spinbox = ttk.Spinbox(main_frame, from_=10, to=40, increment=0.1, textvariable=self.imc_var, width=10)
        imc_spinbox.grid(row=1, column=1, sticky=tk.W)
        
        # Botón de cálculo
        calcular_btn = ttk.Button(main_frame, text="Calcular Recomendación", command=self.calcular)
        calcular_btn.grid(row=2, column=0, columnspan=2, pady=10)
        
        # Resultado
        self.resultado_var = tk.StringVar()
        ttk.Label(main_frame, text="Recomendación:").grid(row=3, column=0, sticky=tk.W)
        resultado_label = ttk.Label(main_frame, textvariable=self.resultado_var, font=('Arial', 12, 'bold'))
        resultado_label.grid(row=3, column=1, sticky=tk.W)
        
        # Gráficos
        self.fig, self.ax = plt.subplots(figsize=(8, 6))
        self.canvas = FigureCanvasTkAgg(self.fig, master=main_frame)
        self.canvas.get_tk_widget().grid(row=4, column=0, columnspan=2, pady=10)
        
    def calcular(self):
        # Obtener valores de entrada
        edad_val = self.edad_var.get()
        imc_val = self.imc_var.get()
        
        # Simular sistema
        sistema.input['edad'] = edad_val
        sistema.input['imc'] = imc_val
        sistema.compute()
        
        # Obtener resultado
        actividad_val = sistema.output['actividad']
        
        # Determinar recomendación
        if actividad_val <= 4:
            recomendacion = "Baja"
        elif actividad_val <= 7:
            recomendacion = "Moderada"
        else:
            recomendacion = "Alta"
        
        self.resultado_var.set(f"{recomendacion} ({actividad_val:.2f}/10)")
        
        # Visualizar resultados
        self.ax.clear()
        
        # Graficar funciones de membresía de entrada
        edad.view(ax=self.ax, label='Edad')
        imc.view(ax=self.ax, label='IMC')
        
        # Graficar función de membresía de salida
        actividad.view(ax=self.ax, label='Actividad')
        
        # Marcar valores de entrada
        self.ax.axvline(x=edad_val, color='r', linestyle='--', label=f'Edad: {edad_val}')
        self.ax.axvline(x=imc_val, color='g', linestyle='--', label=f'IMC: {imc_val}')
        
        # Marcar resultado
        self.ax.axvline(x=actividad_val, color='b', linestyle='-', linewidth=3, label=f'Actividad: {actividad_val:.2f}')
        
        self.ax.set_title('Sistema de Lógica Difusa - Recomendación de Actividad Física')
        self.ax.legend()
        self.ax.grid(True)
        
        self.canvas.draw()

# Ejecutar aplicación
if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()