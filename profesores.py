# profesores.py
# ======================================================
# ARCHIVO: profesores.py
# FUNCIÓN:
# Gestionar profesores
# ======================================================

from database import conectar

# ======================================================
# AGREGAR PROFESOR
# ======================================================

def agregar_profesor(nombre):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute('''
    INSERT INTO profesores(nombre)
    VALUES (?)
    ''', (nombre,))

    conexion.commit()
    conexion.close()

    print("Profesor agregado correctamente")