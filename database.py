# ======================================================
# ARCHIVO: database.py
# FUNCIÓN:
# Crear y conectar la base de datos
# ======================================================

import sqlite3

# Conectar base de datos
def conectar():
    conexion = sqlite3.connect("trayectorias.db")
    return conexion

# Crear tablas
def crear_tablas():

    conexion = conectar()
    cursor = conexion.cursor()

    # =========================
    # TABLA ALUMNOS
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS alumnos(
        id_alumno INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        curso TEXT NOT NULL,
        faltas INTEGER DEFAULT 0
    )
    """)

    # =========================
    # TABLA PROFESORES
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS profesores(
        id_profesor INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL
    )
    """)

    # =========================
    # TABLA MATERIAS
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS materias(
        id_materia INTEGER PRIMARY KEY AUTOINCREMENT,
        nombre TEXT NOT NULL,
        tipo TEXT NOT NULL,
        importancia TEXT NOT NULL,
        max_alumnos INTEGER
    )
    """)

    # =========================
    # TABLA HISTORIAL
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS historial_academico(
        id_historial INTEGER PRIMARY KEY AUTOINCREMENT,
        id_alumno INTEGER,
        id_materia INTEGER,
        anio INTEGER,
        nota_final REAL,
        estado TEXT,

        FOREIGN KEY(id_alumno) REFERENCES alumnos(id_alumno),
        FOREIGN KEY(id_materia) REFERENCES materias(id_materia)
    )
    """)

    # =========================
    # TABLA RECOMENDACIONES
    # =========================
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS recomendaciones(
        id_recomendacion INTEGER PRIMARY KEY AUTOINCREMENT,
        id_alumno INTEGER,
        id_materia INTEGER,
        recomendacion TEXT,

        FOREIGN KEY(id_alumno) REFERENCES alumnos(id_alumno),
        FOREIGN KEY(id_materia) REFERENCES materias(id_materia)
    )
    """)

    conexion.commit()
    conexion.close()

    print("Base de datos creada correctamente")