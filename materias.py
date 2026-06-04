# materias.py
# ======================================================
# ARCHIVO: materias.py
# FUNCIÓN:
# Gestionar materias
# ======================================================

from database import conectar

# ======================================================
# AGREGAR MATERIA
# ======================================================

def agregar_materia(nombre, tipo, importancia, max_alumnos):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute('''
    INSERT INTO materias(nombre, tipo, importancia, max_alumnos)
    VALUES (?, ?, ?, ?)
    ''', (nombre, tipo, importancia, max_alumnos))

    conexion.commit()
    conexion.close()

    print("Materia agregada correctamente")
