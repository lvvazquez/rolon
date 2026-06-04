# ======================================================
# ARCHIVO: interfaz.py
# FUNCIÓN:
# Interfaz gráfica completa del sistema
# ======================================================

import tkinter as tk
from tkinter import ttk
from tkinter import messagebox

from database import conectar, crear_tablas
from trayectorias import analizar_trayectoria

# ======================================================
# CREAR BASE DE DATOS
# ======================================================

crear_tablas()

# ======================================================
# VENTANA PRINCIPAL
# ======================================================

ventana = tk.Tk()

ventana.title("Sistema de Trayectorias Pedagógicas")
ventana.geometry("1100x700")
ventana.resizable(False, False)

# ======================================================
# FUNCIONES
# ======================================================

# ======================================================
# AGREGAR ALUMNO
# ======================================================

def agregar_alumno():

    nombre = entry_nombre.get().strip()
    curso_numero = entry_curso.get().strip()
    division = combo_division.get()

    # ==========================================
    # VALIDAR NOMBRE
    # ==========================================

    if not nombre.replace(" ", "").isalpha():

        messagebox.showerror(
            "Error",
            "El nombre no puede contener números"
        )
        return

    # ==========================================
    # VALIDAR CURSO
    # ==========================================

    if not curso_numero.isdigit():

        messagebox.showerror(
            "Error",
            "El curso debe ser numérico"
        )
        return

    curso_numero = int(curso_numero)

    # ==========================================
    # VALIDAR CURSO ENTRE 1 Y 7
    # ==========================================

    if curso_numero < 1 or curso_numero > 7:

        messagebox.showerror(
            "Error",
            "El curso debe estar entre 1 y 7"
        )
        return

    # ==========================================
    # VALIDAR DIVISIÓN
    # ==========================================

    if curso_numero >= 5 and division != "U":

        messagebox.showerror(
            "Error",
            "De 5to a 7mo solo existe división U"
        )
        return

    # ==========================================
    # FORMATEAR CURSO
    # ==========================================

    curso = f"{curso_numero}to {division}"

    faltas = entry_faltas.get().strip()

    # ==========================================
    # VALIDAR FALTAS
    # ==========================================

    if not faltas.isdigit():

        messagebox.showerror(
            "Error",
            "Las faltas deben ser numéricas"
        )
        return

    faltas = int(faltas)

    # ==========================================
    # GUARDAR EN BASE DE DATOS
    # ==========================================

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
    INSERT INTO alumnos(nombre, curso, faltas)
    VALUES (?, ?, ?)
    """, (nombre, curso, faltas))

    conexion.commit()
    conexion.close()

    messagebox.showinfo(
        "Éxito",
        "Alumno agregado correctamente"
    )

    mostrar_alumnos()
    limpiar_campos()

# ======================================================
# MOSTRAR ALUMNOS
# ======================================================

def mostrar_alumnos():

    for fila in tabla.get_children():
        tabla.delete(fila)

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM alumnos")

    alumnos = cursor.fetchall()

    conexion.close()

    for alumno in alumnos:

        # ==========================================
        # CONTROL DE INASISTENCIAS
        # ==========================================

        if alumno[3] > 21:
            estado = "Debe intensificar/rendir"
        else:
            estado = "Regular"

        tabla.insert(
            "",
            tk.END,
            values=(
                alumno[0],
                alumno[1],
                alumno[2],
                alumno[3],
                estado
            )
        )

# ======================================================
# SELECCIONAR ALUMNO
# ======================================================

def seleccionar(event):

    seleccionado = tabla.focus()

    datos = tabla.item(seleccionado, "values")

    if datos:

        entry_id.delete(0, tk.END)
        entry_nombre.delete(0, tk.END)
        entry_curso.delete(0, tk.END)
        entry_faltas.delete(0, tk.END)

        entry_id.insert(0, datos[0])
        entry_nombre.insert(0, datos[1])

        # ==========================================
        # SEPARAR CURSO Y DIVISIÓN
        # ==========================================

        partes = datos[2].split()

        curso = partes[0].replace("to", "")
        division = partes[1]

        entry_curso.insert(0, curso)

        combo_division.set(division)

        entry_faltas.insert(0, datos[3])

# ======================================================
# MODIFICAR ALUMNO
# ======================================================

def modificar_alumno():

    id_alumno = entry_id.get()

    nombre = entry_nombre.get().strip()
    curso_numero = entry_curso.get().strip()
    division = combo_division.get()

    # ==========================================
    # VALIDAR NOMBRE
    # ==========================================

    if not nombre.replace(" ", "").isalpha():

        messagebox.showerror(
            "Error",
            "El nombre no puede contener números"
        )
        return

    # ==========================================
    # VALIDAR CURSO
    # ==========================================

    if not curso_numero.isdigit():

        messagebox.showerror(
            "Error",
            "El curso debe ser numérico"
        )
        return

    curso_numero = int(curso_numero)

    # ==========================================
    # VALIDAR DIVISIÓN
    # ==========================================

    if curso_numero >= 5 and division != "U":

        messagebox.showerror(
            "Error",
            "De 5to a 7mo solo existe división U"
        )
        return

    curso = f"{curso_numero}to {division}"

    faltas = entry_faltas.get()

    if not faltas.isdigit():

        messagebox.showerror(
            "Error",
            "Las faltas deben ser numéricas"
        )
        return

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
    UPDATE alumnos
    SET nombre = ?, curso = ?, faltas = ?
    WHERE id_alumno = ?
    """, (
        nombre,
        curso,
        faltas,
        id_alumno
    ))

    conexion.commit()
    conexion.close()

    messagebox.showinfo(
        "Éxito",
        "Alumno modificado correctamente"
    )

    mostrar_alumnos()
    limpiar_campos()

