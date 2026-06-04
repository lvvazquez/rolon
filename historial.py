# historial.py
# ======================================================
# ARCHIVO: historial.py
# FUNCIÓN:
# Guardar notas e historial académico
# ======================================================

from database import conectar

# ======================================================
# AGREGAR HISTORIAL
# ======================================================

def agregar_historial(id_alumno, id_materia, anio, nota_final):

    conexion = conectar()
    cursor = conexion.cursor()

    # Verifica automáticamente si aprobó o desaprobó
    if nota_final >= 7:
        estado = "Aprobada"
    else:
        estado = "Desaprobada"

    cursor.execute('''
    INSERT INTO historial_academico(
        id_alumno,
        id_materia,
        anio,
        nota_final,
        estado
    )
    VALUES (?, ?, ?, ?, ?)
    ''', (id_alumno, id_materia, anio, nota_final, estado))

    conexion.commit()
    conexion.close()

    print("Historial agregado correctamente")
