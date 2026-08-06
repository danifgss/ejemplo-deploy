from flask import render_template, redirect, request, session, flash

from flask_app import app
from flask_app.models.evento_model import Evento

#-----MOSTRAR FORMULARIO PARA CREAR EVENTO----

@app.route("/eventos/nuevo")
def nuevo_evento():

    if "usuario_id" not in session:
        flash("Debes iniciar sesión para crear un evento.","login")
        return redirect("/")

    return render_template("nuevo_evento.html")

#-----GUARDAR EVENTO ----

@app.route("/eventos/crear", methods=["POST"])
def crear_evento():

    if "usuario_id" not in session:
        flash("Debes iniciar sesión para crear un evento.", "login")
        return redirect("/")

    datos_evento = {
        "nombre": request.form.get("nombre", "").strip(),
        "ubicacion": request.form.get("ubicacion", "").strip(),
        "fecha": request.form.get("fecha", "").strip(),
        "detalles": request.form.get("detalles", "").strip(),
        "usuario_id": session["usuario_id"]
    }

    if not Evento.validar_evento(datos_evento):
        return redirect("/eventos/nuevo")

    nuevo_id = Evento.save(datos_evento)

    if not nuevo_id:
        flash("No fue posible crear el evento.", "evento")
        return redirect("/eventos/nuevo")

    flash("El evento fue creado correctamente.","exito")

    return redirect("/eventos")


# ----- VER UN EVENTO ----
@app.route("/eventos/<int:evento_id>")
def ver_evento(evento_id):

    if "usuario_id" not in session:
        flash("Debes iniciar sesión para ver los eventos.","login")
        return redirect("/")

    evento = Evento.get_by_id({"id": evento_id})

    if not evento:
        flash("El evento solicitado no existe.","evento")
        return redirect("/eventos")

    return render_template("ver_evento.html",evento=evento)


# ----MOSTRAR FORMULARIO PARA EDITAR----
@app.route("/eventos/<int:evento_id>/editar")
def editar_evento(evento_id):

    if "usuario_id" not in session:
        flash("Debes iniciar sesión para editar un evento.","login")
        return redirect("/")

    evento = Evento.get_by_id({"id": evento_id})

    if not evento:
        flash("El evento solicitado no existe.","evento")
        return redirect("/eventos")

    # Solo el creador puede editarlo
    if evento.usuario_id != session["usuario_id"]:
        flash("No tienes permiso para editar este evento.","evento")
        return redirect("/eventos")

    return render_template("editar_evento.html",evento=evento)



# ----ACTUALIZAR EVENTO----

@app.route("/eventos/<int:evento_id>/actualizar",methods=["POST"])
def actualizar_evento(evento_id):

    if "usuario_id" not in session:
        flash("Debes iniciar sesión para actualizar un evento.","login")
        return redirect("/")

    evento = Evento.get_by_id({"id": evento_id})

    if not evento:
        flash("El evento solicitado no existe.","evento")
        return redirect("/eventos")

    # También se protege la ruta POST
    if evento.usuario_id != session["usuario_id"]:
        flash("No tienes permiso para actualizar este evento.","evento")
        return redirect("/eventos")

    datos_evento = {
        "id": evento_id,
        "nombre": request.form.get("nombre", "").strip(),
        "ubicacion": request.form.get("ubicacion", "").strip(),
        "fecha": request.form.get("fecha", "").strip(),
        "detalles": request.form.get("detalles", "").strip()
    }

    if not Evento.validar_evento(datos_evento):
        return redirect(f"/eventos/{evento_id}/editar")

    Evento.update(datos_evento)

    flash("El evento fue actualizado correctamente.","exito")

    return redirect("/eventos")



# ----- ELIMINAR EVENTO -----

@app.route("/eventos/<int:evento_id>/eliminar",methods=["POST"])
def eliminar_evento(evento_id):

    if "usuario_id" not in session:
        flash("Debes iniciar sesión para eliminar un evento.","login")
        return redirect("/")

    evento = Evento.get_by_id({"id": evento_id})

    if not evento:
        flash("El evento solicitado no existe.","evento")
        return redirect("/eventos")

    # Solo el creador puede eliminarlo
    if evento.usuario_id != session["usuario_id"]:
        flash("No tienes permiso para eliminar este evento.","evento")
        return redirect("/eventos")

    Evento.delete({"id": evento_id})

    flash("El evento fue eliminado correctamente.","exito")

    return redirect("/eventos")