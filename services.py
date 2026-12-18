import re
from models import Motorista

TIPOS_VALIDOS = {"Municipal", "Intermunicipal", "Universitário"}


def texto_valido(valor):
    """Verifica se o texto não é nulo e não contém apenas espaços."""
    return bool(valor and valor.strip())


def validar_motorista(nome, identificacao, motorista_id_atual=None):
    """Valida os campos da entidade auxiliar Motorista e aplica regras de negócio."""
    erros = []
    nome_limpo = (nome or "").strip()
    ident_limpa = (identificacao or "").strip().upper()

    if not texto_valido(nome_limpo):
        erros.append("O nome do motorista é obrigatório e não pode conter apenas espaços.")
    if not texto_valido(ident_limpa):
        erros.append("A identificação/matrícula do motorista é obrigatória e não pode conter apenas espaços.")

    # Regra de negócio 1: identificação única por motorista
    if ident_limpa:
        existente = Motorista.query.filter_by(identificacao=ident_limpa).first()
        if existente and existente.id != motorista_id_atual:
            erros.append(f"Já existe um motorista cadastrado com a identificação '{ident_limpa}'.")

    return erros, {"nome": nome_limpo, "identificacao": ident_limpa}


def validar_rota(form_data):
    """Valida campos obrigatórios, conversões de tipo, formatos e regras de negócio da Rota."""
    erros = []

    nome = (form_data.get("nome") or "").strip()
    tipo = (form_data.get("tipo") or "").strip()
    origem = (form_data.get("origem") or "").strip()
    destino = (form_data.get("destino") or "").strip()
    tarifa_str = (form_data.get("tarifa") or "").strip().replace(",", ".")
    horario = (form_data.get("horario_partida") or "").strip()
    condicao_seguranca = (form_data.get("condicao_seguranca") or "").strip()
    motorista_id_str = (form_data.get("motorista_id") or "").strip()
    acessivel = form_data.get("acessivel") == "on"

    if not texto_valido(nome):
        erros.append("O nome da rota é obrigatório e não pode conter apenas espaços.")
    if tipo not in TIPOS_VALIDOS:
        erros.append("Selecione um tipo de transporte válido (Municipal, Intermunicipal ou Universitário).")
    if not texto_valido(origem):
        erros.append("A origem da rota é obrigatória e não pode conter apenas espaços.")
    if not texto_valido(destino):
        erros.append("O destino da rota é obrigatório e não pode conter apenas espaços.")
    if not texto_valido(condicao_seguranca):
        erros.append("Informe a condição de segurança do veículo (ex.: cintos, portas, rampa).")

    # Tratamento de conversão numérica da tarifa
    tarifa = 0.0
    tarifa_valida = False
    try:
        if not texto_valido(tarifa_str):
            raise ValueError("Tarifa vazia")
        tarifa = float(tarifa_str)
        if tarifa < 0:
            erros.append("A tarifa não pode ser negativa.")
        else:
            tarifa_valida = True
    except ValueError:
        erros.append("A tarifa informada é inválida. Utilize apenas números (ex.: 3.50).")

    # Regra de negócio 2: transporte Universitário deve ter tarifa gratuita (R$ 0,00)
    if tipo == "Universitário" and tarifa_valida and tarifa > 0:
        erros.append("Regra de negócio: rotas do tipo 'Universitário' devem possuir tarifa igual a R$ 0,00.")

    # Validação de formato do horário (HH:MM)
    if not re.match(r"^([01]\d|2[0-3]):[0-5]\d$", horario):
        erros.append("O horário de partida deve estar no formato válido HH:MM (ex.: 06:40).")

    # Validação de integridade referencial (chave estrangeira)
    motorista_id = None
    try:
        motorista_id = int(motorista_id_str)
        if not Motorista.query.get(motorista_id):
            erros.append("O motorista selecionado não foi encontrado no banco de dados.")
    except ValueError:
        erros.append("Selecione um motorista válido para a rota.")

    dados = {
        "nome": nome,
        "tipo": tipo,
        "origem": origem,
        "destino": destino,
        "tarifa": round(tarifa, 2),
        "horario_partida": horario,
        "acessivel": acessivel,
        "condicao_seguranca": condicao_seguranca,
        "motorista_id": motorista_id,
    }
    return erros, dados


def calcular_resumo(rotas):
    """Calcula o resumo quantitativo de rotas por tipo e acessibilidade."""
    resumo = {
        "total": len(rotas),
        "acessiveis": sum(1 for r in rotas if r.acessivel),
        "nao_acessiveis": sum(1 for r in rotas if not r.acessivel),
        "por_tipo": {
            "Municipal": 0,
            "Intermunicipal": 0,
            "Universitário": 0,
        },
    }
    for rota in rotas:
        if rota.tipo in resumo["por_tipo"]:
            resumo["por_tipo"][rota.tipo] += 1
    return resumo