# ======================================================
# ELIMINAR ALUMNO
# ======================================================

def eliminar_alumno():

    id_alumno = entry_id.get()

    if id_alumno == "":

        messagebox.showerror(
            "Error",
            "Seleccionar alumno"
        )
        return

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
    DELETE FROM alumnos
    WHERE id_alumno = ?
    """, (id_alumno,))

    conexion.commit()
    conexion.close()

    messagebox.showinfo(
        "Éxito",
        "Alumno eliminado"
    )

    mostrar_alumnos()
    limpiar_campos()

# ======================================================
# LIMPIAR CAMPOS
# ======================================================

def limpiar_campos():

    entry_id.delete(0, tk.END)
    entry_nombre.delete(0, tk.END)
    entry_curso.delete(0, tk.END)
    entry_faltas.delete(0, tk.END)

    combo_division.current(0)

# ======================================================
# ANALIZAR TRAYECTORIA
# ======================================================

def analizar():

    id_alumno = entry_id.get()

    if id_alumno == "":

        messagebox.showerror(
            "Error",
            "Seleccionar alumno"
        )
        return

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("""
    SELECT DISTINCT id_materia
    FROM historial_academico
    WHERE id_alumno = ?
    """, (id_alumno,))

    materias = cursor.fetchall()

    texto_resultado.delete("1.0", tk.END)

    for materia in materias:

        recomendacion = analizar_trayectoria(
            id_alumno,
            materia[0]
        )

        texto_resultado.insert(
            tk.END,
            f"Materia ID {materia[0]} -> {recomendacion}\n"
        )

    conexion.close()

# ======================================================
# TÍTULO
# ======================================================

titulo = tk.Label(
    ventana,
    text="Sistema de Trayectorias Pedagógicas",
    font=("Arial", 22, "bold")
)

titulo.pack(pady=15)

# ======================================================
# FRAME FORMULARIO
# ======================================================

frame = tk.Frame(ventana)
frame.pack(pady=10)

# ======================================================
# ID
# ======================================================

tk.Label(frame, text="ID").grid(row=0, column=0, padx=10, pady=5)

entry_id = tk.Entry(frame)
entry_id.grid(row=0, column=1)

# ======================================================
# NOMBRE
# ======================================================

tk.Label(frame, text="Nombre").grid(row=1, column=0, padx=10, pady=5)

entry_nombre = tk.Entry(frame)
entry_nombre.grid(row=1, column=1)

# ======================================================
# CURSO
# ======================================================

tk.Label(frame, text="Curso").grid(row=2, column=0, padx=10, pady=5)

entry_curso = tk.Entry(frame)
entry_curso.grid(row=2, column=1)

# ======================================================
# DIVISIÓN
# ======================================================

tk.Label(frame, text="División").grid(row=3, column=0, padx=10, pady=5)

combo_division = ttk.Combobox(
    frame,
    values=["A", "B", "U"],
    state="readonly"
)

combo_division.grid(row=3, column=1)

combo_division.current(0)

# ======================================================
# FALTAS
# ======================================================

tk.Label(frame, text="Faltas").grid(row=4, column=0, padx=10, pady=5)

entry_faltas = tk.Entry(frame)
entry_faltas.grid(row=4, column=1)

# ======================================================
# BOTONES
# ======================================================

frame_botones = tk.Frame(ventana)
frame_botones.pack(pady=20)

btn_agregar = tk.Button(
    frame_botones,
    text="Agregar Alumno",
    width=18,
    command=agregar_alumno
)

btn_agregar.grid(row=0, column=0, padx=5)

btn_modificar = tk.Button(
    frame_botones,
    text="Modificar Alumno",
    width=18,
    command=modificar_alumno
)

btn_modificar.grid(row=0, column=1, padx=5)

btn_eliminar = tk.Button(
    frame_botones,
    text="Eliminar Alumno",
    width=18,
    command=eliminar_alumno
)

btn_eliminar.grid(row=0, column=2, padx=5)

btn_analizar = tk.Button(
    frame_botones,
    text="Analizar Trayectoria",
    width=18,
    command=analizar
)

btn_analizar.grid(row=0, column=3, padx=5)

# ======================================================
# TABLA
# ======================================================

columnas = (
    "ID",
    "Nombre",
    "Curso",
    "Faltas",
    "Estado"
)

tabla = ttk.Treeview(
    ventana,
    columns=columnas,
    show="headings",
    height=12
)

for col in columnas:

    tabla.heading(col, text=col)
    tabla.column(col, width=180)

tabla.pack(pady=20)

# Evento selección
tabla.bind("<<TreeviewSelect>>", seleccionar)

# ======================================================
# RESULTADOS
# ======================================================

texto_resultado = tk.Text(
    ventana,
    width=90,
    height=10
)

texto_resultado.pack(pady=10)

# ======================================================
# MOSTRAR ALUMNOS
# ======================================================

mostrar_alumnos()

# ======================================================
# INICIAR PROGRAMA
# ======================================================

ventana.mainloop()