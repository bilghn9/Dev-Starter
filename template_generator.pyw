# template_generator.pyw
import os
import textwrap
import threading
import subprocess
import sys
import shutil
import platform
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

# -------------------- TEMPLATE VERİLERİ -------------------- #
TEMPLATES = {
    "Flask API": {
        "structure": ["app", "app/routes", "app/models"],
        "files": {
            "app/__init__.py": textwrap.dedent("""\
                from flask import Flask
                from flask_cors import CORS

                def create_app():
                    app = Flask(__name__)
                    CORS(app)

                    @app.route('/api/hello')
                    def hello():
                        return {"message": "Hello from Flask API!"}

                    return app
            """),
            "requirements.txt": "flask\nflask-cors\npython-dotenv\n",
            "run.py": textwrap.dedent("""\
                from app import create_app

                app = create_app()

                if __name__ == \"__main__\":
                    app.run(debug=True)
            """),
        }
    },

    "FastAPI": {
        "structure": ["app", "app/routers", "app/models", "app/schemas"],
        "files": {
            "main.py": textwrap.dedent("""\
                from fastapi import FastAPI
                from fastapi.middleware.cors import CORSMiddleware

                app = FastAPI(title=\"FastAPI Template\")

                app.add_middleware(
                    CORSMiddleware,
                    allow_origins=[\"*\"],
                    allow_credentials=True,
                    allow_methods=[\"*\"],
                    allow_headers=[\"*\"],
                )

                @app.get(\"/api/hello\")
                def hello():
                    return {\"message\": \"Hello from FastAPI!\"}
            """),
            "requirements.txt": "fastapi\nuvicorn\npython-dotenv\n",
        }
    },

    "React + Tailwind": {
        "structure": ["src/components", "src/pages", "public"],
        "files": {
            "package.json": textwrap.dedent("""\
                {
                  "name": "react-app",
                  "version": "1.0.0",
                  "scripts": {
                    "dev": "vite",
                    "build": "vite build",
                    "preview": "vite preview"
                  },
                  "dependencies": {
                    "react": "^18.0.0",
                    "react-dom": "^18.0.0",
                    "react-router-dom": "^6.0.0",
                    "axios": "^1.5.0",
                    "@reduxjs/toolkit": "^1.9.0",
                    "react-redux": "^8.0.0"
                  },
                  "devDependencies": {
                    "vite": "^5.0.0",
                    "tailwindcss": "^3.3.0",
                    "postcss": "^8.4.0",
                    "autoprefixer": "^10.4.0"
                  }
                }
            """),
            "vite.config.js": textwrap.dedent("""\
                import { defineConfig } from 'vite'
                import react from '@vitejs/plugin-react'

                export default defineConfig({
                  plugins: [react()],
                  server: { open: true }
                })
            """),
            "tailwind.config.js": textwrap.dedent("""\
                export default {
                  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
                  theme: { extend: {} },
                  plugins: [],
                }
            """),
            "postcss.config.js": "export default { plugins: { tailwindcss: {}, autoprefixer: {} } }",
            "src/index.css": "@tailwind base;\n@tailwind components;\n@tailwind utilities;\n",
            "src/main.jsx": textwrap.dedent("""\
                import React from 'react'
                import ReactDOM from 'react-dom/client'
                import './index.css'
                import { BrowserRouter } from 'react-router-dom'

                function App() {
                  return (
                    <div className="h-screen flex flex-col justify-center items-center bg-gray-100">
                      <h1 className="text-4xl font-bold text-blue-600">Hello from React + Tailwind!</h1>
                      <p className="text-gray-500 mt-2">Hazır, responsive, hızlı! 🚀</p>
                    </div>
                  )
                }

                ReactDOM.createRoot(document.getElementById('root')).render(
                  <BrowserRouter>
                    <App />
                  </BrowserRouter>
                )
            """),
            "public/index.html": textwrap.dedent("""\
                <!DOCTYPE html>
                <html lang="en">
                <head>
                  <meta charset="UTF-8" />
                  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
                  <title>React + Tailwind</title>
                </head>
                <body>
                  <div id="root"></div>
                  <script type="module" src="/src/main.jsx"></script>
                </body>
                </html>
            """)
        }
    },

    "Node.js + Express": {
        "structure": ["routes", "controllers"],
        "files": {
            "package.json": textwrap.dedent("""\
                {
                  "name": "node-express-app",
                  "version": "1.0.0",
                  "main": "app.js",
                  "scripts": {
                    "start": "node app.js"
                  },
                  "dependencies": {
                    "express": "^4.18.0",
                    "cors": "^2.8.5",
                    "mongoose": "^7.3.0"
                  }
                }
            """),
            "app.js": textwrap.dedent("""\
                const express = require('express');
                const cors = require('cors');
                const app = express();
                const PORT = process.env.PORT || 3000;

                app.use(cors());
                app.use(express.json());

                app.get('/api/hello', (req, res) => {
                  res.json({ message: 'Hello from Express!' });
                });

                app.listen(PORT, () => console.log(`Server running on port ${PORT}`));
            """)
        }
    },

    "Python CLI": {
        "structure": ["cli_app"],
        "files": {
            "cli_app/main.py": textwrap.dedent("""\
                import argparse

                def main():
                    parser = argparse.ArgumentParser(description="Python CLI Template")
                    parser.add_argument("--name", help="Your name")
                    args = parser.parse_args()
                    print(f"Hello {args.name or 'World'}!")

                if __name__ == "__main__":
                    main()
            """),
            "requirements.txt": "colorama\n",
        }
    },

    "Automation Script Bot": {
        "structure": ["scripts", "logs"],
        "files": {
            "scripts/main.py": textwrap.dedent("""\
                import schedule
                import time
                import datetime

                def job():
                    print(f"Çalıştı: {datetime.datetime.now()}")

                schedule.every(10).seconds.do(job)

                while True:
                    schedule.run_pending()
                    time.sleep(1)
            """),
            "requirements.txt": "schedule\nrequests\nbeautifulsoup4\npandas\n",
        }
    },

    "Django Web App": {
        "structure": ["myproject"],
        "files": {
            # we'll run django-admin startproject when installing
            "requirements.txt": "django\ndjangorestframework\ndjango-cors-headers\n",
        }
    },

    "Next.js + Tailwind": {
        "structure": ["pages", "components", "public"],
        "files": {
            "package.json": textwrap.dedent("""\
                {
                  "name": "next-app",
                  "version": "1.0.0",
                  "scripts": {
                    "dev": "next dev",
                    "build": "next build",
                    "start": "next start"
                  },
                  "dependencies": {
                    "next": "13.5.0",
                    "react": "18.2.0",
                    "react-dom": "18.2.0",
                    "tailwindcss": "^3.3.0"
                  }
                }
            """)
        }
    },

    "Electron + React": {
        "structure": ["electron_app/src", "electron_app/public"],
        "files": {
            "electron_app/main.js": textwrap.dedent("""\
                const { app, BrowserWindow } = require('electron');

                function createWindow () {
                  const win = new BrowserWindow({
                    width: 800,
                    height: 600,
                    webPreferences: {
                      nodeIntegration: true
                    }
                  })
                  win.loadFile('index.html')
                }

                app.whenReady().then(createWindow)
            """),
            "electron_app/index.html": "<h1>Hello Electron + React</h1>"
        }
    },

    "AI / Veri Bilimi": {
        "structure": ["notebooks", "data", "models"],
        "files": {
            "notebooks/example.ipynb": '{"cells": [], "metadata": {}, "nbformat": 4, "nbformat_minor": 2}',
            "requirements.txt": "numpy\npandas\nscikit-learn\nmatplotlib\njupyter\n",
        }
    }
}

