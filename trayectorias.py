# ======================================================
# ARCHIVO: trayectorias.py
# FUNCIÓN:
# Analizar trayectorias pedagógicas
# ======================================================

from database import conectar

def analizar_trayectoria(id_alumno, id_materia):

    conexion = conectar()
    cursor = conexion.cursor()

    # =========================
    # FALTAS DEL ALUMNO
    # =========================
    cursor.execute("""
    SELECT faltas
    FROM alumnos
    WHERE id_alumno = ?
    """, (id_alumno,))

    faltas = cursor.fetchone()[0]

    # =========================
    # DATOS DE LA MATERIA
    # =========================
    cursor.execute("""
    SELECT tipo, importancia
    FROM materias
    WHERE id_materia = ?
    """, (id_materia,))

    materia = cursor.fetchone()

    tipo_materia = materia[0]
    importancia = materia[1]

    # =========================
    # HISTORIAL DEL ALUMNO
    # =========================
    cursor.execute("""
    SELECT nota_final
    FROM historial_academico
    WHERE id_alumno = ?
    AND id_materia = ?
    ORDER BY anio ASC
    """, (id_alumno, id_materia))

    historial = cursor.fetchall()

    notas = [nota[0] for nota in historial]

    ultima_nota = notas[-1]

    # =========================
    # CONTAR BUENAS NOTAS
    # =========================
    buenas_notas = 0

    for nota in notas[:-1]:
        if nota >= 7:
            buenas_notas += 1

    # =========================
    # REGLAS DEL SISTEMA
    # =========================

    # Más de 21 faltas
    if faltas > 21:
        recomendacion = "Debe intensificar/rendir por inasistencias"

    # Buen historial
    elif buenas_notas >= 2 and ultima_nota >= 4:
        recomendacion = "Intensificar"

    # Talleres y laboratorios
    elif tipo_materia in ["Taller", "Laboratorio"] and ultima_nota < 6:
        recomendacion = "Recursar"

    # Materias importantes
    elif importancia == "Alta" and ultima_nota < 4:
        recomendacion = "Recursar"

    else:
        recomendacion = "Evaluar caso"

    # =========================
    # GUARDAR RECOMENDACIÓN
    # =========================
    cursor.execute("""
    INSERT INTO recomendaciones(
        id_alumno,
        id_materia,
        recomendacion
    )
    VALUES (?, ?, ?)
    """, (id_alumno, id_materia, recomendacion))

    conexion.commit()
    conexion.close()

    return recomendacion