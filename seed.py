from app import app
from models import db, Motorista, Rota


def popular_banco():
    """Cria as tabelas no SQLite e insere dados fictícios de demonstração."""
    with app.app_context():
        db.create_all()

        if Motorista.query.first():
            print("O banco de dados já possui registros. Nenhuma alteração foi feita.")
            return

        m1 = Motorista(nome="Carlos Eduardo Silva", identificacao="MOT-001")
        m2 = Motorista(nome="Maria José Medeiros", identificacao="MOT-002")
        m3 = Motorista(nome="João Batista Araújo", identificacao="MOT-003")

        db.session.add_all([m1, m2, m3])
        db.session.commit()

        rotas = [
            Rota(
                nome="Linha Centro - IFRN",
                tipo="Municipal",
                origem="Centro (Caicó)",
                destino="IFRN - Campus Caicó",
                tarifa=3.50,
                horario_partida="06:40",
                acessivel=True,
                condicao_seguranca="Plataforma elevatória operacional e cintos em todos os assentos.",
                motorista_id=m1.id,
            ),
            Rota(
                nome="Rota Universitária Zona Norte",
                tipo="Universitário",
                origem="Bairro Paraíba / Zona Norte",
                destino="IFRN - Campus Caicó",
                tarifa=0.00,
                horario_partida="12:30",
                acessivel=False,
                condicao_seguranca="Cintos revisados; veículo sem plataforma elevatória.",
                motorista_id=m2.id,
            ),
            Rota(
                nome="Expresso Jucurutu - Caicó",
                tipo="Intermunicipal",
                origem="Jucurutu - RN",
                destino="IFRN - Campus Caicó",
                tarifa=12.00,
                horario_partida="05:50",
                acessivel=True,
                condicao_seguranca="Veículo revisado, portas automáticas e espaço reservado para cadeirante.",
                motorista_id=m3.id,
            ),
            Rota(
                nome="Linha Castelo Branco - IFRN",
                tipo="Municipal",
                origem="Bairro Castelo Branco",
                destino="IFRN - Campus Caicó",
                tarifa=3.50,
                horario_partida="17:45",
                acessivel=False,
                condicao_seguranca="Portas regulares; necessita manutenção preventiva em alguns cintos.",
                motorista_id=m1.id,
            ),
            Rota(
                nome="Rota Universitária Contraturno",
                tipo="Universitário",
                origem="Rodoviária de Caicó",
                destino="IFRN - Campus Caicó",
                tarifa=0.00,
                horario_partida="13:15",
                acessivel=True,
                condicao_seguranca="Excelente estado de conservação e rampa de acesso funcional.",
                motorista_id=m2.id,
            ),
        ]

        db.session.add_all(rotas)
        db.session.commit()
        print("Banco de dados criado e populado com sucesso (3 motoristas e 5 rotas).")


if __name__ == "__main__":
    popular_banco()
