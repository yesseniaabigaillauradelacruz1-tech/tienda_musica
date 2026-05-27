from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from datetime import datetime

# ─────────────────────────────────────────────
#  Configuración
# ─────────────────────────────────────────────
app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///tienda_musica.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
migrate = Migrate(app, db)


# ─────────────────────────────────────────────
#  Modelos
# ─────────────────────────────────────────────
class Artista(db.Model):
    __tablename__ = "artistas"

    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    genero = db.Column(db.String(60))
    pais = db.Column(db.String(60))
    activo = db.Column(db.Boolean, default=True)
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    # Relación 1-N con Album
    albums = db.relationship("Album", back_populates="artista", cascade="all, delete-orphan")

    def to_dict(self):
        return {
            "id": self.id,
            "nombre": self.nombre,
            "genero": self.genero,
            "pais": self.pais,
            "activo": self.activo,
            "creado_en": self.creado_en.isoformat(),
            "total_albums": len(self.albums),
        }

    def __repr__(self):
        return f"<Artista {self.nombre}>"


class Album(db.Model):
    __tablename__ = "albums"

    id = db.Column(db.Integer, primary_key=True)
    titulo = db.Column(db.String(200), nullable=False)
    anio = db.Column(db.Integer)
    precio = db.Column(db.Float)
    stock = db.Column(db.Integer, default=0)
    formato = db.Column(db.String(20))          # CD, Vinilo, Digital
    creado_en = db.Column(db.DateTime, default=datetime.utcnow)

    # Clave foránea → Artista
    artista_id = db.Column(db.Integer, db.ForeignKey("artistas.id"), nullable=False)
    artista = db.relationship("Artista", back_populates="albums")

    def to_dict(self):
        return {
            "id": self.id,
            "titulo": self.titulo,
            "anio": self.anio,
            "precio": self.precio,
            "stock": self.stock,
            "formato": self.formato,
            "artista_id": self.artista_id,
            "artista": self.artista.nombre if self.artista else None,
            "creado_en": self.creado_en.isoformat(),
        }

    def __repr__(self):
        return f"<Album {self.titulo}>"


# ─────────────────────────────────────────────
#  Rutas – Artistas
# ─────────────────────────────────────────────
@app.route("/artistas", methods=["GET"])
def listar_artistas():
    genero = request.args.get("genero")
    activo = request.args.get("activo")

    query = Artista.query
    if genero:
        query = query.filter(Artista.genero.ilike(f"%{genero}%"))
    if activo is not None:
        query = query.filter(Artista.activo == (activo.lower() == "true"))

    artistas = query.order_by(Artista.nombre).all()
    return jsonify([a.to_dict() for a in artistas])


@app.route("/artistas/<int:id>", methods=["GET"])
def obtener_artista(id):
    artista = db.get_or_404(Artista, id)
    data = artista.to_dict()
    data["albums"] = [a.to_dict() for a in artista.albums]
    return jsonify(data)


@app.route("/artistas", methods=["POST"])
def crear_artista():
    data = request.get_json()
    if not data or not data.get("nombre"):
        return jsonify({"error": "El campo 'nombre' es obligatorio"}), 400

    artista = Artista(
        nombre=data["nombre"],
        genero=data.get("genero"),
        pais=data.get("pais"),
        activo=data.get("activo", True),
    )
    db.session.add(artista)
    db.session.commit()
    return jsonify(artista.to_dict()), 201


@app.route("/artistas/<int:id>", methods=["PUT"])
def actualizar_artista(id):
    artista = db.get_or_404(Artista, id)
    data = request.get_json()

    for campo in ("nombre", "genero", "pais", "activo"):
        if campo in data:
            setattr(artista, campo, data[campo])

    db.session.commit()
    return jsonify(artista.to_dict())


@app.route("/artistas/<int:id>", methods=["DELETE"])
def eliminar_artista(id):
    artista = db.get_or_404(Artista, id)
    db.session.delete(artista)
    db.session.commit()
    return jsonify({"mensaje": f"Artista '{artista.nombre}' eliminado correctamente"})


# ─────────────────────────────────────────────
#  Rutas – Albums
# ─────────────────────────────────────────────
@app.route("/albums", methods=["GET"])
def listar_albums():
    formato = request.args.get("formato")
    artista_id = request.args.get("artista_id")

    query = Album.query
    if formato:
        query = query.filter(Album.formato.ilike(f"%{formato}%"))
    if artista_id:
        query = query.filter(Album.artista_id == artista_id)

    albums = query.order_by(Album.titulo).all()
    return jsonify([a.to_dict() for a in albums])


@app.route("/albums/<int:id>", methods=["GET"])
def obtener_album(id):
    album = db.get_or_404(Album, id)
    return jsonify(album.to_dict())


@app.route("/albums", methods=["POST"])
def crear_album():
    data = request.get_json()
    if not data or not data.get("titulo"):
        return jsonify({"error": "El campo 'titulo' es obligatorio"}), 400
    if not data.get("artista_id"):
        return jsonify({"error": "El campo 'artista_id' es obligatorio"}), 400

    # Verificar que el artista existe
    db.get_or_404(Artista, data["artista_id"])

    album = Album(
        titulo=data["titulo"],
        anio=data.get("anio"),
        precio=data.get("precio"),
        stock=data.get("stock", 0),
        formato=data.get("formato"),
        artista_id=data["artista_id"],
    )
    db.session.add(album)
    db.session.commit()
    return jsonify(album.to_dict()), 201


@app.route("/albums/<int:id>", methods=["PUT"])
def actualizar_album(id):
    album = db.get_or_404(Album, id)
    data = request.get_json()

    for campo in ("titulo", "anio", "precio", "stock", "formato"):
        if campo in data:
            setattr(album, campo, data[campo])
    if "artista_id" in data:
        db.get_or_404(Artista, data["artista_id"])
        album.artista_id = data["artista_id"]

    db.session.commit()
    return jsonify(album.to_dict())


@app.route("/albums/<int:id>", methods=["DELETE"])
def eliminar_album(id):
    album = db.get_or_404(Album, id)
    db.session.delete(album)
    db.session.commit()
    return jsonify({"mensaje": f"Álbum '{album.titulo}' eliminado correctamente"})


# ─────────────────────────────────────────────
#  Ruta de estado
# ─────────────────────────────────────────────
@app.route("/")
def index():
    return jsonify({
        "app": "Tienda de Música API",
        "version": "1.0",
        "endpoints": {
            "artistas": "/artistas",
            "albums": "/albums",
        },
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8000, debug=True)
