# control_asistencias_final.py
# Sistema de Asistencia Escolar

import sqlite3
from datetime import datetime, date, timedelta
import customtkinter as ctk
from tkinter import messagebox, ttk
from tkcalendar import DateEntry
import tkinter as tk

ctk.set_appearance_mode("light")
ctk.set_default_color_theme("blue")

CURSOS_ESBT = ["1ºA", "1ºB", "2ºA", "2ºB", "3ºA", "3ºB"]
CURSOS_ESOT = ["4ºA", "4ºB", "5ºU", "6ºU", "7ºU"]


class Database:
    def __init__(self):
        self.db_path = "asistencia_escolar.db"
        self.connection = None
        self.connect()
        self.create_tables()

    def connect(self):
        try:
            self.connection = sqlite3.connect(self.db_path)
            self.connection.row_factory = sqlite3.Row
            print("✅ Conectado a SQLite")
        except Exception as e:
            print(f"❌ Error de conexión: {e}")

    def create_tables(self):
        cursor = self.connection.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cursos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nombre TEXT NOT NULL UNIQUE,
                division TEXT NOT NULL,
                fecha_creacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        for curso in CURSOS_ESBT:
            cursor.execute("SELECT id FROM cursos WHERE nombre = ?", (curso,))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO cursos (nombre, division) VALUES (?, ?)", (curso, "ESBT"))

        for curso in CURSOS_ESOT:
            cursor.execute("SELECT id FROM cursos WHERE nombre = ?", (curso,))
            if not cursor.fetchone():
                cursor.execute("INSERT INTO cursos (nombre, division) VALUES (?, ?)", (curso, "ESOT"))

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS alumnos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                curso_id INTEGER NOT NULL,
                nombre TEXT NOT NULL,
                apellido TEXT NOT NULL,
                fecha_registro DATE NOT NULL,
                faltas_acumuladas INTEGER DEFAULT 0,
                FOREIGN KEY (curso_id) REFERENCES cursos(id) ON DELETE CASCADE
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS dias_habiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                curso_id INTEGER NOT NULL,
                fecha DATE NOT NULL,
                dia_numero INTEGER NOT NULL,
                fecha_registro TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (curso_id) REFERENCES cursos(id) ON DELETE CASCADE,
                UNIQUE(curso_id, fecha)
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS asistencias (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                alumno_id INTEGER NOT NULL,
                fecha DATE NOT NULL,
                estado TEXT NOT NULL CHECK(estado IN ('presente', 'ausente')),
                ultima_modificacion TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (alumno_id) REFERENCES alumnos(id) ON DELETE CASCADE,
                UNIQUE(alumno_id, fecha)
            )
        """)

        self.connection.commit()
        cursor.close()
        print("✅ Tablas creadas/verificadas")

    def get_cursor(self):
        return self.connection.cursor()

    def commit(self):
        self.connection.commit()

    def close(self):
        if self.connection:
            self.connection.close()

    def obtener_id_curso(self, nombre_curso):
        cursor = self.get_cursor()
        cursor.execute("SELECT id FROM cursos WHERE nombre = ?", (nombre_curso,))
        resultado = cursor.fetchone()
        cursor.close()
        return resultado[0] if resultado else None


class App(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sistema de Asistencia Escolar - Secundaria")
        self.geometry("1400x820")
        self.minsize(1200, 700)

        self.db = Database()

        self.curso_actual_id = None
        self.curso_actual_nombre = None
        self.division = None
        self.color_division = "#2c6e9e"
        self.dia_actual = 1
        self.alumno_id_seleccionado = None
        self.filtro_actual = ""
        self.fecha_actual = datetime.now().date()
        self.estados_temporales = {}

        self.main_frame = ctk.CTkFrame(self)
        self.main_frame.pack(fill="both", expand=True, padx=20, pady=20)

        self.mostrar_selector_cursos()

    def limpiar_frame(self):
        for widget in self.main_frame.winfo_children():
            widget.destroy()

    def seleccionar_curso(self, curso_nombre):
        print(f"✅ Curso seleccionado: {curso_nombre}")

        curso_id = self.db.obtener_id_curso(curso_nombre)
        if curso_id is None:
            messagebox.showerror("Error", f"No se encontró el curso '{curso_nombre}'.")
            return

        self.curso_actual_nombre = curso_nombre
        self.curso_actual_id = curso_id
        self.division = "ESBT" if curso_nombre in CURSOS_ESBT else "ESOT"
        self.color_division = "#2c6e9e" if self.division == "ESBT" else "#ca8a04"
        self.estados_temporales = {}
        self.alumno_id_seleccionado = None
        self.filtro_actual = ""
        self.fecha_actual = datetime.now().date()

        try:
            self.inicializar_dia(self.fecha_actual)
        except Exception as e:
            print(f"❌ Error en inicializar_dia: {e}")
            messagebox.showerror("Error", f"Error al inicializar día: {e}")
            return

        self.mostrar_asistencia()

    def inicializar_dia(self, fecha):
        """Obtiene o crea el número de día hábil para la fecha dada."""
        cursor = self.db.get_cursor()
        cursor.execute(
            "SELECT dia_numero FROM dias_habiles WHERE curso_id = ? AND fecha = ?",
            (self.curso_actual_id, fecha)
        )
        resultado = cursor.fetchone()

        if resultado:
            self.dia_actual = resultado[0]
        else:
            cursor.execute(
                "SELECT MAX(dia_numero) FROM dias_habiles WHERE curso_id = ?",
                (self.curso_actual_id,)
            )
            ultimo_dia = cursor.fetchone()[0]
            nuevo_dia = (ultimo_dia or 0) + 1
            cursor.execute(
                "INSERT INTO dias_habiles (curso_id, fecha, dia_numero) VALUES (?, ?, ?)",
                (self.curso_actual_id, fecha, nuevo_dia)
            )
            self.db.commit()
            self.dia_actual = nuevo_dia

        cursor.close()

    def cambiar_fecha(self, nueva_fecha):
        """Cambia la fecha activa; pide confirmación si hay cambios pendientes."""
        if self.estados_temporales:
            if not messagebox.askyesno(
                "Cambiar fecha",
                "Tenés cambios sin guardar.\n¿Querés descartarlos y cambiar de fecha?"
            ):
                # Restaurar el DateEntry a la fecha anterior
                self.date_entry.set_date(self.fecha_actual)
                return

        self.estados_temporales = {}
        self.alumno_id_seleccionado = None
        self.fecha_actual = nueva_fecha

        try:
            self.inicializar_dia(self.fecha_actual)
        except Exception as e:
            messagebox.showerror("Error", f"Error al cambiar fecha: {e}")
            return

        self.dias_label.configure(
            text=f"📆 Día hábil #{self.dia_actual} — {self.fecha_actual.strftime('%d/%m/%Y')}"
        )
        # Sincronizar el DateEntry sin disparar el evento de nuevo
        self.date_entry.set_date(self.fecha_actual)
        self.btn_eliminar.configure(state="disabled")
        self.cargar_alumnos_con_botones()
        self.actualizar_estadisticas()

    # ── Pantalla selector de cursos ─────────────────────────────────────────

    def mostrar_selector_cursos(self):
        self.limpiar_frame()

        self.curso_actual_id = None
        self.curso_actual_nombre = None
        self.division = None
        self.estados_temporales = {}
        self.alumno_id_seleccionado = None
        self.filtro_actual = ""

        ctk.CTkLabel(
            self.main_frame,
            text="📚 SISTEMA DE ASISTENCIA ESCOLAR",
            font=ctk.CTkFont(size=32, weight="bold"),
            text_color="#1e3c72"
        ).pack(pady=30)

        ctk.CTkLabel(
            self.main_frame,
            text="Escuela Secundaria",
            font=ctk.CTkFont(size=18),
            text_color="#475569"
        ).pack(pady=(0, 40))

        # ESBT
        esbt_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, border_width=2, border_color="#2c6e9e")
        esbt_frame.pack(fill="x", pady=10, padx=20)

        ctk.CTkLabel(
            esbt_frame,
            text="🎓 ESBT - Educación Secundaria Básica Técnica",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#2c6e9e"
        ).pack(pady=15)

        esbt_buttons = ctk.CTkFrame(esbt_frame, fg_color="transparent")
        esbt_buttons.pack(pady=10)

        for i, curso in enumerate(CURSOS_ESBT):
            ctk.CTkButton(
                esbt_buttons, text=curso,
                command=lambda c=curso: self.seleccionar_curso(c),
                width=90, height=45,
                fg_color="#2c6e9e", hover_color="#1f4e73",
                font=ctk.CTkFont(size=14, weight="bold")
            ).grid(row=i // 3, column=i % 3, padx=8, pady=8)

        # ESOT
        esot_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, border_width=2, border_color="#ca8a04")
        esot_frame.pack(fill="x", pady=10, padx=20)

        ctk.CTkLabel(
            esot_frame,
            text="🎯 ESOT - Educación Secundaria Orientada Técnica",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color="#ca8a04"
        ).pack(pady=15)

        esot_buttons = ctk.CTkFrame(esot_frame, fg_color="transparent")
        esot_buttons.pack(pady=10)

        for i, curso in enumerate(CURSOS_ESOT):
            ctk.CTkButton(
                esot_buttons, text=curso,
                command=lambda c=curso: self.seleccionar_curso(c),
                width=90, height=45,
                fg_color="#ca8a04", hover_color="#a16207",
                font=ctk.CTkFont(size=14, weight="bold")
            ).grid(row=i // 3, column=i % 3, padx=8, pady=8)

        ctk.CTkButton(
            self.main_frame, text="❌ Salir",
            command=self.destroy,
            width=160, height=45,
            fg_color="#b91c1c",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=30)

        info_frame = ctk.CTkFrame(self.main_frame, fg_color="#f0f7ff", corner_radius=10)
        info_frame.pack(fill="x", pady=10, padx=20)

        ctk.CTkLabel(
            info_frame,
            text=f"ESBT: {', '.join(CURSOS_ESBT)} | ESOT: {', '.join(CURSOS_ESOT)}",
            font=ctk.CTkFont(size=12),
            text_color="#475569"
        ).pack(pady=8)

    # ── Pantalla de asistencia ──────────────────────────────────────────────

    def mostrar_asistencia(self):
        self.limpiar_frame()

        # Header
        header_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        header_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            header_frame,
            text=f"📋 Curso: {self.curso_actual_nombre} | {self.division}",
            font=ctk.CTkFont(size=26, weight="bold"),
            text_color=self.color_division
        ).pack(side="left")

        btn_frame = ctk.CTkFrame(header_frame, fg_color="transparent")
        btn_frame.pack(side="right")

        ctk.CTkButton(
            btn_frame, text="🔄 Cambiar Curso",
            command=self.mostrar_selector_cursos,
            width=140, height=35, fg_color="#6c757d"
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            btn_frame, text="❌ Salir",
            command=self.destroy,
            width=100, height=35, fg_color="#b91c1c"
        ).pack(side="left", padx=5)

        # Barra de fecha y navegación
        fecha_bar = ctk.CTkFrame(self.main_frame, fg_color="#eef2ff", corner_radius=15)
        fecha_bar.pack(fill="x", pady=(0, 10))

        self.dias_label = ctk.CTkLabel(
            fecha_bar,
            text=f"📆 Día hábil #{self.dia_actual} — {self.fecha_actual.strftime('%d/%m/%Y')}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#0f3b5f"
        )
        self.dias_label.pack(side="left", padx=15, pady=8)

        nav_frame = ctk.CTkFrame(fecha_bar, fg_color="transparent")
        nav_frame.pack(side="left", padx=10, pady=5)

        ctk.CTkButton(
            nav_frame, text="◀ Día anterior",
            command=lambda: self.cambiar_fecha(self.fecha_actual - timedelta(days=1)),
            width=120, height=30, fg_color="#475569", hover_color="#334155",
            font=ctk.CTkFont(size=12)
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            nav_frame, text="▶ Día siguiente",
            command=lambda: self.cambiar_fecha(self.fecha_actual + timedelta(days=1)),
            width=120, height=30, fg_color="#475569", hover_color="#334155",
            font=ctk.CTkFont(size=12)
        ).pack(side="left", padx=4)

        ctk.CTkButton(
            nav_frame, text="📅 Hoy",
            command=lambda: self.cambiar_fecha(datetime.now().date()),
            width=80, height=30, fg_color=self.color_division,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(side="left", padx=8)

        ctk.CTkLabel(nav_frame, text="Ir a fecha:", font=ctk.CTkFont(size=12)).pack(side="left", padx=(8, 4))

        self.date_entry = DateEntry(
            nav_frame,
            width=12,
            background=self.color_division,
            foreground="white",
            borderwidth=2,
            date_pattern="dd/mm/yyyy",
            locale="es_AR"
        )
        self.date_entry.set_date(self.fecha_actual)
        self.date_entry.pack(side="left", padx=4)
        self.date_entry.bind("<<DateEntrySelected>>",
                             lambda e: self.cambiar_fecha(self.date_entry.get_date()))

        self.ausencias_label = ctk.CTkLabel(
            fecha_bar,
            text="📊 Ausencias totales acumuladas: 0",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="#0f3b5f"
        )
        self.ausencias_label.pack(side="right", padx=15, pady=8)

        # Formulario nuevo alumno
        add_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, border_width=1, border_color=self.color_division)
        add_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            add_frame, text="👩‍🎓 NUEVO ALUMNO",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.color_division
        ).pack(side="left", padx=15, pady=12)

        ctk.CTkLabel(add_frame, text="Apellido:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(20, 5))
        self.apellido_entry = ctk.CTkEntry(add_frame, placeholder_text="Apellido", width=180, height=35)
        self.apellido_entry.pack(side="left", padx=5)

        ctk.CTkLabel(add_frame, text="Nombre:", font=ctk.CTkFont(weight="bold")).pack(side="left", padx=(10, 5))
        self.nombre_entry = ctk.CTkEntry(add_frame, placeholder_text="Nombre", width=180, height=35)
        self.nombre_entry.pack(side="left", padx=5)
        self.nombre_entry.bind("<Return>", lambda e: self.agregar_alumno())

        ctk.CTkButton(
            add_frame, text="➕ Agregar",
            command=self.agregar_alumno,
            width=120, height=35, fg_color=self.color_division
        ).pack(side="left", padx=15)

        # Buscador
        buscador_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, border_width=1, border_color=self.color_division)
        buscador_frame.pack(fill="x", pady=(0, 10))

        ctk.CTkLabel(
            buscador_frame, text="🔍 BUSCADOR:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=self.color_division
        ).pack(side="left", padx=15, pady=8)

        self.buscador_entry = ctk.CTkEntry(
            buscador_frame, placeholder_text="Buscar por apellido o nombre...",
            width=300, height=35
        )
        self.buscador_entry.pack(side="left", padx=10)
        self.buscador_entry.bind("<KeyRelease>", self.buscar_alumnos)

        ctk.CTkButton(
            buscador_frame, text="✖️ Limpiar",
            command=self.limpiar_busqueda,
            width=100, height=35, fg_color="#6c757d"
        ).pack(side="left", padx=10)

        # Tabla
        table_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, border_width=1, border_color=self.color_division)
        table_frame.pack(fill="both", expand=True, pady=(0, 10))

        canvas_frame = ctk.CTkFrame(table_frame)
        canvas_frame.pack(fill="both", expand=True, padx=10, pady=10)

        self.canvas = ctk.CTkCanvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.canvas.yview)

        self.scrollable_frame = ctk.CTkFrame(self.canvas)
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas_window = self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)
        self.canvas.bind("<Configure>",
                         lambda e: self.canvas.itemconfig(self.canvas_window, width=e.width))

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.canvas.bind("<MouseWheel>", self._on_mousewheel)
        self.scrollable_frame.bind("<MouseWheel>", self._on_mousewheel)

        # Headers
        headers_frame = ctk.CTkFrame(self.scrollable_frame)
        headers_frame.pack(fill="x")

        for i, (header, width) in enumerate(zip(
            ["ID", "Apellido", "Nombre", "Estado Hoy", "Faltas Totales", "✅ Presente", "❌ Ausente", ""],
            [50, 180, 180, 160, 120, 100, 100, 90]
        )):
            ctk.CTkLabel(
                headers_frame, text=header,
                font=ctk.CTkFont(size=13, weight="bold"),
                width=width, fg_color="#f0f0f0", corner_radius=5
            ).grid(row=0, column=i, padx=2, pady=2, sticky="ew")

        self.rows_frame = ctk.CTkFrame(self.scrollable_frame)
        self.rows_frame.pack(fill="x")

        # Panel inferior de control
        control_frame = ctk.CTkFrame(self.main_frame, corner_radius=15, fg_color="#fefce8", border_width=1)
        control_frame.pack(fill="x")

        btn_ctrl = ctk.CTkFrame(control_frame, fg_color="transparent")
        btn_ctrl.pack(pady=8)

        self.btn_guardar_asistencia = ctk.CTkButton(
            btn_ctrl, text="💾 GUARDAR LISTA",
            command=self.guardar_asistencia,
            width=200, height=40,
            fg_color="#10b981",
            font=ctk.CTkFont(size=13, weight="bold")
        )
        self.btn_guardar_asistencia.pack(side="left", padx=10)

        self.btn_eliminar = ctk.CTkButton(
            btn_ctrl, text="🗑 Eliminar Seleccionado",
            command=self.eliminar_alumno,
            width=180, height=40,
            fg_color="#b91c1c", state="disabled"
        )
        self.btn_eliminar.pack(side="left", padx=10)

        ctk.CTkButton(
            btn_ctrl, text="🔄 Refrescar",
            command=self.refrescar_tabla,
            width=120, height=40, fg_color="#6c757d"
        ).pack(side="left", padx=10)

        ctk.CTkLabel(
            control_frame,
            text="💡 Podés tomar lista cuantas veces quieras. Al guardar se sobreescribe el estado del día seleccionado.",
            font=ctk.CTkFont(size=11),
            text_color="#4d3e00"
        ).pack(pady=(0, 8))

        self.cargar_alumnos_con_botones()
        self.actualizar_estadisticas()

    # ── Helpers ─────────────────────────────────────────────────────────────

    def _on_mousewheel(self, event):
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def buscar_alumnos(self, event=None):
        self.filtro_actual = self.buscador_entry.get().strip().lower()
        self.cargar_alumnos_con_botones()
        self.buscador_entry.focus_set()

    def limpiar_busqueda(self):
        self.buscador_entry.delete(0, 'end')
        self.filtro_actual = ""
        self.cargar_alumnos_con_botones()

    # ── CRUD alumnos ────────────────────────────────────────────────────────

    def agregar_alumno(self):
        apellido = self.apellido_entry.get().strip()
        nombre = self.nombre_entry.get().strip()

        if not apellido or not nombre:
            messagebox.showwarning("Advertencia", "Completá todos los campos")
            return

        cursor = self.db.get_cursor()
        try:
            cursor.execute(
                "INSERT INTO alumnos (curso_id, apellido, nombre, fecha_registro, faltas_acumuladas) VALUES (?, ?, ?, ?, ?)",
                (self.curso_actual_id, apellido, nombre, datetime.now().date(), 0)
            )
            self.db.commit()
            self.apellido_entry.delete(0, 'end')
            self.nombre_entry.delete(0, 'end')
            self.cargar_alumnos_con_botones()
            self.actualizar_estadisticas()
            messagebox.showinfo("Éxito", f"Alumno '{apellido}, {nombre}' agregado")
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo agregar: {e}")
        finally:
            cursor.close()

    def eliminar_alumno(self):
        if not self.alumno_id_seleccionado:
            messagebox.showwarning("Advertencia", "Seleccioná un alumno")
            return

        cursor = self.db.get_cursor()
        cursor.execute(
            "SELECT apellido, nombre FROM alumnos WHERE id = ? AND curso_id = ?",
            (self.alumno_id_seleccionado, self.curso_actual_id)
        )
        alumno = cursor.fetchone()
        cursor.close()

        if alumno and messagebox.askyesno("Confirmar", f"¿Eliminar a {alumno[0]}, {alumno[1]}?"):
            cursor = self.db.get_cursor()
            try:
                cursor.execute("DELETE FROM alumnos WHERE id = ?", (self.alumno_id_seleccionado,))
                self.db.commit()
                self.alumno_id_seleccionado = None
                self.btn_eliminar.configure(state="disabled")
                self.cargar_alumnos_con_botones()
                self.actualizar_estadisticas()
                messagebox.showinfo("Éxito", "Alumno eliminado")
            except Exception as e:
                messagebox.showerror("Error", f"No se pudo eliminar: {e}")
            finally:
                cursor.close()

    # ── Asistencia ──────────────────────────────────────────────────────────

    def obtener_estado_hoy(self, alumno_id):
        cursor = self.db.get_cursor()
        cursor.execute(
            "SELECT estado FROM asistencias WHERE alumno_id = ? AND fecha = ?",
            (alumno_id, self.fecha_actual)
        )
        resultado = cursor.fetchone()
        cursor.close()
        return resultado[0] if resultado else "presente"

    def cambiar_estado_temporal(self, alumno_id, nuevo_estado):
        self.estados_temporales[alumno_id] = nuevo_estado
        self.cargar_alumnos_con_botones()

    def guardar_asistencia(self):
        if not self.estados_temporales:
            messagebox.showwarning("Advertencia", "No hay cambios para guardar")
            return

        cursor = self.db.get_cursor()
        try:
            cambios = 0
            for alumno_id, nuevo_estado in self.estados_temporales.items():
                cursor.execute(
                    "SELECT estado FROM asistencias WHERE alumno_id = ? AND fecha = ?",
                    (alumno_id, self.fecha_actual)
                )
                resultado = cursor.fetchone()
                estado_anterior = resultado[0] if resultado else "presente"

                # Sobreescribir — el último guardado es el que vale
                cursor.execute("""
                    INSERT INTO asistencias (alumno_id, fecha, estado, ultima_modificacion)
                    VALUES (?, ?, ?, CURRENT_TIMESTAMP)
                    ON CONFLICT(alumno_id, fecha) DO UPDATE SET
                        estado = excluded.estado,
                        ultima_modificacion = CURRENT_TIMESTAMP
                """, (alumno_id, self.fecha_actual, nuevo_estado))

                # Actualizar faltas solo si el estado cambió realmente
                if nuevo_estado != estado_anterior:
                    if nuevo_estado == "ausente" and estado_anterior == "presente":
                        cursor.execute(
                            "UPDATE alumnos SET faltas_acumuladas = faltas_acumuladas + 1 WHERE id = ?",
                            (alumno_id,)
                        )
                    elif nuevo_estado == "presente" and estado_anterior == "ausente":
                        cursor.execute(
                            "UPDATE alumnos SET faltas_acumuladas = MAX(0, faltas_acumuladas - 1) WHERE id = ?",
                            (alumno_id,)
                        )
                    cambios += 1

            self.db.commit()

            msg = (f"✅ Lista guardada — {cambios} cambio(s) registrado(s)"
                   if cambios > 0
                   else "Lista guardada (sin nuevos cambios respecto al estado anterior)")
            messagebox.showinfo("Guardado", msg)

            self.estados_temporales = {}
            self.cargar_alumnos_con_botones()
            self.actualizar_estadisticas()

        except Exception as e:
            messagebox.showerror("Error", f"No se pudo guardar: {e}")
        finally:
            cursor.close()

    # ── Tabla ───────────────────────────────────────────────────────────────
    def buscar_alumnos(self, event=None):
        self.filtro_actual = self.buscador_entry.get().strip().lower()
        print(f"DEBUG filtro: '{self.filtro_actual}'")
        self._recargar_solo_filas()

    def cargar_alumnos_con_botones(self):
        for widget in self.rows_frame.winfo_children():
            widget.destroy()

        cursor = self.db.get_cursor()
        query = """
            SELECT id, apellido, nombre, faltas_acumuladas
            FROM alumnos WHERE curso_id = ?
        """
        params = [self.curso_actual_id]

        if self.filtro_actual:
            query += " AND (LOWER(apellido) LIKE ? OR LOWER(nombre) LIKE ?)"
            params += [f"%{self.filtro_actual}%", f"%{self.filtro_actual}%"]

        query += " ORDER BY apellido COLLATE NOCASE ASC"
        cursor.execute(query, params)
        alumnos = cursor.fetchall()
        cursor.close()

        for alumno_id, apellido, nombre, faltas in alumnos:
            if alumno_id in self.estados_temporales:
                estado = self.estados_temporales[alumno_id]
                pendiente = True
            else:
                estado = self.obtener_estado_hoy(alumno_id)
                pendiente = False

            if pendiente:
                color_fondo = "#fef9c3" if estado == "presente" else "#fde8d0"
            else:
                color_fondo = "#fee2e2" if estado == "ausente" else "transparent"

            row = ctk.CTkFrame(self.rows_frame, fg_color=color_fondo)
            row.pack(fill="x", pady=1)

            ctk.CTkLabel(row, text=str(alumno_id), width=50).grid(row=0, column=0, padx=2, pady=5)
            ctk.CTkLabel(row, text=apellido, width=180, anchor="w").grid(row=0, column=1, padx=2, pady=5)
            ctk.CTkLabel(row, text=nombre, width=180, anchor="w").grid(row=0, column=2, padx=2, pady=5)

            estado_txt = ("✅ Presente" if estado == "presente" else "❌ Ausente") + (" ⏳" if pendiente else "")
            ctk.CTkLabel(
                row, text=estado_txt, width=160,
                fg_color="#d1fae5" if estado == "presente" else "#fee2e2",
                corner_radius=10
            ).grid(row=0, column=3, padx=2, pady=5)

            ctk.CTkLabel(
                row, text=str(faltas), width=120,
                font=ctk.CTkFont(weight="bold"),
                fg_color="#fecaca" if faltas > 0 else "transparent",
                corner_radius=10
            ).grid(row=0, column=4, padx=2, pady=5)

            ctk.CTkButton(
                row, text="✅ Presente", width=90, height=30,
                fg_color="#059669" if estado == "presente" else "#10b981",
                hover_color="#059669",
                command=lambda aid=alumno_id: self.cambiar_estado_temporal(aid, "presente")
            ).grid(row=0, column=5, padx=2, pady=5)

            ctk.CTkButton(
                row, text="❌ Ausente", width=90, height=30,
                fg_color="#dc2626" if estado == "ausente" else "#ef4444",
                hover_color="#dc2626",
                command=lambda aid=alumno_id: self.cambiar_estado_temporal(aid, "ausente")
            ).grid(row=0, column=6, padx=2, pady=5)

            es_sel = self.alumno_id_seleccionado == alumno_id
            ctk.CTkButton(
                row, text="✔ Sel." if es_sel else "Seleccionar",
                width=85, height=30,
                fg_color="#4338ca" if es_sel else "#6c757d",
                command=lambda aid=alumno_id: self.seleccionar_alumno(aid)
            ).grid(row=0, column=7, padx=2, pady=5)

    def seleccionar_alumno(self, alumno_id):
        if self.alumno_id_seleccionado == alumno_id:
            self.alumno_id_seleccionado = None
            self.btn_eliminar.configure(state="disabled")
        else:
            self.alumno_id_seleccionado = alumno_id
            self.btn_eliminar.configure(state="normal")
        self.cargar_alumnos_con_botones()

    def refrescar_tabla(self):
        self.estados_temporales = {}
        self.alumno_id_seleccionado = None
        self.btn_eliminar.configure(state="disabled")
        self.cargar_alumnos_con_botones()
        self.actualizar_estadisticas()

    def contar_total_ausencias(self):
        cursor = self.db.get_cursor()
        cursor.execute(
            "SELECT SUM(faltas_acumuladas) FROM alumnos WHERE curso_id = ?",
            (self.curso_actual_id,)
        )
        resultado = cursor.fetchone()
        cursor.close()
        return resultado[0] if resultado[0] else 0

    def actualizar_estadisticas(self):
        ausencias = self.contar_total_ausencias()
        self.ausencias_label.configure(text=f"📊 Ausencias totales acumuladas: {ausencias}")
def _recargar_solo_filas(self):
    """Recarga solo las filas de la tabla sin tocar el buscador"""
    for widget in self.rows_frame.winfo_children():
        widget.destroy()

    cursor = self.db.get_cursor()
    query = """
        SELECT id, apellido, nombre, faltas_acumuladas
        FROM alumnos WHERE curso_id = ?
    """
    params = [self.curso_actual_id]

    if self.filtro_actual:
        query += " AND (LOWER(apellido) LIKE ? OR LOWER(nombre) LIKE ?)"
        params += [f"%{self.filtro_actual}%", f"%{self.filtro_actual}%"]

    query += " ORDER BY apellido COLLATE NOCASE ASC"
    cursor.execute(query, params)
    alumnos = cursor.fetchall()
    cursor.close()

    for alumno_id, apellido, nombre, faltas in alumnos:
        if alumno_id in self.estados_temporales:
            estado = self.estados_temporales[alumno_id]
            pendiente = True
        else:
            estado = self.obtener_estado_hoy(alumno_id)
            pendiente = False

        if pendiente:
            color_fondo = "#fef9c3" if estado == "presente" else "#fde8d0"
        else:
            color_fondo = "#fee2e2" if estado == "ausente" else "transparent"

        row = ctk.CTkFrame(self.rows_frame, fg_color=color_fondo)
        row.pack(fill="x", pady=1)

        ctk.CTkLabel(row, text=str(alumno_id), width=50).grid(row=0, column=0, padx=2, pady=5)
        ctk.CTkLabel(row, text=apellido, width=180, anchor="w").grid(row=0, column=1, padx=2, pady=5)
        ctk.CTkLabel(row, text=nombre, width=180, anchor="w").grid(row=0, column=2, padx=2, pady=5)

        estado_txt = ("✅ Presente" if estado == "presente" else "❌ Ausente") + (" ⏳" if pendiente else "")
        ctk.CTkLabel(
            row, text=estado_txt, width=160,
            fg_color="#d1fae5" if estado == "presente" else "#fee2e2",
            corner_radius=10
        ).grid(row=0, column=3, padx=2, pady=5)

        ctk.CTkLabel(
            row, text=str(faltas), width=120,
            font=ctk.CTkFont(weight="bold"),
            fg_color="#fecaca" if faltas > 0 else "transparent",
            corner_radius=10
        ).grid(row=0, column=4, padx=2, pady=5)

        ctk.CTkButton(
            row, text="✅ Presente", width=90, height=30,
            fg_color="#059669" if estado == "presente" else "#10b981",
            hover_color="#059669",
            command=lambda aid=alumno_id: self.cambiar_estado_temporal(aid, "presente")
        ).grid(row=0, column=5, padx=2, pady=5)

        ctk.CTkButton(
            row, text="❌ Ausente", width=90, height=30,
            fg_color="#dc2626" if estado == "ausente" else "#ef4444",
            hover_color="#dc2626",
            command=lambda aid=alumno_id: self.cambiar_estado_temporal(aid, "ausente")
        ).grid(row=0, column=6, padx=2, pady=5)

        es_sel = self.alumno_id_seleccionado == alumno_id
        ctk.CTkButton(
            row, text="✔ Sel." if es_sel else "Seleccionar",
            width=85, height=30,
            fg_color="#4338ca" if es_sel else "#6c757d",
            command=lambda aid=alumno_id: self.seleccionar_alumno(aid)
        ).grid(row=0, column=7, padx=2, pady=5)

    # Devolver el foco al buscador para seguir escribiendo
    self.buscador_entry.focus_set()

if __name__ == "__main__":
    print("=" * 60)
    print("   SISTEMA DE ASISTENCIA ESCOLAR - SECUNDARIA")
    print("=" * 60)
    print("\n📌 CURSOS:")
    print("   🎓 ESBT: 1ºA, 1ºB, 2ºA, 2ºB, 3ºA, 3ºB")
    print("   🎯 ESOT: 4ºA, 4ºB, 5ºU, 6ºU, 7ºU")
    print("\n📌 USO:")
    print("   - La fecha se detecta automáticamente (hoy)")
    print("   - Usá ◀ ▶ para cambiar de día o el calendario para ir a cualquier fecha")
    print("   - Podés tomar lista cuantas veces al día (se sobreescribe el estado)")
    print("   - Presioná 'GUARDAR LISTA' para confirmar\n")

    app = App()
    app.mainloop()