# -------------------- HELPERS -------------------- #

def is_windows():
    return platform.system().lower().startswith("win")

def find_executable(name):
    return shutil.which(name)

def venv_paths(base_dir):
    if is_windows():
        return {
            "python": os.path.join(base_dir, "venv", "Scripts", "python.exe"),
            "pip": os.path.join(base_dir, "venv", "Scripts", "pip.exe")
        }
    else:
        return {
            "python": os.path.join(base_dir, "venv", "bin", "python"),
            "pip": os.path.join(base_dir, "venv", "bin", "pip")
        }

def run_subprocess(cmd, cwd, update_status):
    """
    Runs a command and returns (success, output_text).
    update_status is a callable to append status messages to GUI.
    """
    try:
        update_status(f"Çalıştırılıyor: {cmd}")
        completed = subprocess.run(cmd, shell=True, cwd=cwd, check=True,
                                   stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        update_status(completed.stdout or "Tamamlandı.")
        return True, completed.stdout
    except subprocess.CalledProcessError as e:
        update_status(f"Hata: {e}\nÇıkış:\n{e.output}")
        return False, e.output if hasattr(e, "output") else str(e)
    except Exception as e:
        update_status(f"Beklenmeyen hata: {e}")
        return False, str(e)

# -------------------- INSTALL COMMANDS PER TEMPLATE -------------------- #

def get_install_commands_for(name, project_dir):
    """
    Returns a list of shell commands to run (in order) for a template.
    For Python virtualenv installs we return a special tuple ("venv", list_of_pip_packages)
    that will be handled specially.
    """
    cmds = []
    # Node / npm flows
    if name == "React + Tailwind":
        # create-vite in current dir
        cmds.append("npm create vite@latest . -- --template react")
        cmds.append("npm install")
        cmds.append("npm install -D tailwindcss postcss autoprefixer")
        cmds.append("npx tailwindcss init -p")
    elif name == "Next.js + Tailwind":
        cmds.append("npx create-next-app@latest . --typescript=false")
        cmds.append("npm install -D tailwindcss postcss autoprefixer")
        cmds.append("npx tailwindcss init -p")
    elif name == "Node.js + Express":
        cmds.append("npm init -y")
        cmds.append("npm install express cors mongoose")
    elif name == "Electron + React":
        cmds.append("npx create-electron-app . --template=react")
    # Python flows using virtualenv + pip
    elif name in ("Flask API", "FastAPI", "Django Web App", "AI / Veri Bilimi", "Python CLI", "Automation Script Bot"):
        # create venv and then install from requirements.txt if exists
        cmds.append(("venv", None))
    return cmds

# -------------------- GUI LOG & BACKGROUND WORKER -------------------- #

class WorkerThread(threading.Thread):
    def __init__(self, name, project_dir, update_status_cb, on_complete_cb):
        super().__init__(daemon=True)
        self.template_name = name
        self.project_dir = project_dir
        self.update_status = update_status_cb
        self.on_complete = on_complete_cb

    def run(self):
        try:
            cmds = get_install_commands_for(self.template_name, self.project_dir)
            if not cmds:
                self.update_status("Kurulum gerekmiyor veya tanımlı değil. Tamamlandı.")
                self.on_complete(True, "Kurulum gerekmiyor.")
                return

            # Ensure node/npm exists if any cmd contains npm/npx
            needs_node = any(("npm" in c or "npx" in c) for c in cmds if isinstance(c, str))
            if needs_node and not find_executable("npm"):
                self.update_status("npm bulunamadı — Node.js/npm kurulu değil.")
                self.on_complete(False, "npm bulunamadı.")
                return

            # Prepare venv for python-based templates
            for cmd in cmds:
                if isinstance(cmd, tuple) and cmd[0] == "venv":
                    # create venv
                    self.update_status("Virtual environment oluşturuluyor...")
                    try:
                        # create venv
                        subprocess.run([sys.executable, "-m", "venv", os.path.join(self.project_dir, "venv")],
                                       check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                    except subprocess.CalledProcessError as e:
                        self.update_status(f"venv oluşturulamadı: {e.output if hasattr(e, 'output') else e}")
                        self.on_complete(False, "venv oluşturulamadı.")
                        return
                    # path to pip inside venv
                    paths = venv_paths(self.project_dir)
                    pip_path = paths.get("pip")
                    python_in_venv = paths.get("python")
                    if not os.path.exists(pip_path):
                        self.update_status("venv pip bulunamadı.")
                        self.on_complete(False, "venv pip bulunamadı.")
                        return
                    # install requirements.txt if exists
                    req_file = os.path.join(self.project_dir, "requirements.txt")
                    if os.path.exists(req_file):
                        self.update_status("requirements.txt yükleniyor (venv pip kullanılıyor)...")
                        cmdline = f"\"{pip_path}\" install -r \"{req_file}\""
                        ok, out = run_subprocess(cmdline, cwd=self.project_dir, update_status=self.update_status)
                        if not ok:
                            self.on_complete(False, "requirements install hatası.")
                            return
                    # Special steps per template
                    if self.template_name == "Django Web App":
                        # run django-admin startproject myproject .
                        self.update_status("Django projesi oluşturuluyor...")
                        # use python in venv to call django-admin
                        cmdline = f"\"{python_in_venv}\" -m django startproject myproject ."
                        ok, out = run_subprocess(cmdline, cwd=self.project_dir, update_status=self.update_status)
                        if not ok:
                            self.on_complete(False, "Django startproject hatası.")
                            return
                    # For Flask/FastAPI/AI no extra special commands needed besides pip installs
                else:
                    # regular shell command (npm, npx, etc.)
                    ok, out = run_subprocess(cmd, cwd=self.project_dir, update_status=self.update_status)
                    if not ok:
                        self.on_complete(False, f"Komut hatası: {cmd}")
                        return

            # finished
            self.update_status("Tüm kurulum komutları başarıyla tamamlandı.")
            self.on_complete(True, "Kurulum tamamlandı.")
        except Exception as e:
            self.update_status(f"Beklenmeyen hata: {e}")
            self.on_complete(False, str(e))

# -------------------- MODERN BUTON -------------------- #

class ModernButton(tk.Canvas):
    def __init__(self, master, text="Oluştur", command=None, **kwargs):
        super().__init__(master, width=240, height=50, bg="#1e1e1e", highlightthickness=0, bd=0)
        self.command = command
        self.text = text
        self.draw_gradient()
        self.text_id = self.create_text(120, 25, text=self.text, fill="white", font=("Segoe UI", 12, "bold"))
        self.bind("<Enter>", self.on_hover)
        self.bind("<Leave>", self.on_leave)
        self.bind("<Button-1>", lambda e: self.click())

    def draw_gradient(self):
        steps = 240
        color1 = "#007bff"
        color2 = "#00d4ff"
        for i in range(steps):
            r1, g1, b1 = self.winfo_rgb(color1)
            r2, g2, b2 = self.winfo_rgb(color2)
            r = int(r1 + (r2 - r1) * i / steps) // 256
            g = int(g1 + (g2 - g1) * i / steps) // 256
            b = int(b1 + (b2 - b1) * i / steps) // 256
            self.create_line(i, 0, i, 50, fill=f"#{r:02x}{g:02x}{b:02x}")

    def on_hover(self, event):
        self.itemconfig(self.text_id, fill="#f8f8f8")
        self.move(self.text_id, 0, -1)

    def on_leave(self, event):
        self.itemconfig(self.text_id, fill="white")
        self.move(self.text_id, 0, 1)

    def click(self):
        self.move(self.text_id, 0, 1)
        if self.command:
            self.command()

# -------------------- GUI -------------------- #

class TemplateApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("💻 Kod Şablon Üretici (Pro)")
        self.geometry("620x560")
        self.configure(bg="#151515")
        self.resizable(False, False)
        self.attributes("-alpha", 0.0)
        self.fade_in()

        tk.Label(self, text="🚀 Kod Şablon Üretici (Pro)", fg="white", bg="#151515", font=("Segoe UI", 18, "bold")).pack(pady=18)

        frm = tk.Frame(self, bg="#151515")
        frm.pack(fill="x", padx=24)

        ttk.Label(frm, text="Proje Türü:", background="#151515", foreground="white", font=("Segoe UI", 10)).grid(row=0, column=0, sticky="w")
        self.template_var = tk.StringVar()
        self.template_box = ttk.Combobox(frm, textvariable=self.template_var, values=list(TEMPLATES.keys()), width=40)
        self.template_box.grid(row=1, column=0, pady=8, sticky="w")
        self.template_box.current(0)

        ttk.Label(frm, text="Proje Adı (isteğe bağlı):", background="#151515", foreground="white", font=("Segoe UI", 10)).grid(row=2, column=0, sticky="w", pady=(10,0))
        self.name_var = tk.StringVar()
        ttk.Entry(frm, textvariable=self.name_var, width=42).grid(row=3, column=0, sticky="w", pady=6)

        ttk.Label(frm, text="Proje Konumu:", background="#151515", foreground="white", font=("Segoe UI", 10)).grid(row=4, column=0, sticky="w", pady=(10,0))
        path_frame = tk.Frame(frm, bg="#151515")
        path_frame.grid(row=5, column=0, sticky="w")
        self.path_var = tk.StringVar()
        ttk.Entry(path_frame, textvariable=self.path_var, width=36).pack(side="left", padx=2)
        ttk.Button(path_frame, text="📁 Gözat", command=self.browse_folder).pack(side="left", padx=6)

        # Options: open folder after create
        self.open_after_var = tk.BooleanVar(value=True)
        ttk.Checkbutton(frm, text="Oluşturduktan sonra klasörü aç", variable=self.open_after_var).grid(row=6, column=0, pady=(12,0), sticky="w")

        # Status / log area
        ttk.Label(frm, text="Durum:", background="#151515", foreground="white").grid(row=7, column=0, sticky="w", pady=(12,0))
        self.status_text = tk.Text(frm, width=70, height=10, bg="#0f0f0f", fg="#eaeaea", insertbackground="white")
        self.status_text.grid(row=8, column=0, pady=6)

        # Create button
        btn_frame = tk.Frame(self, bg="#151515")
        btn_frame.pack(pady=10)
        self.create_btn = ModernButton(btn_frame, text="Oluştur (otomatik kurulum)", command=self.on_create_clicked)
        self.create_btn.pack()

        tk.Label(self, text="By Dayı Dev Tools © 2025", fg="#888", bg="#151515", font=("Segoe UI", 9)).pack(side="bottom", pady=8)

    def fade_in(self):
        alpha = self.attributes("-alpha")
        alpha += 0.06
        if alpha >= 1.0:
            self.attributes("-alpha", 1.0)
            return
        self.attributes("-alpha", alpha)
        self.after(20, self.fade_in)

    def browse_folder(self):
        folder = filedialog.askdirectory()
        if folder:
            self.path_var.set(folder)

    def append_status(self, text):
        timestamp = time.strftime("%H:%M:%S")
        self.status_text.insert("end", f"[{timestamp}] {text}\n")
        self.status_text.see("end")

    def on_create_clicked(self):
        template_name = self.template_var.get()
        base_dir = self.path_var.get().strip()
        project_name = self.name_var.get().strip()

        if not base_dir:
            messagebox.showwarning("Uyarı", "Lütfen proje konumunu seçin.")
            return

        # build project_dir path
        project_dir = base_dir
        if project_name:
            project_dir = os.path.join(base_dir, project_name)

        if os.path.exists(project_dir) and os.listdir(project_dir):
            if not messagebox.askyesno("Onay", f"'{project_dir}' klasörü mevcut ve boş değil. Üzerine yazılsın mı?"):
                return

        try:
            self.append_status(f"Şablon oluşturuluyor: {template_name} -> {project_dir}")
            self.create_template_files(template_name, project_dir)
        except Exception as e:
            messagebox.showerror("Hata", f"Şablon oluşturulurken hata: {e}")
            return

        # Start background installation
        self.append_status("Kurulum başlatılıyor (arka planda). Lütfen bekleyin...")
        worker = WorkerThread(template_name, project_dir, update_status_cb=self.append_status, on_complete_cb=self.on_install_complete)
        worker.start()

    def create_template_files(self, template_name, project_dir):
        template = TEMPLATES[template_name]
        os.makedirs(project_dir, exist_ok=True)
        # create structure
        for folder in template.get("structure", []):
            path = os.path.join(project_dir, folder)
            os.makedirs(path, exist_ok=True)
            self.append_status(f"Klasör oluşturuldu: {path}")

        # write files
        for rel, content in template.get("files", {}).items():
            target = os.path.join(project_dir, rel)
            os.makedirs(os.path.dirname(target), exist_ok=True)
            with open(target, "w", encoding="utf-8") as f:
                f.write(content)
            self.append_status(f"Dosya yazıldı: {target}")

        # Special: if template had package.json placeholder, keep it; actual npm create may overwrite
        self.append_status("Şablon dosyaları yazıldı.")

    def on_install_complete(self, success, message):
        if success:
            self.append_status(f"KURULUM TAMAMLANDI: {message}")
            messagebox.showinfo("Tamamlandı", "Kurulum tamamlandı ✅")
            if self.open_after_var.get():
                # open folder in OS file manager
                self.open_project_folder()
        else:
            self.append_status(f"KURULUM HATASI: {message}")
            messagebox.showerror("Kurulum Hatası", f"Kurulum tamamlanamadı:\n{message}")

    def open_project_folder(self):
        path = self.path_var.get().strip()
        name = self.name_var.get().strip()
        project_dir = path if not name else os.path.join(path, name)
        if os.path.exists(project_dir):
            if is_windows():
                subprocess.run(f'explorer "{project_dir}"', shell=True)
            elif platform.system().lower() == "darwin":
                subprocess.run(["open", project_dir])
            else:
                subprocess.run(["xdg-open", project_dir])

# -------------------- START -------------------- #

def main():
    app = TemplateApp()
    app.mainloop()

if __name__ == "__main__":
    main()
