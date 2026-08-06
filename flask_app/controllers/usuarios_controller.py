
from flask import render_template, redirect, request, session, flash
from flask_app import app
from flask_app.models.usuario_model import Usuario
from flask_app.models.evento_model import Evento
from flask_bcrypt import Bcrypt

bcrypt = Bcrypt(app)

# ---- PÁGINA PRINCIPAL -----
@app.route('/')
def index():

    if "usuario_id" in session:
         return redirect ("/eventos")
    
    return render_template('index.html')

# ----- CREAR USUARIO -----
@app.route('/crear', methods=['POST'])
def crear_usuario():

    data_validacion = {
        "nombre": request.form.get("nombre", ""). strip(),
        "apellido": request.form.get("apellido", "").strip(),
        "email": request.form.get("email", "").strip().lower(),
        "contrasena": request.form.get("contrasena", ""),
        "confirmar_contrasena": request.form.get("confirmar_contrasena", "")
    }
    print("Datos recibidos:", data_validacion)

    formulario_valido = Usuario.validar_registro(data_validacion)

    print("Registro válido:", formulario_valido)

    # Si el formulario no es válido, regresar al inicio
    if not formulario_valido:
            return redirect('/')

     # Encriptar la contraseña
    contrasena_hasheada = bcrypt.generate_password_hash(data_validacion ["contrasena"]).decode("utf-8")

    data_guardar = {
        "nombre": data_validacion["nombre"],
        "apellido": data_validacion["apellido"],
        "email": data_validacion["email"],
        "contrasena": contrasena_hasheada
    }

    nuevo_id = Usuario.save(data_guardar)

    if not nuevo_id:
        flash("No fue posible crear la cuenta.", "registro")
        return redirect("/")

    # Guardar ID del nuevo usuario
    session["usuario_id"] = nuevo_id
    flash ("tu cuenta fue creada exitosamente.", "exito")

    return redirect("/eventos")

# --- INICIAR SESION -----
@app.route("/login", methods=["POST"])
def iniciar_sesion():

    email = request.form.get("email", "").strip().lower()
    contrasena = request.form.get("contrasena", "")

    usuario = Usuario.buscar_por_email({"email":email})
    
    if not usuario:
        flash("Correo o contraseña incorrectos.", "login")
        return redirect("/")
    
    if not bcrypt.check_password_hash(usuario.contrasena, contrasena):
        
        flash("Correo o contraseña incorrectos.", "login")
        return redirect("/")
    
    session["usuario_id"] = usuario.id
    #session["nombre_usuario"] = usuario.nombre
    
    return redirect("/eventos")

# ------ MOSTRAR EVENTOS -----
@app.route('/eventos')
def mostrar_eventos():
    if "usuario_id" not in session:
        flash( "Debes iniciar sesión para acceder.", "login")
        return redirect("/")

    usuario = Usuario.get_by_id({"id": session["usuario_id"]})

    if not usuario:
        session.clear()
        return redirect("/")

    eventos = Evento.get_all()

    return render_template("eventos.html", usuario=usuario, eventos=eventos)

@app.route('/cerrar_sesion')
def cerrar_sesion():

    session.clear()
    return render_template('index.html')

