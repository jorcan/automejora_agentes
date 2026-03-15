import os
import sys
import threading
import subprocess
import customtkinter as ctk

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class KiloApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Kilo - Framework de Automejora de Agentes")
        self.geometry("950x650")
        self.minsize(800, 500)

        # --- Grid Layout ---
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(5, weight=1)

        self.logo_label = ctk.CTkLabel(self.sidebar, text="KILO APP", font=ctk.CTkFont(size=24, weight="bold"))
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.btn_home = ctk.CTkButton(self.sidebar, text="🏠 Inicio / Tutorial", command=self.show_home)
        self.btn_home.grid(row=1, column=0, padx=20, pady=10)

        self.btn_config = ctk.CTkButton(self.sidebar, text="🔑 Configuración", command=self.show_config)
        self.btn_config.grid(row=2, column=0, padx=20, pady=10)

        self.btn_chat = ctk.CTkButton(self.sidebar, text="💬 Chatbot", command=self.show_chat)
        self.btn_chat.grid(row=3, column=0, padx=20, pady=10)

        self.btn_opt = ctk.CTkButton(self.sidebar, text="⚙️ Optimizador", command=self.show_opt)
        self.btn_opt.grid(row=4, column=0, padx=20, pady=10)

        # --- Main Content Frames ---
        self.frame_home = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_config = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_chat = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_opt = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")

        self.setup_home()
        self.setup_config()
        self.setup_chat()
        self.setup_opt()

        # Iniciar en Home
        self.show_home()

    def hide_all(self):
        self.frame_home.grid_forget()
        self.frame_config.grid_forget()
        self.frame_chat.grid_forget()
        self.frame_opt.grid_forget()

    def show_home(self):
        self.hide_all()
        self.frame_home.grid(row=0, column=1, sticky="nsew")

    def show_config(self):
        self.hide_all()
        self.frame_config.grid(row=0, column=1, sticky="nsew")

    def show_chat(self):
        self.hide_all()
        self.frame_chat.grid(row=0, column=1, sticky="nsew")

    def show_opt(self):
        self.hide_all()
        self.frame_opt.grid(row=0, column=1, sticky="nsew")

    # --- SETUP VISTAS ---
    def setup_home(self):
        self.frame_home.grid_rowconfigure(1, weight=1)
        self.frame_home.grid_columnconfigure(0, weight=1)
        
        lbl = ctk.CTkLabel(self.frame_home, text="Bienvenido a Kilo", font=ctk.CTkFont(size=28, weight="bold"))
        lbl.grid(row=0, column=0, padx=20, pady=(20,10), sticky="w")
        
        self.docs_box = ctk.CTkTextbox(self.frame_home, wrap="word", font=ctk.CTkFont(size=14))
        self.docs_box.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        try:
            with open("DOCUMENTACION_SKILLS.md", "r", encoding="utf-8") as f:
                docs = f.read()
        except Exception:
            docs = "No se encontró DOCUMENTACION_SKILLS.md"
        
        instrucciones = (
            "🚀 GUÍA DE INICIO RÁPIDO PARA HUMANOS\n\n"
            "1. Ve a la pestaña '🔑 Configuración' y pega tu clave de API de OpenAI.\n"
            "2. Ve a la pestaña '💬 Chatbot' para pedirle tareas a tus agentes. El sistema elegirá "
            "automáticamente el mejor agente para tu petición.\n"
            "3. Ve a la pestaña '⚙️ Optimizador' si quieres que los agentes mejoren sus "
            "habilidades por sí solos mientras duermes.\n\n"
            + "="*60 + "\n\n" + docs
        )

        self.docs_box.insert("0.0", instrucciones)
        self.docs_box.configure(state="disabled")

    def setup_config(self):
        lbl = ctk.CTkLabel(self.frame_config, text="Configuración del Entorno", font=ctk.CTkFont(size=28, weight="bold"))
        lbl.pack(padx=20, pady=(20,10), anchor="w")

        info_text = (
            "Para que los agentes sean inteligentes, necesitan conectarse a un modelo de lenguaje.\n\n"
            "Introduce tu clave de API (ej. OpenAI). Si la dejas en blanco, la aplicación "
            "funcionará en 'Modo Simulado' (Mock) generando respuestas falsas para que puedas "
            "probar la interfaz sin gastar dinero."
        )
        lbl_info = ctk.CTkLabel(self.frame_config, text=info_text, justify="left", font=ctk.CTkFont(size=14))
        lbl_info.pack(padx=20, pady=20, anchor="w")

        ctk.CTkLabel(self.frame_config, text="OPENAI_API_KEY:").pack(padx=20, pady=(10,0), anchor="w")
        self.api_entry = ctk.CTkEntry(self.frame_config, placeholder_text="sk-...", width=450, show="*")
        self.api_entry.pack(padx=20, pady=(5,20), anchor="w")
        
        current_key = os.environ.get("OPENAI_API_KEY", "")
        if current_key:
            self.api_entry.insert(0, current_key)

        btn_save = ctk.CTkButton(self.frame_config, text="Guardar Configuración", width=200, command=self.save_config)
        btn_save.pack(padx=20, pady=10, anchor="w")
        
        self.config_msg = ctk.CTkLabel(self.frame_config, text="", text_color="green", font=ctk.CTkFont(weight="bold"))
        self.config_msg.pack(padx=20, pady=10, anchor="w")

    def save_config(self):
        key = self.api_entry.get().strip()
        os.environ["OPENAI_API_KEY"] = key
        self.config_msg.configure(text="✅ ¡API Key guardada en memoria para esta sesión!")

    def setup_chat(self):
        self.frame_chat.grid_rowconfigure(1, weight=1)
        self.frame_chat.grid_columnconfigure(0, weight=1)

        lbl = ctk.CTkLabel(self.frame_chat, text="Chat con Agentes", font=ctk.CTkFont(size=28, weight="bold"))
        lbl.grid(row=0, column=0, padx=20, pady=(20,10), sticky="w")

        self.chat_history = ctk.CTkTextbox(self.frame_chat, wrap="word", font=ctk.CTkFont(size=14))
        self.chat_history.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.chat_history.insert("0.0", "🤖 Sistema: ¡Hola! Escribe lo que necesitas. Yo me encargaré de enrutar tu petición al agente especialista más adecuado.\n\n")
        self.chat_history.configure(state="disabled")

        input_frame = ctk.CTkFrame(self.frame_chat, fg_color="transparent")
        input_frame.grid(row=2, column=0, padx=20, pady=(0,20), sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)

        self.chat_entry = ctk.CTkEntry(input_frame, placeholder_text="Ej: Redacta un post para LinkedIn sobre IA...", height=40)
        self.chat_entry.grid(row=0, column=0, padx=(0,10), sticky="ew")
        self.chat_entry.bind("<Return>", lambda e: self.send_chat())

        self.chat_btn = ctk.CTkButton(input_frame, text="Enviar", width=100, height=40, command=self.send_chat)
        self.chat_btn.grid(row=0, column=1)

    def send_chat(self):
        prompt = self.chat_entry.get().strip()
        if not prompt: return
        
        self.chat_entry.delete(0, "end")
        self._append_chat(f"👤 Tú:\n{prompt}\n")
        
        self.chat_btn.configure(state="disabled", text="Pensando...")
        threading.Thread(target=self._run_ask_script, args=(prompt,), daemon=True).start()

    def _run_ask_script(self, prompt):
        try:
            env = os.environ.copy()
            # Run the ask.py script
            result = subprocess.run(["python3", "ask.py", prompt], capture_output=True, text=True, env=env)
            
            output = result.stdout.strip()
            if result.stderr:
                output += "\nError: " + result.stderr
                
            self.after(0, self._append_chat, f"🤖 Kilo:\n{output}\n{'-'*50}\n")
        except Exception as e:
            self.after(0, self._append_chat, f"❌ Error del sistema:\n{str(e)}\n{'-'*50}\n")
        finally:
            self.after(0, lambda: self.chat_btn.configure(state="normal", text="Enviar"))

    def _append_chat(self, text):
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", text + "\n")
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")

    def setup_opt(self):
        self.frame_opt.grid_rowconfigure(5, weight=1)
        self.frame_opt.grid_columnconfigure(1, weight=1)

        lbl = ctk.CTkLabel(self.frame_opt, text="Optimizador y Laboratorio", font=ctk.CTkFont(size=28, weight="bold"))
        lbl.grid(row=0, column=0, columnspan=2, padx=20, pady=(20,5), sticky="w")

        info = ctk.CTkLabel(self.frame_opt, text="Automatiza el auto-entrenamiento de los agentes. Selecciona las skills y el horario.", justify="left")
        info.grid(row=1, column=0, columnspan=2, padx=20, pady=0, sticky="w")

        # Controles
        controls = ctk.CTkFrame(self.frame_opt)
        controls.grid(row=2, column=0, columnspan=2, padx=20, pady=15, sticky="ew")

        ctk.CTkLabel(controls, text="Habilidades a entrenar:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        self.opt_skills = ctk.CTkEntry(controls, placeholder_text="ej: linkedin_bot, docx (o deja 'todos')", width=250)
        self.opt_skills.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        self.opt_skills.insert(0, "todos")

        ctk.CTkLabel(controls, text="Hora Inicio (opcional):").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        self.opt_start = ctk.CTkEntry(controls, placeholder_text="Ej: 02:00", width=100)
        self.opt_start.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(controls, text="Hora Fin (opcional):").grid(row=1, column=2, padx=10, pady=10, sticky="w")
        self.opt_end = ctk.CTkEntry(controls, placeholder_text="Ej: 06:00", width=100)
        self.opt_end.grid(row=1, column=3, padx=10, pady=10, sticky="w")

        self.opt_btn = ctk.CTkButton(self.frame_opt, text="▶ Iniciar Entrenamiento Automático", font=ctk.CTkFont(weight="bold"), height=40, command=self.toggle_opt)
        self.opt_btn.grid(row=3, column=0, columnspan=2, padx=20, pady=5, sticky="ew")

        ctk.CTkLabel(self.frame_opt, text="Consola de Entrenamiento:").grid(row=4, column=0, padx=20, pady=(15,0), sticky="w")
        self.opt_log = ctk.CTkTextbox(self.frame_opt, wrap="word", font=ctk.CTkFont(family="monospace", size=12))
        self.opt_log.grid(row=5, column=0, columnspan=2, padx=20, pady=(5,20), sticky="nsew")
        
        self.opt_process = None

    def toggle_opt(self):
        if self.opt_process is None:
            # Iniciar
            skills = self.opt_skills.get().strip() or "todos"
            start = self.opt_start.get().strip()
            end = self.opt_end.get().strip()
            
            cmd = ["python3", "-u", "optimizer.py", "--skills", skills]
            if start: cmd.extend(["--start", start])
            if end: cmd.extend(["--end", end])
            
            self.opt_log.delete("0.0", "end")
            self.opt_log.insert("end", f"🚀 Iniciando proceso: {' '.join(cmd)}\n")
            self.opt_log.insert("end", "-"*50 + "\n")
            self.opt_btn.configure(text="⏹ Detener Entrenamiento", fg_color="#C62828", hover_color="#B71C1C")
            
            env = os.environ.copy()
            try:
                self.opt_process = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, env=env)
                threading.Thread(target=self._read_opt_log, daemon=True).start()
            except Exception as e:
                self.opt_log.insert("end", f"\nError al iniciar: {str(e)}\n")
                self._reset_opt_btn()
        else:
            # Detener
            self.opt_process.terminate()
            self.opt_process = None
            self.opt_btn.configure(text="▶ Iniciar Entrenamiento Automático", fg_color=["#3a7ebf", "#1f538d"])
            self.opt_log.insert("end", "\n[⏹ Entrenamiento detenido por el usuario]\n")

    def _read_opt_log(self):
        if not self.opt_process: return
        for line in iter(self.opt_process.stdout.readline, ''):
            self.after(0, self._append_opt_log, line)
        
        if self.opt_process:
            self.opt_process.stdout.close()
            self.after(0, self._reset_opt_btn)

    def _append_opt_log(self, text):
        self.opt_log.insert("end", text)
        self.opt_log.see("end")
        
    def _reset_opt_btn(self):
        self.opt_process = None
        self.opt_btn.configure(text="▶ Iniciar Entrenamiento Automático", fg_color=["#3a7ebf", "#1f538d"], hover_color=["#325882", "#14375e"])

if __name__ == "__main__":
    app = KiloApp()
    app.mainloop()
