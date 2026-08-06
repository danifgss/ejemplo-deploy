from flask import flash
from flask_app.config.mysqlconnection import connectToMySQL


class Evento:

    db = "esquema_eventos"

    def __init__(self, data):
        self.id = data["id"]
        self.nombre = data["nombre"]
        self.ubicacion = data["ubicacion"]
        self.fecha = data["fecha"]
        self.detalles = data["detalles"]
        self.usuario_id = data["usuario_id"]
        self.created_at = data["created_at"]
        self.updated_at = data["updated_at"]

        # Este dato existe cuando hacemos JOIN con usuarios
        self.publicado_por = data.get("publicado_por")

    # ----- OBTENER TODOS LOS EVENTOS -----
    @classmethod
    def get_all(cls):

        query = """SELECT eventos.*, usuarios.nombre AS publicado_por
            FROM eventos
            JOIN usuarios ON eventos.usuario_id = usuarios.id
            ORDER BY eventos.fecha ASC;"""

        resultados = connectToMySQL(cls.db).query_db(query)

        eventos = []

        if not resultados:
            return eventos

        for resultado in resultados:
            eventos.append(cls(resultado))

        return eventos

    # ----- BUSCAR EVENTO POR ID -----
    @classmethod
    def get_by_id(cls, data):

        query = """SELECT eventos.*,
                usuarios.nombre AS publicado_por
                FROM eventos
                JOIN usuarios
                ON eventos.usuario_id = usuarios.id
                WHERE eventos.id = %(id)s;"""

        resultado = connectToMySQL(cls.db).query_db(query, data)

        if not resultado:
            return None

        return cls(resultado[0])

    # ----- CREAR EVENTO -----
    @classmethod
    def save(cls, data):

        query = """INSERT INTO eventos
                (nombre, ubicacion, fecha, detalles, usuario_id)
                VALUES
                (%(nombre)s, %(ubicacion)s, %(fecha)s, %(detalles)s, %(usuario_id)s);"""

        return connectToMySQL(cls.db).query_db(query, data)

    # ----- ACTUALIZAR EVENTO -----
    @classmethod
    def update(cls, data):

        query = """ UPDATE eventos SET
                nombre = %(nombre)s,
                ubicacion = %(ubicacion)s,
                fecha = %(fecha)s,
                detalles = %(detalles)s
                WHERE id = %(id)s; """

        return connectToMySQL(cls.db).query_db(query, data)

    # ----- ELIMINAR EVENTO -----
    @classmethod
    def delete(cls, data):

        query = """DELETE FROM eventos WHERE id = %(id)s;"""

        return connectToMySQL(cls.db).query_db(query, data)

    # ----- VALIDAR EVENTO -----
    @staticmethod
    def validar_evento(formulario):

        valido = True

        nombre = formulario.get("nombre", "").strip()
        ubicacion = formulario.get("ubicacion", "").strip()
        fecha = formulario.get("fecha", "").strip()
        detalles = formulario.get("detalles", "").strip()

        if len(nombre) < 3:
            flash(
                "El nombre del evento debe tener al menos 3 caracteres.",
                "evento"
            )
            valido = False

        if len(ubicacion) < 3:
            flash(
                "La ubicación debe tener al menos 3 caracteres.",
                "evento"
            )
            valido = False

        if fecha == "":
            flash(
                "La fecha es obligatoria.",
                "evento"
            )
            valido = False

        if len(detalles) < 3:
            flash(
                "Los detalles deben tener al menos 3 caracteres.",
                "evento"
            )
            valido = False

        return valido