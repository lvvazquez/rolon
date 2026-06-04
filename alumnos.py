
# alumnos.py

# ======================================================
# ARCHIVO: alumnos.py
# FUNCIÓN:
# Gestionar alumnos
# ======================================================

from database import conectar

# ======================================================
# AGREGAR ALUMNO
# ======================================================

def agregar_alumno(nombre, curso, faltas=0):

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute('''
    INSERT INTO alumnos(nombre, curso, faltas)
    VALUES (?, ?, ?)
    ''', (nombre, curso, faltas))

    conexion.commit()
    conexion.close()

    print("Alumno agregado correctamente")

# ======================================================
# MOSTRAR ALUMNOS
# ======================================================

def mostrar_alumnos():

    conexion = conectar()
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM alumnos")

    alumnos = cursor.fetchall()

    conexion.close()

    for alumno in alumnos:
        print(alumno)