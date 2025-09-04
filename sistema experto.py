import clips
import random
import tkinter as tk
from tkinter import ttk, messagebox
from collections import deque

class JuegoPPT:
    def __init__(self):
        self.sistemaExperto = clips.Environment()
        self.opciones = ["piedra", "papel", "tijera"]
        self.emojis = {"piedra": "🪨", "papel": "📄", "tijera": "✂️"}
        
        # Contadores de victorias
        self.victorias_jugador = 0
        self.victorias_computadora = 0
        self.empates = 0
        
        # Historial de jugadas (máximo 10 para mostrar)
        self.historial = deque(maxlen=10)
        
        # Definir las reglas del juego con mejor formato
        self.reglas = [
            "(defrule jugador_gana "
            "  (jugador ?j) "
            "  (computadora ?c) "
            "  (test (or (and (eq ?j piedra) (eq ?c tijera)) "
            "             (and (eq ?j papel) (eq ?c piedra)) "
            "             (and (eq ?j tijera) (eq ?c papel)))) "
            "  => "
            "  (assert (resultado \"¡Ganaste!\")))",
            
            "(defrule computadora_gana "
            "  (jugador ?j) "
            "  (computadora ?c) "
            "  (test (or (and (eq ?c piedra) (eq ?j tijera)) "
            "             (and (eq ?c papel) (eq ?j piedra)) "
            "             (and (eq ?c tijera) (eq ?j papel)))) "
            "  => "
            "  (assert (resultado \"¡Perdiste! La computadora gana\")))",
            
            "(defrule empate "
            "  (jugador ?j) "
            "  (computadora ?c) "
            "  (test (eq ?j ?c)) "
            "  => "
            "  (assert (resultado \"¡Empate!\")))"
        ]
        
        # Cargar las reglas en el entorno
        self.cargar_reglas()
    
    def cargar_reglas(self):
        """Carga las reglas en el entorno CLIPS"""
        for regla in self.reglas:
            self.sistemaExperto.build(regla)
    
    def jugar(self, jugador):
        computadora = random.choice(self.opciones)
        
        # Reiniciar el entorno y volver a cargar las reglas
        self.sistemaExperto.reset()
        self.cargar_reglas()
        
        # Añadir nuevos hechos
        self.sistemaExperto.assert_string(f"(jugador {jugador})")
        self.sistemaExperto.assert_string(f"(computadora {computadora})")
        
        # Obtener activaciones antes de ejecutar
        activaciones = list(self.sistemaExperto.activations())
        
        # Ejecutar motor de inferencia
        self.sistemaExperto.run()
        
        # Obtener resultado
        resultado = ""
        for fact in self.sistemaExperto.facts():
            if "resultado" in str(fact):
                resultado = str(fact).split('"')[1]
                break
        
        # Actualizar contadores
        if "Ganaste" in resultado:
            self.victorias_jugador += 1
        elif "Perdiste" in resultado:
            self.victorias_computadora += 1
        else:
            self.empates += 1
        
        # Agregar al historial
        self.historial.append((jugador, computadora, resultado, activaciones))
        
        return jugador, computadora, resultado, activaciones
    
    def reiniciar_contadores(self):
        self.victorias_jugador = 0
        self.victorias_computadora = 0
        self.empates = 0
        self.historial.clear()

class PiedraPapelTijeraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Piedra, Papel o Tijera con CLIPS")
        self.root.geometry("800x750")
        self.root.resizable(True, True)
        
        self.juego = JuegoPPT()
        
        # Configurar estilo
        self.style = ttk.Style()
        self.style.configure("TButton", font=("Helvetica", 12))
        self.style.configure("TLabel", font=("Helvetica", 12))
        self.style.configure("Title.TLabel", font=("Helvetica", 18, "bold"))
        self.style.configure("Score.TLabel", font=("Helvetica", 14, "bold"))
        self.style.configure("Game.TButton", font=("Helvetica", 14))
        self.style.configure("Stats.TLabel", font=("Helvetica", 12))
        
        # Crear notebook para pestañas
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Crear pestañas
        self.juego_frame = ttk.Frame(self.notebook)
        self.historial_frame = ttk.Frame(self.notebook)
        self.estadisticas_frame = ttk.Frame(self.notebook)
        
        self.notebook.add(self.juego_frame, text="Juego")
        self.notebook.add(self.historial_frame, text="Historial")
        self.notebook.add(self.estadisticas_frame, text="Estadísticas")
        
        # Crear widgets en cada pestaña
        self.create_juego_widgets()
        self.create_historial_widgets()
        self.create_estadisticas_widgets()
    
    def create_juego_widgets(self):
        # Título
        title_label = ttk.Label(self.juego_frame, text="PIEDRA, PAPEL O TIJERA", style="Title.TLabel")
        title_label.pack(pady=10)
        
        # Frame para marcador
        score_frame = ttk.Frame(self.juego_frame)
        score_frame.pack(pady=5)
        
        # Marcador
        ttk.Label(score_frame, text="Victorias: ").grid(row=0, column=0)
        self.jugador_score_label = ttk.Label(score_frame, text="0", style="Score.TLabel", foreground="green")
        self.jugador_score_label.grid(row=0, column=1, padx=5)
        
        ttk.Label(score_frame, text="Empates: ").grid(row=0, column=2, padx=(20,0))
        self.empate_score_label = ttk.Label(score_frame, text="0", style="Score.TLabel", foreground="blue")
        self.empate_score_label.grid(row=0, column=3, padx=5)
        
        ttk.Label(score_frame, text="Computadora: ").grid(row=0, column=4, padx=(20,0))
        self.computadora_score_label = ttk.Label(score_frame, text="0", style="Score.TLabel", foreground="red")
        self.computadora_score_label.grid(row=0, column=5, padx=5)
        
        # Frame para elecciones
        choices_frame = ttk.Frame(self.juego_frame)
        choices_frame.pack(pady=20)
        
        # Elección del jugador
        jugador_frame = ttk.LabelFrame(choices_frame, text="Tu Elección", padding=10)
        jugador_frame.grid(row=0, column=0, padx=20, pady=10)
        
        self.jugador_label = ttk.Label(jugador_frame, text="❓", font=("Helvetica", 48))
        self.jugador_label.pack(pady=10)
        
        # VS
        vs_label = ttk.Label(choices_frame, text="VS", font=("Helvetica", 16, "bold"))
        vs_label.grid(row=0, column=1, padx=20)
        
        # Elección de la computadora
        computadora_frame = ttk.LabelFrame(choices_frame, text="Computadora", padding=10)
        computadora_frame.grid(row=0, column=2, padx=20, pady=10)
        
        self.computadora_label = ttk.Label(computadora_frame, text="❓", font=("Helvetica", 48))
        self.computadora_label.pack(pady=10)
        
        # Frame para botones de selección
        buttons_frame = ttk.Frame(self.juego_frame)
        buttons_frame.pack(pady=20)
        
        # Botones de selección con emojis
        button_style = {"style": "Game.TButton", "width": 12}
        ttk.Button(buttons_frame, text="🪨 Piedra", 
                  command=lambda: self.jugar("piedra"), **button_style).grid(row=0, column=0, padx=10)
        ttk.Button(buttons_frame, text="📄 Papel", 
                  command=lambda: self.jugar("papel"), **button_style).grid(row=0, column=1, padx=10)
        ttk.Button(buttons_frame, text="✂️ Tijera", 
                  command=lambda: self.jugar("tijera"), **button_style).grid(row=0, column=2, padx=10)
        
        # Resultado
        resultado_frame = ttk.LabelFrame(self.juego_frame, text="Resultado", padding=10)
        resultado_frame.pack(pady=20, padx=20, fill="x")
        
        self.resultado_label = ttk.Label(resultado_frame, text="Haz tu elección", 
                                        font=("Helvetica", 14))
        self.resultado_label.pack(pady=10)
        
        # Frame para botones de control
        control_frame = ttk.Frame(self.juego_frame)
        control_frame.pack(pady=10)
        
        ttk.Button(control_frame, text="Nuevo Juego", 
                  command=self.nuevo_juego).grid(row=0, column=0, padx=10)
        ttk.Button(control_frame, text="Reiniciar Contador", 
                  command=self.reiniciar_contador).grid(row=0, column=1, padx=10)
        ttk.Button(control_frame, text="Salir", 
                  command=self.root.destroy).grid(row=0, column=2, padx=10)
        
        # Frame para información del sistema experto
        info_frame = ttk.LabelFrame(self.juego_frame, text="Información del Sistema Experto", padding=10)
        info_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Text widget para mostrar información
        self.info_text = tk.Text(info_frame, height=15, wrap=tk.WORD, font=("Courier", 10))
        self.info_text.pack(pady=5, padx=5, fill="both", expand=True)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.info_text)
        scrollbar.pack(side="right", fill="y")
        self.info_text.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.info_text.yview)
        
        # Mostrar reglas iniciales
        self.mostrar_reglas()
    
    def create_historial_widgets(self):
        # Título
        title_label = ttk.Label(self.historial_frame, text="Historial de Jugadas", style="Title.TLabel")
        title_label.pack(pady=10)
        
        # Treeview para el historial
        columns = ("Jugador", "Computadora", "Resultado", "Regla Aplicada")
        self.historial_tree = ttk.Treeview(self.historial_frame, columns=columns, show="headings", height=15)
        
        # Definir encabezados
        self.historial_tree.heading("Jugador", text="Jugador")
        self.historial_tree.heading("Computadora", text="Computadora")
        self.historial_tree.heading("Resultado", text="Resultado")
        self.historial_tree.heading("Regla Aplicada", text="Regla Aplicada")
        
        # Configurar columnas
        self.historial_tree.column("Jugador", width=120, anchor="center")
        self.historial_tree.column("Computadora", width=120, anchor="center")
        self.historial_tree.column("Resultado", width=150, anchor="center")
        self.historial_tree.column("Regla Aplicada", width=200, anchor="center")
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(self.historial_frame, orient="vertical", command=self.historial_tree.yview)
        self.historial_tree.configure(yscrollcommand=scrollbar.set)
        
        # Empaquetar
        self.historial_tree.pack(side="left", fill="both", expand=True, padx=(10,0), pady=10)
        scrollbar.pack(side="right", fill="y", pady=10, padx=(0,10))
    
    def create_estadisticas_widgets(self):
        # Título
        title_label = ttk.Label(self.estadisticas_frame, text="Estadísticas", style="Title.TLabel")
        title_label.pack(pady=10)
        
        # Frame para estadísticas
        stats_frame = ttk.Frame(self.estadisticas_frame)
        stats_frame.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Etiquetas para estadísticas
        self.total_jugadas_label = ttk.Label(stats_frame, text="Total de jugadas: 0", style="Stats.TLabel")
        self.total_jugadas_label.pack(pady=5)
        
        self.porcentaje_victorias_label = ttk.Label(stats_frame, text="Porcentaje de victorias: 0%", style="Stats.TLabel")
        self.porcentaje_victorias_label.pack(pady=5)
        
        self.porcentaje_empates_label = ttk.Label(stats_frame, text="Porcentaje de empates: 0%", style="Stats.TLabel")
        self.porcentaje_empates_label.pack(pady=5)
        
        self.porcentaje_derrotas_label = ttk.Label(stats_frame, text="Porcentaje de derrotas: 0%", style="Stats.TLabel")
        self.porcentaje_derrotas_label.pack(pady=5)
        
        # Botón para actualizar estadísticas
        ttk.Button(stats_frame, text="Actualizar Estadísticas", command=self.actualizar_estadisticas).pack(pady=10)
    
    def mostrar_reglas(self):
        """Muestra las reglas del sistema experto en el área de información"""
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, "REGLAS DEL SISTEMA EXPERTO CLIPS:\n\n")
        
        for i, regla in enumerate(self.juego.reglas, 1):
            self.info_text.insert(tk.END, f"Regla {i}:\n")
            # Formatear la regla para mejor legibilidad
            regla_formateada = regla.replace("(defrule ", "").replace(" => ", "\n  => ")
            self.info_text.insert(tk.END, f"  {regla_formateada}\n\n")
    
    def jugar(self, jugador):
        """Ejecuta una jugada del juego"""
        # Generar elección aleatoria de la computadora
        jugador, computadora, resultado, activaciones = self.juego.jugar(jugador)
        
        # Actualizar interfaz con elecciones
        self.jugador_label.config(text=self.juego.emojis[jugador])
        self.computadora_label.config(text=self.juego.emojis[computadora])
        
        # Mostrar información del sistema experto
        self.mostrar_info_experto(activaciones)
        
        # Mostrar resultado
        self.resultado_label.config(text=resultado)
        
        # Cambiar color según resultado
        if "Ganaste" in resultado:
            self.resultado_label.config(foreground="green")
        elif "Perdiste" in resultado:
            self.resultado_label.config(foreground="red")
        else:
            self.resultado_label.config(foreground="blue")
        
        # Actualizar marcador
        self.actualizar_marcador()
        
        # Actualizar historial
        self.actualizar_historial()
        
        # Actualizar estadísticas (si la pestaña está activa)
        if self.notebook.index(self.notebook.select()) == 2:  # Estadísticas
            self.actualizar_estadisticas()
    
    def actualizar_marcador(self):
        """Actualiza el marcador en la interfaz"""
        self.jugador_score_label.config(text=str(self.juego.victorias_jugador))
        self.empate_score_label.config(text=str(self.juego.empates))
        self.computadora_score_label.config(text=str(self.juego.victorias_computadora))
    
    def actualizar_historial(self):
        """Actualiza el Treeview del historial"""
        # Limpiar el treeview
        for item in self.historial_tree.get_children():
            self.historial_tree.delete(item)
        
        # Insertar las jugadas del historial (en orden inverso para mostrar la última primero)
        for jugada in reversed(self.juego.historial):
            jugador, computadora, resultado, activaciones = jugada
            # Convertir a emoji
            jugador_emoji = self.juego.emojis[jugador]
            computadora_emoji = self.juego.emojis[computadora]
            
            # Obtener nombre de la regla aplicada
            regla_aplicada = "Ninguna"
            if activaciones:
                for activation in activaciones:
                    if "jugador_gana" in str(activation):
                        regla_aplicada = "jugador_gana"
                        break
                    elif "computadora_gana" in str(activation):
                        regla_aplicada = "computadora_gana"
                        break
                    elif "empate" in str(activation):
                        regla_aplicada = "empate"
                        break
            
            self.historial_tree.insert("", 0, values=(
                f"{jugador_emoji} {jugador}", 
                f"{computadora_emoji} {computadora}", 
                resultado,
                regla_aplicada
            ))
    
    def actualizar_estadisticas(self):
        """Actualiza las etiquetas de estadísticas"""
        total = self.juego.victorias_jugador + self.juego.victorias_computadora + self.juego.empates
        if total == 0:
            porcentaje_victorias = 0
            porcentaje_empates = 0
            porcentaje_derrotas = 0
        else:
            porcentaje_victorias = (self.juego.victorias_jugador / total) * 100
            porcentaje_empates = (self.juego.empates / total) * 100
            porcentaje_derrotas = (self.juego.victorias_computadora / total) * 100
        
        self.total_jugadas_label.config(text=f"Total de jugadas: {total}")
        self.porcentaje_victorias_label.config(text=f"Porcentaje de victorias: {porcentaje_victorias:.1f}%")
        self.porcentaje_empates_label.config(text=f"Porcentaje de empates: {porcentaje_empates:.1f}%")
        self.porcentaje_derrotas_label.config(text=f"Porcentaje de derrotas: {porcentaje_derrotas:.1f}%")
    
    def mostrar_info_experto(self, activaciones):
        """Muestra información detallada del sistema experto"""
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, "INFORMACIÓN DEL SISTEMA EXPERTO:\n\n")
        
        # Mostrar hechos
        self.info_text.insert(tk.END, "Hechos iniciales:\n")
        for fact in self.juego.sistemaExperto.facts():
            if "jugador" in str(fact) or "computadora" in str(fact):
                self.info_text.insert(tk.END, f"  {fact}\n")
        
        # Mostrar activaciones
        self.info_text.insert(tk.END, "\nActivaciones (reglas aplicables):\n")
        if activaciones:
            for activation in activaciones:
                self.info_text.insert(tk.END, f"  {activation}\n")
        else:
            self.info_text.insert(tk.END, "  No hay activaciones\n")
        
        # Mostrar hechos después de ejecutar
        self.info_text.insert(tk.END, "\nHechos después de ejecutar:\n")
        for fact in self.juego.sistemaExperto.facts():
            if "resultado" in str(fact):
                self.info_text.insert(tk.END, f"  {fact}\n")
    
    def nuevo_juego(self):
        """Reinicia el juego"""
        self.jugador_label.config(text="❓")
        self.computadora_label.config(text="❓")
        self.resultado_label.config(text="Haz tu elección", foreground="black")
        self.info_text.delete(1.0, tk.END)
        self.mostrar_reglas()
    
    def reiniciar_contador(self):
        """Reinicia los contadores de victorias"""
        self.juego.reiniciar_contadores()
        self.actualizar_marcador()
        self.actualizar_historial()
        self.actualizar_estadisticas()
        messagebox.showinfo("Contador Reiniciado", "Los contadores se han reiniciado.")

if __name__ == "__main__":
    root = tk.Tk()
    app = PiedraPapelTijeraApp(root)
    root.mainloop()
