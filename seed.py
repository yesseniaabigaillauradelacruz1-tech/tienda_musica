"""
Script para poblar la base de datos con datos de ejemplo.
Ejecutar DESPUÉS de aplicar las migraciones:

    flask --app app db upgrade
    python seed.py
"""

from app import app, db, Artista, Album

ARTISTAS = [
    {"nombre": "Soda Stereo", "genero": "Rock", "pais": "Argentina", "activo": False},
    {"nombre": "Café Tacvba", "genero": "Rock Alternativo", "pais": "México", "activo": True},
    {"nombre": "Los Jaivas", "genero": "Rock Andino", "pais": "Chile", "activo": True},
    {"nombre": "Juanes", "genero": "Pop Rock", "pais": "Colombia", "activo": True},
]

ALBUMS = [
    # Soda Stereo (id esperado: 1)
    {"titulo": "Nada Personal", "anio": 1985, "precio": 18.99, "stock": 12, "formato": "Vinilo", "artista_idx": 0},
    {"titulo": "Signos", "anio": 1986, "precio": 15.50, "stock": 8, "formato": "CD", "artista_idx": 0},
    {"titulo": "Dynamo", "anio": 1992, "precio": 20.00, "stock": 5, "formato": "CD", "artista_idx": 0},
    # Café Tacvba
    {"titulo": "Café Tacvba", "anio": 1992, "precio": 16.00, "stock": 10, "formato": "CD", "artista_idx": 1},
    {"titulo": "Re", "anio": 1994, "precio": 22.00, "stock": 15, "formato": "Vinilo", "artista_idx": 1},
    # Los Jaivas
    {"titulo": "Alturas de Macchu Picchu", "anio": 1981, "precio": 25.00, "stock": 6, "formato": "Vinilo", "artista_idx": 2},
    # Juanes
    {"titulo": "Un Día Normal", "anio": 2002, "precio": 12.99, "stock": 20, "formato": "CD", "artista_idx": 3},
    {"titulo": "Mi Sangre", "anio": 2004, "precio": 13.50, "stock": 18, "formato": "Digital", "artista_idx": 3},
]

with app.app_context():
    # Limpiar tablas
    db.session.query(Album).delete()
    db.session.query(Artista).delete()
    db.session.commit()

    # Insertar artistas
    artistas_creados = []
    for datos in ARTISTAS:
        a = Artista(**datos)
        db.session.add(a)
        artistas_creados.append(a)
    db.session.flush()  # obtener IDs antes del commit

    # Insertar álbumes
    for datos in ALBUMS:
        idx = datos.pop("artista_idx")
        album = Album(**datos, artista_id=artistas_creados[idx].id)
        db.session.add(album)

    db.session.commit()

    total_artistas = Artista.query.count()
    total_albums = Album.query.count()
    print(f"✅ Seed completado: {total_artistas} artistas, {total_albums} álbumes")
