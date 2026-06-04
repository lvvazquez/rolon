# cargar_alumnos_7U.py
# Ejecutá este script UNA SOLA VEZ para cargar los alumnos de 7ºU
# Debe estar en la misma carpeta que asistencia_escolar.db

import sqlite3
from datetime import date

DB_PATH = "asistencia_escolar.db"

alumnos = [
    ("ACUÑA",               "Alan Alex"),
    ("ALARCON AGUIRRE",     "Gonzalo Adrián"),
    ("ALVAREZ CIGNONI",     "Agustin"),
    ("ARCE",                "Santiago Mateo"),
    ("ARZAMENDIA",          "Patricio Alejandro"),
    ("BILLORDO",            "Emiliano Gabriel"),
    ("BORDON",              "Eva Aime"),
    ("BULJUBASICH",         "Valentino Gabriel"),
    ("CALDERON",            "Maxima Nicole"),
    ("CALLE",               "Sebastián Alejandro"),
    ("CASTILLO ROSSI",      "Fiamma Narela"),
    ("De los SANTOS COSSARI", "Santiago Máximo"),
    ("DOPAZO MALDONADO",    "Lourdes Abril"),
    ("DUARTE",              "Santiago Gael"),
    ("FARFAN",              "Alex Agustin Fabrizio"),
    ("FARIÑA",              "Thiago Ezequiel"),
    ("GALEANO DIAS",        "Lautaro Gabriel"),
    ("JIMENEZ",             "Ramiro Nicolas"),
    ("LESCANO",             "Leandro Manuel"),
    ("MENDEZ",              "Cristal Jazmin"),
    ("MOREYRA",             "Mariano Ezequiel"),
    ("MURATORE",            "Thomas"),
    ("NUÑEZ MALDONADO",     "Lautaro Jose"),
    ("ORTIZ",               "Ignacio Agustín"),
    ("RIOS",                "Mia Victoria"),
    ("RODRIGUEZ",           "Cristian Sebastian"),
    ("RODRIGUEZ",           "Joaquín Elías"),
    ("ROIS",                "Juan Cruz"),
    ("SUAREZ",              "Alan Nicolás"),
    ("SZTYBEL AVALOS",      "Joaquín Nahuel"),
    ("VAZQUEZ",             "Lucas Valentín"),
    ("VALENZUELA",          "Thomas Santino"),
    ("VILARIÑO MILIN",      "Victorio"),
    ("ZELARAYAN MORALES",   "Joaquin Alessandro"),
]

def main():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Buscar el ID del curso 7ºU
    cursor.execute("SELECT id FROM cursos WHERE nombre = '7ºU'")
    resultado = cursor.fetchone()

    if not resultado:
        print("❌ No se encontró el curso '7ºU'. Asegurate de haber ejecutado el sistema al menos una vez.")
        conn.close()
        return

    curso_id = resultado[0]
    print(f"✅ Curso 7ºU encontrado (ID: {curso_id})")
    print("-" * 50)

    hoy = date.today()
    insertados = 0
    omitidos = 0

    for apellido, nombre in alumnos:
        cursor.execute(
            "SELECT id FROM alumnos WHERE curso_id = ? AND LOWER(apellido) = LOWER(?) AND LOWER(nombre) = LOWER(?)",
            (curso_id, apellido, nombre)
        )
        if cursor.fetchone():
            print(f"  ⚠️  Ya existe: {apellido}, {nombre}")
            omitidos += 1
        else:
            cursor.execute(
                "INSERT INTO alumnos (curso_id, apellido, nombre, fecha_registro, faltas_acumuladas) VALUES (?, ?, ?, ?, 0)",
                (curso_id, apellido, nombre, hoy)
            )
            print(f"  ✅ Agregado: {apellido}, {nombre}")
            insertados += 1

    conn.commit()
    conn.close()

    print("-" * 50)
    print(f"\n🎉 Listo! Insertados: {insertados} | Ya existían: {omitidos}")
    print(f"   Total alumnos procesados: {insertados + omitidos}/{len(alumnos)}")

if __name__ == "__main__":
    main()