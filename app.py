from flask import Flask, render_template, request, redirect, url_for, flash
from models import db, Motorista, Rota
from services import validar_motorista, validar_rota, calcular_resumo, TIPOS_VALIDOS

app = Flask(__name__)
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///transporte_ifrn.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = "ifrn-caico-transporte-2026"

db.init_app(app)


@app.route("/")
def index():
    busca = request.args.get("busca", "").strip()
    filtro_tipo = request.args.get("tipo", "").strip()
    filtro_acessivel = request.args.get("acessivel", "").strip()

    query = Rota.query.join(Motorista)

    if busca:
        termo = f"%{busca}%"
        query = query.filter(
            (Rota.nome.ilike(termo))
            | (Rota.origem.ilike(termo))
            | (Rota.destino.ilike(termo))
            | (Motorista.nome.ilike(termo))
        )
    if filtro_tipo in TIPOS_VALIDOS:
        query = query.filter(Rota.tipo == filtro_tipo)
    if filtro_acessivel == "sim":
        query = query.filter(Rota.acessivel.is_(True))
    elif filtro_acessivel == "nao":
        query = query.filter(Rota.acessivel.is_(False))

    rotas = query.order_by(Rota.horario_partida.asc()).all()
    todas_rotas = Rota.query.all()
    resumo = calcular_resumo(todas_rotas)

    return render_template(
        "index.html",
        rotas=rotas,
        resumo=resumo,
        busca=busca,
        filtro_tipo=filtro_tipo,
        filtro_acessivel=filtro_acessivel,
    )


@app.route("/rotas/nova", methods=["GET", "POST"])
def nova_rota():
    motoristas = Motorista.query.order_by(Motorista.nome.asc()).all()
    if request.method == "POST":
        erros, dados = validar_rota(request.form)
        if erros:
            for erro in erros:
                flash(erro, "danger")
            return render_template("form_rota.html", rota=None, form=request.form, motoristas=motoristas)

        rota = Rota(**dados)
        db.session.add(rota)
        db.session.commit()
        flash("Rota cadastrada com sucesso!", "success")
        return redirect(url_for("index"))

    return render_template("form_rota.html", rota=None, form={}, motoristas=motoristas)


@app.route("/rotas/<int:id>/editar", methods=["GET", "POST"])
def editar_rota(id):
    rota = Rota.query.get_or_404(id)
    motoristas = Motorista.query.order_by(Motorista.nome.asc()).all()

    if request.method == "POST":
        erros, dados = validar_rota(request.form)
        if erros:
            for erro in erros:
                flash(erro, "danger")
            return render_template("form_rota.html", rota=rota, form=request.form, motoristas=motoristas)

        for campo, valor in dados.items():
            setattr(rota, campo, valor)
        db.session.commit()
        flash("Rota atualizada com sucesso!", "success")
        return redirect(url_for("index"))

    return render_template("form_rota.html", rota=rota, form={}, motoristas=motoristas)


@app.route("/rotas/<int:id>/excluir", methods=["POST"])
def excluir_rota(id):
    rota = Rota.query.get_or_404(id)
    db.session.delete(rota)
    db.session.commit()
    flash("Rota excluída com sucesso!", "info")
    return redirect(url_for("index"))


@app.route("/motoristas", methods=["GET", "POST"])
def motoristas():
    if request.method == "POST":
        erros, dados = validar_motorista(
            request.form.get("nome"),
            request.form.get("identificacao"),
        )
        if erros:
            for erro in erros:
                flash(erro, "danger")
        else:
            db.session.add(Motorista(**dados))
            db.session.commit()
            flash("Motorista cadastrado com sucesso!", "success")
            return redirect(url_for("motoristas"))

    lista_motoristas = Motorista.query.order_by(Motorista.nome.asc()).all()
    return render_template("motoristas.html", motoristas=lista_motoristas)


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
