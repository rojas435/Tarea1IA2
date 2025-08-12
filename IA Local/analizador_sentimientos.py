import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import requests
from datetime import datetime
import json

class AnalizadorSentimientos:
    def __init__(self, root):
        self.root = root
        self.root.title("🎭 Analizador de Sentimientos con IA Local")
        self.root.geometry("800x600")
        self.root.configure(bg='#f0f0f0')
        
        # Historial de análisis
        self.historial = []
        
        self.crear_interfaz()
    
    def crear_interfaz(self):
        # Título principal
        title_frame = tk.Frame(self.root, bg='#f0f0f0')
        title_frame.pack(pady=10)
        
        title_label = tk.Label(
            title_frame, 
            text="🎭 Analizador de Sentimientos", 
            font=('Arial', 18, 'bold'),
            bg='#f0f0f0',
            fg='#2c3e50'
        )
        title_label.pack()
        
        subtitle_label = tk.Label(
            title_frame,
            text="Analiza si una reseña es positiva, negativa o neutral usando IA local",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        subtitle_label.pack()
        
        # Frame principal
        main_frame = tk.Frame(self.root, bg='#f0f0f0')
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Área de entrada de texto
        input_frame = tk.LabelFrame(main_frame, text="📝 Escribe o pega la reseña a analizar", font=('Arial', 12, 'bold'))
        input_frame.pack(fill='both', expand=True, pady=(0, 10))
        
        self.text_area = scrolledtext.ScrolledText(
            input_frame,
            height=8,
            wrap=tk.WORD,
            font=('Arial', 11),
            bg='white',
            fg='#2c3e50'
        )
        self.text_area.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Botón de análisis
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(pady=10)
        
        self.analizar_btn = tk.Button(
            button_frame,
            text="🔍 Analizar Sentimiento",
            command=self.analizar_sentimiento,
            font=('Arial', 12, 'bold'),
            bg='#3498db',
            fg='white',
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.analizar_btn.pack(side='left', padx=5)
        
        self.limpiar_btn = tk.Button(
            button_frame,
            text="🗑️ Limpiar",
            command=self.limpiar_texto,
            font=('Arial', 12),
            bg='#95a5a6',
            fg='white',
            relief='flat',
            padx=20,
            pady=10,
            cursor='hand2'
        )
        self.limpiar_btn.pack(side='left', padx=5)
        
        # Área de resultados
        result_frame = tk.LabelFrame(main_frame, text="📊 Resultado del Análisis", font=('Arial', 12, 'bold'))
        result_frame.pack(fill='x', pady=(10, 0))
        
        self.resultado_text = tk.Text(
            result_frame,
            height=6,
            wrap=tk.WORD,
            font=('Arial', 11),
            bg='#ecf0f1',
            fg='#2c3e50',
            state='disabled'
        )
        self.resultado_text.pack(fill='x', padx=10, pady=10)
        
        # Frame para estadísticas
        stats_frame = tk.Frame(main_frame, bg='#f0f0f0')
        stats_frame.pack(fill='x', pady=5)
        
        self.stats_label = tk.Label(
            stats_frame,
            text="📈 Análisis realizados: 0 | Positivos: 0 | Negativos: 0 | Neutrales: 0",
            font=('Arial', 10),
            bg='#f0f0f0',
            fg='#7f8c8d'
        )
        self.stats_label.pack()
        
        # Agregar ejemplos de reseñas
        self.agregar_ejemplos()
    
    def agregar_ejemplos(self):
        examples_frame = tk.LabelFrame(self.root, text="💡 Ejemplos de reseñas para probar", font=('Arial', 10, 'bold'))
        examples_frame.pack(fill='x', padx=20, pady=(0, 10))
        
        ejemplos = [
            "¡Excelente producto! Muy recomendado, superó mis expectativas.",
            "Terrible servicio, nunca llegó mi pedido y la atención al cliente es pésima.",
            "El producto está bien, nada extraordinario pero cumple su función."
        ]
        
        for i, ejemplo in enumerate(ejemplos):
            btn = tk.Button(
                examples_frame,
                text=f"Ejemplo {i+1}",
                command=lambda e=ejemplo: self.cargar_ejemplo(e),
                font=('Arial', 9),
                bg='#e74c3c' if i == 1 else '#27ae60' if i == 0 else '#f39c12',
                fg='white',
                relief='flat',
                cursor='hand2'
            )
            btn.pack(side='left', padx=5, pady=5)
    
    def cargar_ejemplo(self, ejemplo):
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(1.0, ejemplo)
    
    def preguntar_a_ollama(self, mensaje, modelo="deepseek-r1:8b"):
        try:
            url = "http://localhost:11434/api/generate"
            payload = {
                "model": modelo,
                "prompt": mensaje,
                "stream": False
            }
            
            response = requests.post(url, json=payload, timeout=30000)
            
            if response.status_code == 200:
                return response.json()["response"]
            else:
                raise Exception(f"Error del servidor: {response.status_code}")
                
        except requests.exceptions.ConnectionError:
            raise Exception("No se pudo conectar con Ollama. ¿Está ejecutándose?")
        except requests.exceptions.Timeout:
            raise Exception("Tiempo de espera agotado. El modelo tardó demasiado en responder.")
        except Exception as e:
            raise Exception(f"Error inesperado: {str(e)}")
    
    def analizar_sentimiento(self):
        texto = self.text_area.get(1.0, tk.END).strip()
        
        if not texto:
            messagebox.showwarning("Advertencia", "Por favor, escribe una reseña para analizar.")
            return
        
        # Deshabilitar botón durante el análisis
        self.analizar_btn.config(state='disabled', text="🔄 Analizando...")
        self.root.update()
        
        try:
            # Prompt específico para análisis de sentimientos
            prompt = f"""
Analiza el sentimiento de la siguiente reseña o comentario y clasifícalo ÚNICAMENTE como:
- POSITIVO: si expresa satisfacción, felicidad, recomendación o experiencias buenas
- NEGATIVO: si expresa insatisfacción, enojo, frustración o experiencias malas  
- NEUTRAL: si es objetivo, sin emociones claras o mixto

Reseña a analizar: "{texto}"

Responde SOLO con:
1. La clasificación (POSITIVO, NEGATIVO o NEUTRAL)
2. Una breve explicación (máximo 2 líneas)
3. Una puntuación de confianza del 1-10

Formato de respuesta:
SENTIMIENTO: [clasificación]
EXPLICACIÓN: [breve explicación]
CONFIANZA: [puntuación]/10
"""
            
            respuesta = self.preguntar_a_ollama(prompt)
            
            # Procesar respuesta
            sentimiento = self.extraer_sentimiento(respuesta)
            
            # Mostrar resultado
            self.mostrar_resultado(texto, respuesta, sentimiento)
            
            # Actualizar estadísticas
            self.actualizar_estadisticas(sentimiento)
            
        except Exception as e:
            messagebox.showerror("Error", f"Error al analizar: {str(e)}")
        
        finally:
            # Rehabilitar botón
            self.analizar_btn.config(state='normal', text="🔍 Analizar Sentimiento")
    
    def extraer_sentimiento(self, respuesta):
        respuesta_upper = respuesta.upper()
        if "POSITIVO" in respuesta_upper:
            return "POSITIVO"
        elif "NEGATIVO" in respuesta_upper:
            return "NEGATIVO"
        else:
            return "NEUTRAL"
    
    def mostrar_resultado(self, texto_original, respuesta_ia, sentimiento):
        self.resultado_text.config(state='normal')
        self.resultado_text.delete(1.0, tk.END)
        
        # Color según sentimiento
        color_map = {
            "POSITIVO": "#27ae60",
            "NEGATIVO": "#e74c3c", 
            "NEUTRAL": "#f39c12"
        }
        
        emoji_map = {
            "POSITIVO": "😊",
            "NEGATIVO": "😞",
            "NEUTRAL": "😐"
        }
        
        resultado = f"{emoji_map[sentimiento]} SENTIMIENTO: {sentimiento}\n\n"
        resultado += f"📝 ANÁLISIS COMPLETO:\n{respuesta_ia}\n\n"
        resultado += f"🕒 Analizado el: {datetime.now().strftime('%d/%m/%Y %H:%M:%S')}"
        
        self.resultado_text.insert(1.0, resultado)
        self.resultado_text.config(state='disabled')
        
        # Guardar en historial
        self.historial.append({
            "texto": texto_original,
            "sentimiento": sentimiento,
            "respuesta": respuesta_ia,
            "timestamp": datetime.now()
        })
    
    def actualizar_estadisticas(self, sentimiento):
        total = len(self.historial)
        positivos = sum(1 for h in self.historial if h["sentimiento"] == "POSITIVO")
        negativos = sum(1 for h in self.historial if h["sentimiento"] == "NEGATIVO")
        neutrales = sum(1 for h in self.historial if h["sentimiento"] == "NEUTRAL")
        
        self.stats_label.config(
            text=f"📈 Análisis realizados: {total} | 😊 Positivos: {positivos} | 😞 Negativos: {negativos} | 😐 Neutrales: {neutrales}"
        )
    
    def limpiar_texto(self):
        self.text_area.delete(1.0, tk.END)
        self.resultado_text.config(state='normal')
        self.resultado_text.delete(1.0, tk.END)
        self.resultado_text.config(state='disabled')

def main():
    root = tk.Tk()
    app = AnalizadorSentimientos(root)
    root.mainloop()

if __name__ == "__main__":
    main()
