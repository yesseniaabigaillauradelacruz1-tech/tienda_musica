# 🎵 Tienda de Música API — Flask + SQLAlchemy + Flask-Migrate

API REST de una tienda de música con dos tablas relacionadas: **Artistas** y **Álbumes**.

---

## 🗂 Estructura del proyecto

```
tienda_musica/
├── app.py            ← Modelos, rutas y configuración Flask
├── seed.py           ← Script para poblar la BD con datos de ejemplo
├── requirements.txt  ← Dependencias
├── migrations/       ← Generado automáticamente por Flask-Migrate
└── instance/
    └── tienda_musica.db ← Base de datos SQLite (generada en ejecución)
```

---

## 🗃 Modelos y relación

```
┌──────────────────────────┐        ┌──────────────────────────────┐
│         artistas         │        │           albums             │
├──────────────────────────┤        ├──────────────────────────────┤
│ id (PK)                  │◄──┐    │ id (PK)                      │
│ nombre       VARCHAR     │   └────│ artista_id (FK)              │
│ genero       VARCHAR     │        │ titulo       VARCHAR         │
│ pais         VARCHAR     │        │ anio         INTEGER         │
│ activo       BOOLEAN     │        │ precio       FLOAT           │
│ creado_en    DATETIME    │        │ stock        INTEGER         │
└──────────────────────────┘        │ formato      VARCHAR         │
                                    │ creado_en    DATETIME        │
                                    └──────────────────────────────┘
```

Un **Artista** puede tener muchos **Álbumes** (1-N).  
Al eliminar un artista se eliminan todos sus álbumes en cascada.

---

## 🚀 Puesta en marcha

### 1. Instalar dependencias
```bash
pip install -r requirements.txt
```

### 2. Inicializar las migraciones (primera vez)
```bash
flask --app app db init
flask --app app db migrate -m "tablas iniciales: artistas y albums"
flask --app app db upgrade
```

### 3. Poblar con datos de ejemplo (opcional)
```bash
python seed.py
```

### 4. Ejecutar el servidor
```bash
flask --app app run --debug
```
Servidor disponible en → **http://127.0.0.1:5000**

---

## 🔄 Flujo de Flask-Migrate

| Situación                     | Comando                                        |
|-------------------------------|------------------------------------------------|
| Primera vez                   | `flask --app app db init`                      |
| Añadir/modificar un modelo    | `flask --app app db migrate -m "descripción"`  |
| Aplicar cambios a la BD       | `flask --app app db upgrade`                   |
| Revertir última migración     | `flask --app app db downgrade`                 |
| Ver historial                 | `flask --app app db history`                   |
| Ver migración actual          | `flask --app app db current`                   |

---

## 📡 Endpoints

### Artistas
| Método | Ruta                | Descripción                       |
|--------|---------------------|-----------------------------------|
| GET    | `/artistas`         | Listar artistas (filtros opcionales) |
| GET    | `/artistas/<id>`    | Obtener artista + sus álbumes     |
| POST   | `/artistas`         | Crear un artista                  |
| PUT    | `/artistas/<id>`    | Actualizar un artista             |
| DELETE | `/artistas/<id>`    | Eliminar artista (y sus álbumes)  |

**Filtros en `GET /artistas`:**
- `?genero=Rock`
- `?activo=true` / `?activo=false`

### Álbumes
| Método | Ruta              | Descripción                       |
|--------|-------------------|-----------------------------------|
| GET    | `/albums`         | Listar álbumes (filtros opcionales) |
| GET    | `/albums/<id>`    | Obtener un álbum                  |
| POST   | `/albums`         | Crear un álbum                    |
| PUT    | `/albums/<id>`    | Actualizar un álbum               |
| DELETE | `/albums/<id>`    | Eliminar un álbum                 |

**Filtros en `GET /albums`:**
- `?formato=Vinilo`
- `?artista_id=1`

---

## 📝 Ejemplos de uso (curl)

### Crear un artista
```bash
curl -X POST http://127.0.0.1:5000/artistas \
  -H "Content-Type: application/json" \
  -d '{"nombre": "Fito Páez", "genero": "Rock", "pais": "Argentina"}'
```

### Crear un álbum
```bash
curl -X POST http://127.0.0.1:5000/albums \
  -H "Content-Type: application/json" \
  -d '{"titulo": "El amor después del amor", "artista_id": 1, "anio": 1992, "precio": 19.99, "stock": 10, "formato": "CD"}'
```

### Listar álbumes en formato Vinilo
```bash
curl "http://127.0.0.1:5000/albums?formato=Vinilo"
```

### Actualizar stock de un álbum
```bash
curl -X PUT http://127.0.0.1:5000/albums/1 \
  -H "Content-Type: application/json" \
  -d '{"stock": 5}'
```

### Eliminar un artista (y sus álbumes)
```bash
curl -X DELETE http://127.0.0.1:5000/artistas/2
```

---

## ✏️ Agregar un nuevo campo (ejemplo de migración)

1. Editar el modelo en `app.py`:
```python
class Album(db.Model):
    ...
    sello_discografico = db.Column(db.String(100))   # ← campo nuevo
```

2. Generar y aplicar la migración:
```bash
flask --app app db migrate -m "agregar sello_discografico a albums"
flask --app app db upgrade
```

Flask-Migrate detecta el cambio automáticamente y genera el script SQL en `migrations/versions/`.
