from flask_app.config.mysqlconnection import connectToMySQL
import re
from flask import flash

REGEX_NOMBRE = re.compile(r"^[a-zA-ZáéíóúÁÉÍÓÚñÑ\s-]+$")

REGEX_EMAIL = re.compile(r"^[a-zA-Z0-9.+_-]+@[a-zA-Z0-9._-]+\.[a-zA-Z]+$")


 
class Usuario:

    db = "esquema_eventos"

    def __init__(self, data):
        self.id = data['id']
        self.nombre = data['nombre']
        self.apellido = data['apellido']
        self.email = data['email']
        self.contrasena = data['contrasena']
        self.created_at = data['created_at']
        self.updated_at = data['updated_at']
        
    #---- GUARDAR USUARIO ----
    @classmethod
    def save(cls, data):
        query = """INSERT INTO usuarios 
        (nombre, apellido, email, contrasena, created_at, updated_at) 
        VALUES (%(nombre)s, %(apellido)s, %(email)s, %(contrasena)s, NOW(), NOW());"""

        return connectToMySQL(cls.db).query_db(query, data)

    
    # ----- BUSCAR USUARIO POR EMAIL ----
    @classmethod
    def buscar_por_email(cls, data):
        query = "SELECT * FROM usuarios WHERE email = %(email)s"

        resultado = connectToMySQL(cls.db).query_db(query, data)

        if not resultado:
            return None

        return cls(resultado[0])

        
    # ----- BUSCAR USUARIO POR ID ----
    @classmethod
    def get_by_id(cls, data):

        query = "SELECT * FROM usuarios WHERE id = %(id)s;"

        resultado = connectToMySQL(cls.db).query_db(query, data)

        if not resultado:
            return None

        return cls(resultado[0])


    # ----- VALIDAR REGISTRO ----
    @staticmethod
    def validar_registro(formulario):

        valido = True

        nombre = formulario.get("nombre", "").strip()
        apellido = formulario.get("apellido", "").strip()
        email = formulario.get("email", "").strip().lower()
        contrasena = formulario.get("contrasena", "")
        confirmar_contrasena = formulario.get( "confirmar_contrasena","")

        print("NOMBRE:", repr(nombre))
        print("APELLIDO:", repr(apellido))
        print("EMAIL:", repr(email))
        print("LARGO CONTRASEÑA:", len(contrasena))
        print( "CONTRASEÑAS COINCIDEN:",
              contrasena == confirmar_contrasena
        )

        # ----- NOMBRE -----
        if len(nombre) < 2:
            flash("El nombre debe tener al menos 2 caracteres.", "registro")
            valido = False

        elif not REGEX_NOMBRE.fullmatch(nombre):
            flash("El nombre solo puede contener letras.", "registro")
            valido = False

        # -----APELLIDO-----
        if len(apellido) < 2:
            flash("El apellido debe tener al menos 2 caracteres.", "registro")
            valido = False

        elif not REGEX_NOMBRE.fullmatch(apellido):
            flash("El apellido solo puede contener letras.", "registro")
            valido = False

        # ----- EMAIL -----
        if email == "":
            flash ("El correo electrónico es obligatorio.", "registro")
            valido = False

        elif not REGEX_EMAIL.fullmatch(email):
            flash("Email inválido.", "registro")
            valido = False

        else:
            usuario_existente = Usuario.buscar_por_email({"email": email})
            flash("El email ya está registrado.", "registro")

            if usuario_existente is not None:
                flash ("Ya existe una cuenta registrada con este correo.", "registro")
                valido = False

        # ---- CONTRASENA ----
        if contrasena == "":
            flash("La contraseña es obligatoria.", "registro")
            valido = False

        elif len(contrasena) < 8:
            flash("La contraseña debe tener al menos 8 caracteres.", "registro")
            valido = False

        #confirmar contrasena
        if confirmar_contrasena == "":
            flash("Debes confirmar la contraseña.", "registro")
            valido = False

        elif contrasena != confirmar_contrasena:
            flash("Las contraseñas no coinciden.","registro")
            valido = False

        print("validado", valido)

        return valido