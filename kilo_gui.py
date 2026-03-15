import customtkinter as ctk
import subprocess
import threading
import os

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")


class KiloGUI(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Kilo Framework GUI")
        self.geometry("900x600")

        # Configure grid layout
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Create sidebar
        self.sidebar_frame = ctk.CTkFrame(self, width=200, corner_radius=0)
        self.sidebar_frame.grid(row=0, column=0, sticky="nsew")
        self.sidebar_frame.grid_rowconfigure(4, weight=1)

        self.logo_label = ctk.CTkLabel(
            self.sidebar_frame,
            text="Kilo Framework",
            font=ctk.CTkFont(size=20, weight="bold"),
        )
        self.logo_label.grid(row=0, column=0, padx=20, pady=(20, 10))

        self.chat_button = ctk.CTkButton(
            self.sidebar_frame, text="Chat (ask.py)", command=self.show_chat
        )
        self.chat_button.grid(row=1, column=0, padx=20, pady=10)

        self.opt_button = ctk.CTkButton(
            self.sidebar_frame,
            text="Optimizer (optimizer.py)",
            command=self.show_optimizer,
        )
        self.opt_button.grid(row=2, column=0, padx=20, pady=10)

        # Create main content frames
        self.chat_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="transparent")
        self.optimizer_frame = ctk.CTkFrame(
            self, corner_radius=0, fg_color="transparent"
        )

        # --- Chat View Setup ---
        self.chat_frame.grid_columnconfigure(0, weight=1)
        self.chat_frame.grid_rowconfigure(0, weight=1)

        self.chat_history = ctk.CTkTextbox(self.chat_frame, state="disabled")
        self.chat_history.grid(
            row=0, column=0, columnspan=2, padx=20, pady=(20, 10), sticky="nsew"
        )

        self.chat_input = ctk.CTkEntry(
            self.chat_frame, placeholder_text="Type your prompt here..."
        )
        self.chat_input.grid(row=1, column=0, padx=(20, 10), pady=(0, 20), sticky="ew")

        self.chat_send_btn = ctk.CTkButton(
            self.chat_frame, text="Send", command=self.send_message
        )
        self.chat_send_btn.grid(row=1, column=1, padx=(0, 20), pady=(0, 20))
        self.chat_input.bind("<Return>", lambda event: self.send_message())

        # --- Optimizer View Setup ---
        self.optimizer_frame.grid_columnconfigure(0, weight=1)
        self.optimizer_frame.grid_rowconfigure(3, weight=1)

        self.skills_label = ctk.CTkLabel(
            self.optimizer_frame,
            text="Available Skills:",
            font=ctk.CTkFont(size=16, weight="bold"),
        )
        self.skills_label.grid(row=0, column=0, padx=20, pady=(20, 5), sticky="w")

        skills_text = self.get_available_skills()
        self.skills_list = ctk.CTkLabel(
            self.optimizer_frame, text=skills_text, justify="left"
        )
        self.skills_list.grid(row=1, column=0, padx=20, pady=(0, 10), sticky="w")

        # Controls frame
        self.opt_controls = ctk.CTkFrame(self.optimizer_frame, fg_color="transparent")
        self.opt_controls.grid(row=2, column=0, padx=20, pady=10, sticky="ew")

        self.start_time_entry = ctk.CTkEntry(
            self.opt_controls, placeholder_text="Start Time"
        )
        self.start_time_entry.pack(side="left", padx=(0, 10))

        self.end_time_entry = ctk.CTkEntry(
            self.opt_controls, placeholder_text="End Time"
        )
        self.end_time_entry.pack(side="left", padx=(0, 10))

        self.start_training_btn = ctk.CTkButton(
            self.opt_controls, text="Start Training", command=self.start_training
        )
        self.start_training_btn.pack(side="left")

        self.opt_log = ctk.CTkTextbox(self.optimizer_frame, state="disabled")
        self.opt_log.grid(row=3, column=0, padx=20, pady=(10, 20), sticky="nsew")

        # Initialize to Chat view
        self.show_chat()

    def get_available_skills(self):
        skills_dir = "active_skills"
        if not os.path.exists(skills_dir):
            return "No active_skills directory found."
        skills = os.listdir(skills_dir)
        if not skills:
            return "No skills found."
        return "\n".join(f"- {s}" for s in skills)

    def show_chat(self):
        self.optimizer_frame.grid_forget()
        self.chat_frame.grid(row=0, column=1, sticky="nsew")

    def show_optimizer(self):
        self.chat_frame.grid_forget()
        self.optimizer_frame.grid(row=0, column=1, sticky="nsew")

    def append_chat(self, text):
        self.chat_history.configure(state="normal")
        self.chat_history.insert("end", text + "\n")
        self.chat_history.configure(state="disabled")
        self.chat_history.see("end")

    def send_message(self):
        prompt = self.chat_input.get()
        if not prompt.strip():
            return

        self.chat_input.delete(0, "end")
        self.append_chat(f"You: {prompt}")

        # Run ask.py in a separate thread so it doesn't block the UI
        threading.Thread(
            target=self._run_ask_script, args=(prompt,), daemon=True
        ).start()

    def _run_ask_script(self, prompt):
        try:
            result = subprocess.run(
                ["python3", "ask.py", prompt], capture_output=True, text=True
            )
            output = result.stdout if result.returncode == 0 else result.stderr
            self.after(0, self.append_chat, f"Kilo: {output}")
        except Exception as e:
            self.after(0, self.append_chat, f"Error: {str(e)}")

    def append_log(self, text):
        self.opt_log.configure(state="normal")
        self.opt_log.insert("end", text)
        self.opt_log.configure(state="disabled")
        self.opt_log.see("end")

    def start_training(self):
        start_time = self.start_time_entry.get()
        end_time = self.end_time_entry.get()
        self.append_log(f"--- Starting Training ({start_time} to {end_time}) ---\n")

        # Disable button during training
        self.start_training_btn.configure(state="disabled")

        threading.Thread(
            target=self._run_optimizer, args=(start_time, end_time), daemon=True
        ).start()

    def _run_optimizer(self, start, end):
        try:
            cmd = ["python3", "optimizer.py"]
            if start:
                cmd.extend(["--start", start])
            if end:
                cmd.extend(["--end", end])

            process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )

            for line in process.stdout:
                self.after(0, self.append_log, line)

            process.wait()
            self.after(
                0,
                self.append_log,
                f"\n--- Training Finished (Code: {process.returncode}) ---\n",
            )
        except Exception as e:
            self.after(0, self.append_log, f"Error: {str(e)}\n")
        finally:
            self.after(0, lambda: self.start_training_btn.configure(state="normal"))


if __name__ == "__main__":
    app = KiloGUI()
    app.mainloop()
