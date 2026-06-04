# ======================================================
# ARCHIVO: main.py
# FUNCIÓN:
# Iniciar todo el sistema
# ======================================================

# ==========================================
# IMPORTAR FUNCIONES
# ==========================================

from database import crear_tablas, conectar

# ==========================================
# CREAR BASE DE DATOS
# ==========================================

crear_tablas()

# ==========================================
# CARGAR DATOS INICIALES
# (Solo si las tablas están vacías)
# ==========================================

conexion = conectar()
cursor = conexion.cursor()

# ==========================================
# VERIFICAR SI YA EXISTEN ALUMNOS
# ==========================================

cursor.execute("SELECT COUNT(*) FROM alumnos")
cantidad_alumnos = cursor.fetchone()[0]

# ==========================================
# SI NO HAY DATOS, CARGA EJEMPLOS
# ==========================================

if cantidad_alumnos == 0:

    # =========================
    # ALUMNOS
    # =========================

    cursor.execute("""
    INSERT INTO alumnos(nombre, curso, faltas)
    VALUES
    ('Juan Pérez', '4to A', 10),
    ('Lucas Gómez', '5to B', 22)
    """)

    # =========================
    # MATERIAS
    # =========================

    cursor.execute("""
    INSERT INTO materias(nombre, tipo, importancia, max_alumnos)
    VALUES
    ('Matemática', 'Teórica', 'Alta', 30),
    ('Laboratorio de Programación', 'Laboratorio', 20),
    ('Taller de Electrónica', 'Taller', 'Alta', 15)
    """)

    # =========================
    # PROFESORES
    # =========================

    cursor.execute("""
    INSERT INTO profesores(nombre)
    VALUES
    ('Carlos Rodríguez'),
    ('Ana Fernández')
    """)

    # =========================
    # HISTORIAL ACADÉMICO
    # =========================

    cursor.execute("""
    INSERT INTO historial_academico(
        id_alumno,
        id_materia,
        anio,
        nota_final,
        estado
    )
    VALUES

    (1, 1, 2023, 8, 'Aprobada'),
    (1, 1, 2024, 9, 'Aprobada'),
    (1, 1, 2025, 5, 'Desaprobada'),

    (2, 3, 2023, 4, 'Desaprobada'),
    (2, 3, 2024, 3, 'Desaprobada'),
    (2, 3, 2025, 2, 'Desaprobada')
    """)

    print("Datos de prueba cargados correctamente")

# ==========================================
# GUARDAR CAMBIOS
# ==========================================

conexion.commit()
conexion.close()

# ==========================================
# ABRIR INTERFAZ GRÁFICA
# ==========================================

import interfaz