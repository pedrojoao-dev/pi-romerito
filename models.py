from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class Motorista(db.Model):
    __tablename__ = "motoristas"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    identificacao = db.Column(db.String(50), nullable=False, unique=True)

    # Relacionamento 1:N — um motorista pode estar vinculado a varias rotas
    rotas = db.relationship("Rota", back_populates="motorista", lazy=True)

    def __repr__(self):
        return f"<Motorista {self.nome} ({self.identificacao})>"


class Rota(db.Model):
    __tablename__ = "rotas"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    tipo = db.Column(db.String(30), nullable=False)  # Municipal, Intermunicipal ou Universitario
    origem = db.Column(db.String(100), nullable=False)
    destino = db.Column(db.String(100), nullable=False, default="IFRN - Campus Caicó")
    tarifa = db.Column(db.Float, nullable=False, default=0.0)
    horario_partida = db.Column(db.String(5), nullable=False)  # Formato HH:MM
    acessivel = db.Column(db.Boolean, nullable=False, default=False)
    condicao_seguranca = db.Column(db.String(200), nullable=False)

    # Chave estrangeira ligada a entidade auxiliar Motorista
    motorista_id = db.Column(db.Integer, db.ForeignKey("motoristas.id"), nullable=False)
    motorista = db.relationship("Motorista", back_populates="rotas")

    def __repr__(self):
        return f"<Rota {self.nome} - {self.tipo}>"
