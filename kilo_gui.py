import os


def load_env():
    if os.path.exists(".env"):
        with open(".env", "r", encoding="utf-8") as f:
            for line in f:
                if "=" in line:
                    k, v = line.strip().split("=", 1)
                    if k and v:
                        os.environ[k] = v


load_env()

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
        self.geometry("1100x700")
        self.minsize(900, 550)

        # Estado global
        self.current_agent_name = None
        self.all_agents = []

        # --- Grid Layout ---
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)

        # --- Sidebar ---
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0)
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(6, weight=1)

        self.logo_label = ctk.CTkLabel(
            self.sidebar, text="KILO APP", font=ctk.CTkFont(size=24, weight="bold")
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.btn_home = ctk.CTkButton(
            self.sidebar, text="🏠 Inicio / Tutorial", command=self.show_home
        )
        self.btn_home.grid(row=1, column=0, padx=20, pady=10)

        self.btn_config = ctk.CTkButton(
            self.sidebar, text="🔑 Configuración", command=self.show_config
        )
        self.btn_config.grid(row=2, column=0, padx=20, pady=10)

        self.btn_chat = ctk.CTkButton(
            self.sidebar, text="💬 Chatbot", command=self.show_chat
        )
        self.btn_chat.grid(row=3, column=0, padx=20, pady=10)

        self.btn_agents = ctk.CTkButton(
            self.sidebar, text="🤖 Gestor de Agentes", command=self.show_agents
        )
        self.btn_agents.grid(row=4, column=0, padx=20, pady=10)

        self.btn_opt = ctk.CTkButton(
            self.sidebar, text="⚙️ Optimizador", command=self.show_opt
        )
        self.btn_opt.grid(row=5, column=0, padx=20, pady=10)

        # --- Main Content Frames ---
        self.frame_home = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_config = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_chat = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_agents = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.frame_opt = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")

        self.setup_home()
        self.setup_config()
        self.setup_chat()
        self.setup_agents()
        self.setup_opt()

        # Iniciar en Home
        self.show_home()

    def hide_all(self):
        self.frame_home.grid_forget()
        self.frame_config.grid_forget()
        self.frame_chat.grid_forget()
        self.frame_agents.grid_forget()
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

    def show_agents(self):
        self.hide_all()
        self.frame_agents.grid(row=0, column=1, sticky="nsew")
        self.refresh_agent_list()

    def show_opt(self):
        self.hide_all()
        self.frame_opt.grid(row=0, column=1, sticky="nsew")

    # --- SETUP VISTAS ---
    def setup_home(self):
        self.frame_home.grid_rowconfigure(1, weight=1)
        self.frame_home.grid_columnconfigure(0, weight=1)

        lbl = ctk.CTkLabel(
            self.frame_home,
            text="Bienvenido a Kilo",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        lbl.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        self.docs_box = ctk.CTkTextbox(
            self.frame_home, wrap="word", font=ctk.CTkFont(size=14)
        )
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
            "habilidades por sí solos mientras duermes.\n\n" + "=" * 60 + "\n\n" + docs
        )

        self.docs_box.insert("0.0", instrucciones)
        self.docs_box.configure(state="disabled")

    def setup_config(self):
        lbl = ctk.CTkLabel(
            self.frame_config,
            text="Configuración del Entorno",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        lbl.pack(padx=20, pady=(20, 10), anchor="w")

        info_text = (
            "Para que los agentes sean inteligentes, necesitan conectarse a un modelo de lenguaje.\n\n"
            "Introduce tu clave de API (ej. OpenAI). Si la dejas en blanco, la aplicación "
            "funcionará en 'Modo Simulado' (Mock) generando respuestas falsas para que puedas "
            "probar la interfaz sin gastar dinero."
        )
        lbl_info = ctk.CTkLabel(
            self.frame_config, text=info_text, justify="left", font=ctk.CTkFont(size=14)
        )
        lbl_info.pack(padx=20, pady=20, anchor="w")

        ctk.CTkLabel(self.frame_config, text="OPENAI_API_KEY:").pack(
            padx=20, pady=(10, 0), anchor="w"
        )
        self.api_entry = ctk.CTkEntry(
            self.frame_config, placeholder_text="sk-...", width=450, show="*"
        )
        self.api_entry.pack(padx=20, pady=(5, 20), anchor="w")

        current_key = os.environ.get("OPENAI_API_KEY", "")
        if current_key:
            self.api_entry.insert(0, current_key)

        btn_save = ctk.CTkButton(
            self.frame_config,
            text="Guardar Configuración",
            width=200,
            command=self.save_config,
        )
        btn_save.pack(padx=20, pady=10, anchor="w")

        self.config_msg = ctk.CTkLabel(
            self.frame_config,
            text="",
            text_color="green",
            font=ctk.CTkFont(weight="bold"),
        )
        self.config_msg.pack(padx=20, pady=10, anchor="w")

    def save_config(self):
        key = self.api_entry.get().strip()
        os.environ["OPENAI_API_KEY"] = key
        try:
            with open(".env", "w", encoding="utf-8") as f:
                f.write(f"OPENAI_API_KEY={key}\n")
            self.config_msg.configure(
                text="✅ ¡API Key guardada en .env para esta y futuras sesiones!"
            )
        except Exception as e:
            self.config_msg.configure(text=f"❌ Error al guardar en .env: {e}")

    def setup_chat(self):
        self.frame_chat.grid_rowconfigure(1, weight=1)
        self.frame_chat.grid_columnconfigure(0, weight=1)

        lbl = ctk.CTkLabel(
            self.frame_chat,
            text="Chat con Agentes",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        lbl.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        self.chat_history = ctk.CTkTextbox(
            self.frame_chat, wrap="word", font=ctk.CTkFont(size=14)
        )
        self.chat_history.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        self.chat_history.insert(
            "0.0",
            "🤖 Sistema: ¡Hola! Escribe lo que necesitas. Yo me encargaré de enrutar tu petición al agente especialista más adecuado.\n\n",
        )
        self.chat_history.configure(state="disabled")

        input_frame = ctk.CTkFrame(self.frame_chat, fg_color="transparent")
        input_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="ew")
        input_frame.grid_columnconfigure(0, weight=1)

        self.chat_entry = ctk.CTkEntry(
            input_frame,
            placeholder_text="Ej: Redacta un post para LinkedIn sobre IA...",
            height=40,
        )
        self.chat_entry.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        self.chat_entry.bind("<Return>", lambda e: self.send_chat())

        self.chat_btn = ctk.CTkButton(
            input_frame, text="Enviar", width=100, height=40, command=self.send_chat
        )
        self.chat_btn.grid(row=0, column=1)

    def send_chat(self):
        prompt = self.chat_entry.get().strip()
        if not prompt:
            return

        self.chat_entry.delete(0, "end")
        self._append_chat(f"👤 Tú:\n{prompt}\n")

        self.chat_btn.configure(state="disabled", text="Pensando...")
        threading.Thread(
            target=self._run_ask_script, args=(prompt,), daemon=True
        ).start()

    def _run_ask_script(self, prompt):
        try:
            env = os.environ.copy()
            result = subprocess.run(
                ["python3", "ask.py", prompt], capture_output=True, text=True, env=env
            )

            output = result.stdout.strip()
            if result.stderr:
                output += "\nError: " + result.stderr

            self.after(0, self._append_chat, f"🤖 Kilo:\n{output}\n{'-' * 50}\n")
        except Exception as e:
            self.after(
                0, self._append_chat, f"❌ Error del sistema:\n{str(e)}\n{'-' * 50}\n"
            )
        finally:
            self.after(
                0, lambda: self.chat_btn.configure(state="normal", text="Enviar")
            )

    def _append_chat(self, text):
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", text + "\n")
        self.chat_history.see("end")
        self.chat_history.configure(state="disabled")

    # --- AGENT MANAGER ---
    def setup_agents(self):
        self.frame_agents.grid_rowconfigure(1, weight=1)
        self.frame_agents.grid_columnconfigure(1, weight=1)

        lbl = ctk.CTkLabel(
            self.frame_agents,
            text="Gestor de Agentes",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        lbl.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="w")

        # Sidebar left (Searchable ListBox)
        self.sidebar_agents = ctk.CTkFrame(self.frame_agents, width=250)
        self.sidebar_agents.grid(row=1, column=0, padx=(20, 10), pady=10, sticky="nsew")
        self.sidebar_agents.grid_rowconfigure(1, weight=1)

        self.search_entry = ctk.CTkEntry(
            self.sidebar_agents, placeholder_text="🔍 Buscar agente..."
        )
        self.search_entry.grid(row=0, column=0, padx=10, pady=10, sticky="ew")
        self.search_entry.bind("<KeyRelease>", self.filter_agent_list)

        self.agent_list_frame = ctk.CTkScrollableFrame(self.sidebar_agents, width=230)
        self.agent_list_frame.grid(
            row=1, column=0, padx=10, pady=(0, 10), sticky="nsew"
        )

        # Right Content (Tabs & Actions)
        self.agent_content_frame = ctk.CTkFrame(
            self.frame_agents, fg_color="transparent"
        )
        self.agent_content_frame.grid(
            row=1, column=1, padx=(10, 20), pady=10, sticky="nsew"
        )
        self.agent_content_frame.grid_rowconfigure(0, weight=1)
        self.agent_content_frame.grid_columnconfigure(0, weight=1)

        # Tabs
        self.agent_tabs = ctk.CTkTabview(self.agent_content_frame)
        self.agent_tabs.grid(row=0, column=0, sticky="nsew")

        self.agent_tabs.add("Instrucciones (skill.md)")
        self.agent_tabs.add("Pruebas (evals.json)")
        self.agent_tabs.add("Historial (Git)")

        self.agent_tabs.tab("Instrucciones (skill.md)").grid_rowconfigure(0, weight=1)
        self.agent_tabs.tab("Instrucciones (skill.md)").grid_columnconfigure(
            0, weight=1
        )
        self.txt_skill = ctk.CTkTextbox(
            self.agent_tabs.tab("Instrucciones (skill.md)"),
            font=ctk.CTkFont(family="monospace", size=13),
        )
        self.txt_skill.grid(row=0, column=0, sticky="nsew")

        self.agent_tabs.tab("Pruebas (evals.json)").grid_rowconfigure(0, weight=1)
        self.agent_tabs.tab("Pruebas (evals.json)").grid_columnconfigure(0, weight=1)
        self.txt_evals = ctk.CTkTextbox(
            self.agent_tabs.tab("Pruebas (evals.json)"),
            font=ctk.CTkFont(family="monospace", size=13),
        )
        self.txt_evals.grid(row=0, column=0, sticky="nsew")

        self.agent_tabs.tab("Historial (Git)").grid_rowconfigure(0, weight=1)
        self.agent_tabs.tab("Historial (Git)").grid_columnconfigure(0, weight=1)
        self.txt_git = ctk.CTkTextbox(
            self.agent_tabs.tab("Historial (Git)"),
            font=ctk.CTkFont(family="monospace", size=13),
        )
        self.txt_git.grid(row=0, column=0, sticky="nsew")
        self.txt_git.configure(state="disabled")

        # Buttons bottom
        bottom_frame = ctk.CTkFrame(self.agent_content_frame, fg_color="transparent")
        bottom_frame.grid(row=1, column=0, pady=(10, 0), sticky="ew")

        self.btn_save_agent = ctk.CTkButton(
            bottom_frame, text="💾 Guardar Cambios", command=self.save_agent_manual
        )
        self.btn_save_agent.pack(side="left", padx=(0, 10))

        self.btn_export_cli = ctk.CTkButton(
            bottom_frame,
            text="📤 Exportar para CLI",
            command=self.export_agent_cli,
            fg_color="#27AE60",
            hover_color="#2ECC71",
        )
        self.btn_export_cli.pack(side="left", padx=(0, 10))

        self.btn_send_opt = ctk.CTkButton(
            bottom_frame,
            text="⚡ Enviar al Optimizador",
            command=self.send_agent_opt,
            fg_color="#E67E22",
            hover_color="#D35400",
        )
        self.btn_send_opt.pack(side="left", padx=(0, 10))

        self.agent_status_msg = ctk.CTkLabel(
            bottom_frame, text="", text_color="green", font=ctk.CTkFont(weight="bold")
        )
        self.agent_status_msg.pack(side="left", padx=10)

        self.agent_buttons = []

    def refresh_agent_list(self):
        skills_dir = "active_skills"
        if os.path.exists(skills_dir) and os.path.isdir(skills_dir):
            self.all_agents = sorted(
                [
                    d
                    for d in os.listdir(skills_dir)
                    if os.path.isdir(os.path.join(skills_dir, d))
                ]
            )
        else:
            self.all_agents = []

        self.render_agent_list(self.all_agents)

    def filter_agent_list(self, event=None):
        query = self.search_entry.get().lower().strip()
        if not query:
            self.render_agent_list(self.all_agents)
            return

        filtered = [a for a in self.all_agents if query in a.lower()]
        self.render_agent_list(filtered)

    def render_agent_list(self, agents_to_show):
        for btn in self.agent_buttons:
            btn.destroy()
        self.agent_buttons.clear()

        if not agents_to_show:
            lbl = ctk.CTkLabel(self.agent_list_frame, text="No hay resultados.")
            lbl.pack(pady=10)
            self.agent_buttons.append(lbl)
            return

        MAX_DISPLAY = 50
        for agent in agents_to_show[:MAX_DISPLAY]:
            btn = ctk.CTkButton(
                self.agent_list_frame,
                text=agent,
                fg_color="transparent",
                text_color=("black", "white"),
                hover_color=("gray70", "gray30"),
                anchor="w",
                command=lambda a=agent: self.load_agent_data(a),
            )
            btn.pack(fill="x", pady=2, padx=2)
            self.agent_buttons.append(btn)

            # Highlight selected
            if agent == self.current_agent_name:
                btn.configure(fg_color=("gray75", "gray25"))

        if len(agents_to_show) > MAX_DISPLAY:
            lbl = ctk.CTkLabel(
                self.agent_list_frame,
                text=f"... y {len(agents_to_show) - MAX_DISPLAY} más.\nEscribe arriba para filtrar.",
                text_color="gray",
            )
            lbl.pack(pady=10)
            self.agent_buttons.append(lbl)

    def load_agent_data(self, agent_name):
        self.current_agent_name = agent_name
        self.agent_status_msg.configure(text=f"Agente '{agent_name}' cargado.")

        # Actualizar visualmente la lista
        self.filter_agent_list()

        skills_dir = "active_skills"
        skill_path = os.path.join(skills_dir, agent_name, "skill.md")
        evals_path = os.path.join(skills_dir, agent_name, "evals.json")

        self.txt_skill.delete("0.0", "end")
        if os.path.exists(skill_path):
            with open(skill_path, "r", encoding="utf-8") as f:
                self.txt_skill.insert("0.0", f.read())

        self.txt_evals.delete("0.0", "end")
        if os.path.exists(evals_path):
            with open(evals_path, "r", encoding="utf-8") as f:
                self.txt_evals.insert("0.0", f.read())

        self.refresh_git_history(agent_name)

    def refresh_git_history(self, agent_name):
        self.txt_git.configure(state="normal")
        self.txt_git.delete("0.0", "end")

        path_to_check = os.path.join("active_skills", agent_name)
        try:
            result = subprocess.run(
                ["git", "log", "--pretty=format:%h | %ci | %s", "--", path_to_check],
                capture_output=True,
                text=True,
                check=True,
            )
            out = result.stdout.strip()
            if not out:
                out = "No hay historial de git para este agente."
            self.txt_git.insert("0.0", out)
        except Exception as e:
            self.txt_git.insert("0.0", f"Error obteniendo git log: {e}")

        self.txt_git.configure(state="disabled")

    def save_agent_manual(self):
        agent_name = self.current_agent_name
        if not agent_name:
            return

        skill_path = os.path.join("active_skills", agent_name, "skill.md")
        evals_path = os.path.join("active_skills", agent_name, "evals.json")

        with open(skill_path, "w", encoding="utf-8") as f:
            f.write(self.txt_skill.get("0.0", "end").strip() + "\n")

        with open(evals_path, "w", encoding="utf-8") as f:
            f.write(self.txt_evals.get("0.0", "end").strip() + "\n")

        try:
            subprocess.run(["git", "add", skill_path, evals_path], check=True)
            subprocess.run(
                ["git", "commit", "-m", f"Manual GUI update to agent: {agent_name}"],
                check=True,
            )
            self.agent_status_msg.configure(
                text="✅ Cambios guardados y comiteados.", text_color="green"
            )
        except subprocess.CalledProcessError:
            self.agent_status_msg.configure(
                text="✅ Cambios guardados localmente.", text_color="green"
            )

        self.refresh_git_history(agent_name)

    def export_agent_cli(self):
        agent_name = self.current_agent_name
        if not agent_name:
            self.agent_status_msg.configure(
                text="❌ Ningún agente seleccionado.", text_color="red"
            )
            return

        export_dir = os.path.join("exports", agent_name)
        os.makedirs(export_dir, exist_ok=True)

        skill_path = os.path.join("active_skills", agent_name, "skill.md")
        dest_prompt = os.path.join(export_dir, "system_prompt.txt")

        try:
            if os.path.exists(skill_path):
                with open(skill_path, "r", encoding="utf-8") as f:
                    content = f.read()
            else:
                content = self.txt_skill.get("0.0", "end").strip()

            with open(dest_prompt, "w", encoding="utf-8") as f:
                f.write(content)

            script_path = f"run_{agent_name}.sh"
            with open(script_path, "w", encoding="utf-8") as f:
                f.write("#!/bin/bash\n")
                f.write(f'claude -p "$(< {dest_prompt})"\n')

            os.chmod(script_path, 0o755)

            self.agent_status_msg.configure(
                text=f"✅ Exportado a {export_dir} y script {script_path} creado.",
                text_color="green",
            )
        except Exception as e:
            self.agent_status_msg.configure(
                text=f"❌ Error al exportar: {e}", text_color="red"
            )

    def send_agent_opt(self):
        agent_name = self.current_agent_name
        if not agent_name:
            return

        self.show_opt()
        self.opt_skills.delete(0, "end")
        self.opt_skills.insert(0, agent_name)

    # --- OPTIMIZER ---
    def setup_opt(self):
        self.frame_opt.grid_rowconfigure(5, weight=1)
        self.frame_opt.grid_columnconfigure(1, weight=1)

        lbl = ctk.CTkLabel(
            self.frame_opt,
            text="Optimizador y Laboratorio",
            font=ctk.CTkFont(size=28, weight="bold"),
        )
        lbl.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 5), sticky="w")

        info = ctk.CTkLabel(
            self.frame_opt,
            text="Automatiza el auto-entrenamiento de los agentes. Selecciona las skills y el horario.",
            justify="left",
        )
        info.grid(row=1, column=0, columnspan=2, padx=20, pady=0, sticky="w")

        # Controles
        controls = ctk.CTkFrame(self.frame_opt)
        controls.grid(row=2, column=0, columnspan=2, padx=20, pady=15, sticky="ew")

        ctk.CTkLabel(controls, text="Habilidades a entrenar:").grid(
            row=0, column=0, padx=10, pady=10, sticky="w"
        )
        self.opt_skills = ctk.CTkEntry(
            controls,
            placeholder_text="ej: linkedin_bot, docx (o deja 'todos')",
            width=250,
        )
        self.opt_skills.grid(row=0, column=1, padx=10, pady=10, sticky="w")
        self.opt_skills.insert(0, "todos")

        # Botón para importar desde Gestor de Agentes
        self.btn_import_agent = ctk.CTkButton(
            controls,
            text="⬇️ Importar del Gestor",
            command=self.import_agent_to_opt,
            width=150,
        )
        self.btn_import_agent.grid(row=0, column=2, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(controls, text="Hora Inicio (opcional):").grid(
            row=1, column=0, padx=10, pady=10, sticky="w"
        )
        self.opt_start = ctk.CTkEntry(controls, placeholder_text="Ej: 02:00", width=100)
        self.opt_start.grid(row=1, column=1, padx=10, pady=10, sticky="w")

        ctk.CTkLabel(controls, text="Hora Fin (opcional):").grid(
            row=1, column=2, padx=10, pady=10, sticky="w"
        )
        self.opt_end = ctk.CTkEntry(controls, placeholder_text="Ej: 06:00", width=100)
        self.opt_end.grid(row=1, column=3, padx=10, pady=10, sticky="w")

        self.opt_btn = ctk.CTkButton(
            self.frame_opt,
            text="▶ Iniciar Entrenamiento Automático",
            font=ctk.CTkFont(weight="bold"),
            height=40,
            command=self.toggle_opt,
        )
        self.opt_btn.grid(row=3, column=0, columnspan=2, padx=20, pady=5, sticky="ew")

        ctk.CTkLabel(self.frame_opt, text="Consola de Entrenamiento:").grid(
            row=4, column=0, padx=20, pady=(15, 0), sticky="w"
        )
        self.opt_log = ctk.CTkTextbox(
            self.frame_opt, wrap="word", font=ctk.CTkFont(family="monospace", size=12)
        )
        self.opt_log.grid(
            row=5, column=0, columnspan=2, padx=20, pady=(5, 20), sticky="nsew"
        )

        self.opt_process = None

    def import_agent_to_opt(self):
        if self.current_agent_name:
            self.opt_skills.delete(0, "end")
            self.opt_skills.insert(0, self.current_agent_name)

    def toggle_opt(self):
        if self.opt_process is None:
            # Iniciar
            skills = self.opt_skills.get().strip() or "todos"
            start = self.opt_start.get().strip()
            end = self.opt_end.get().strip()

            cmd = ["python3", "-u", "optimizer.py", "--skills", skills]
            if start:
                cmd.extend(["--start", start])
            if end:
                cmd.extend(["--end", end])

            self.opt_log.delete("0.0", "end")
            self.opt_log.insert("end", f"🚀 Iniciando proceso: {' '.join(cmd)}\n")
            self.opt_log.insert("end", "-" * 50 + "\n")
            self.opt_btn.configure(
                text="⏹ Detener Entrenamiento",
                fg_color="#C62828",
                hover_color="#B71C1C",
            )

            env = os.environ.copy()
            try:
                self.opt_process = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    env=env,
                )
                threading.Thread(target=self._read_opt_log, daemon=True).start()
            except Exception as e:
                self.opt_log.insert("end", f"\nError al iniciar: {str(e)}\n")
                self._reset_opt_btn()
        else:
            # Detener
            self.opt_process.terminate()
            self.opt_process = None
            self.opt_btn.configure(
                text="▶ Iniciar Entrenamiento Automático",
                fg_color=["#3a7ebf", "#1f538d"],
            )
            self.opt_log.insert("end", "\n[⏹ Entrenamiento detenido por el usuario]\n")

    def _read_opt_log(self):
        if not self.opt_process:
            return
        for line in iter(self.opt_process.stdout.readline, ""):
            self.after(0, self._append_opt_log, line)

        if self.opt_process:
            self.opt_process.stdout.close()
            self.after(0, self._reset_opt_btn)

    def _append_opt_log(self, text):
        self.opt_log.insert("end", text)
        self.opt_log.see("end")

    def _reset_opt_btn(self):
        self.opt_process = None
        self.opt_btn.configure(
            text="▶ Iniciar Entrenamiento Automático",
            fg_color=["#3a7ebf", "#1f538d"],
            hover_color=["#325882", "#14375e"],
        )


if __name__ == "__main__":
    app = KiloApp()
    app.mainloop()
