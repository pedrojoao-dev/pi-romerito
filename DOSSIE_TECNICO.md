# Dossiê Técnico — Gerenciamento de Transportes Públicos para o IFRN Campus Caicó

## 1. Identificação do Projeto
- **Título:** Gerenciamento de Transportes Públicos para o IFRN – Campus Caicó
- **Curso / Instituição:** Técnico em Informática para Internet — IFRN Campus Caicó
- **Disciplina âncora:** Programação de Sistemas para Internet (PSI)
- **Integrantes:**
  - João Pedro de Oliveira Silva
  - Isaac Barbosa da Costa
  - Eduardo Pereira da Costa
  - Heitor Emanuel Cavalcanti
  - Joan Pietro Fernandes de Araújo
  - André Nícolas de Oliveira Santos
  - Pedro Henrique Oliveira de Araújo
- **Orientador:** José Anderson Rodrigues Gomes dos Santos
- **Repositório base:** `https://github.com/joaohrx/biblioteca-n-1.git`

---

## 2. Problema, Público, Escopo, Requisitos e Regras de Negócio

### Público-alvo
Discentes, docentes e servidores do IFRN Campus Caicó, com destaque para estudantes residentes em municípios vizinhos, frequentadores do contraturno e pessoas com deficiência física ou mobilidade reduzida.

### Problema
Desinformação e falta de previsibilidade quanto a rotas, horários de partida, tarifas, identificação de motoristas, condições de segurança dos veículos e disponibilidade de recursos de acessibilidade.

### Escopo (Recorte do Bimestre)
Aplicação web em Flask + SQLAlchemy + SQLite estruturada com uma entidade principal (**Rota**, com CRUD completo, busca/filtros e resumo) relacionada a uma entidade auxiliar (**Motorista**, com cadastro e listagem simples).

### Regras de Negócio
1. **Identificação única de motorista:** Não é permitido cadastrar dois motoristas com a mesma matrícula/identificação (`UNIQUE`).
2. **Gratuidade do transporte universitário:** Rotas classificadas como `Universitário` devem possuir obrigatoriamente tarifa igual a `R$ 0,00`.
3. **Proibição de campos vazios ou apenas com espaços e valores negativos:** Nenhum campo obrigatório pode ser salvo vazio ou composto somente por espaços em branco, e a tarifa nunca pode ser negativa.
4. **Integridade referencial:** Toda rota deve estar associada a um motorista previamente cadastrado e existente no banco de dados.

---

## 3. Modelagem dos Dados

### Diagrama Entidade-Relacionamento (DER)
```text
+-----------------------+              +----------------------------+
|       MOTORISTA       | 1          N |            ROTA            |
+-----------------------+--------------+----------------------------+
| PK id                 |              | PK id                      |
|    nome               |              |    nome                    |
| UQ identificacao      |              |    tipo                    |
+-----------------------+              |    origem                  |
                                       |    destino                 |
                                       |    tarifa                  |
                                       |    horario_partida         |
                                       |    acessivel               |
                                       |    condicao_seguranca      |
                                       | FK motorista_id            |
                                       +----------------------------+
```

- **Cardinalidade:** `Motorista (1) : (N) Rota` — um motorista pode conduzir várias rotas, mas cada rota registrada está vinculada a exatamente um motorista responsável.

### Modelo Relacional
- `motoristas(id PK, nome, identificacao UNIQUE)`
- `rotas(id PK, nome, tipo, origem, destino, tarifa, horario_partida, acessivel, condicao_seguranca, motorista_id FK -> motoristas.id)`

---

## 4. Dicionário de Dados e Integridade

### Tabela `motoristas`
| Campo | Tipo | Chave / Restrição | Justificativa |
|-------|------|-------------------|---------------|
| `id` | INTEGER | PK, Auto Increment | Identificador único e imutável de cada motorista. |
| `nome` | VARCHAR(120) | NOT NULL | Necessário para exibição clara na interface sem depender de IDs numéricos. |
| `identificacao` | VARCHAR(50) | NOT NULL, UNIQUE | Código/matrícula institucional que impede cadastros duplicados. |

### Tabela `rotas`
| Campo | Tipo | Chave / Restrição | Justificativa |
|-------|------|-------------------|---------------|
| `id` | INTEGER | PK, Auto Increment | Identificador único da rota para edição e exclusão seguras. |
| `nome` | VARCHAR(120) | NOT NULL | Nome descritivo da linha para rápida localização pelos alunos. |
| `tipo` | VARCHAR(30) | NOT NULL | Classifica em `Municipal`, `Intermunicipal` ou `Universitário` (base para filtros, resumo e regra da tarifa). |
| `origem` | VARCHAR(100) | NOT NULL | Indica bairro ou município de saída. |
| `destino` | VARCHAR(100) | NOT NULL | Indica o ponto de chegada (padrão `IFRN - Campus Caicó`). |
| `tarifa` | FLOAT | NOT NULL | Armazena o valor da passagem em reais; validado para ser `>= 0` e `0.00` em rotas universitárias. |
| `horario_partida` | VARCHAR(5) | NOT NULL | Armazena horário padronizado `HH:MM` para ordenação cronológica. |
| `acessivel` | BOOLEAN | NOT NULL, DEFAULT FALSE | Permite filtrar veículos com plataforma elevatória ou espaço para cadeirante. |
| `condicao_seguranca` | VARCHAR(200) | NOT NULL | Registra situação de cintos, portas e conservação do veículo. |
| `motorista_id` | INTEGER | FK (`motoristas.id`), NOT NULL | Garante integridade referencial impedindo rotas sem motorista válido. |

---

## 5. Explicação do Funcionamento

### Percurso de uma entrada válida (Cadastro de Rota)
1. **Formulário (`templates/form_rota.html`):** O usuário preenche os campos de uma rota Municipal com tarifa `3.50`, horário `07:10`, seleciona um motorista no `<select>` e envia `POST /rotas/nova`.
2. **Rota (`app.py` -> `nova_rota`):** Recebe `request.form` e aciona `validar_rota(request.form)` em `services.py`.
3. **Função de validação (`services.py` -> `validar_rota`):** Remove espaços das extremidades, verifica campos obrigatórios, converte a tarifa para `float`, valida o formato `HH:MM`, verifica a regra de negócio do tipo Universitário e confirma no banco a existência do `motorista_id`. Retorna `erros = []` e o dicionário `dados`.
4. **Banco (`models.py` -> `Rota` / SQLite):** A rota instancia `Rota(**dados)`, adiciona à sessão (`db.session.add`) e confirma (`db.session.commit`), persistindo o registro na tabela `rotas`.
5. **Resposta:** Registra mensagem `flash("Rota cadastrada com sucesso!", "success")` e redireciona via `redirect(url_for("index"))`, exibindo a nova rota com o nome do motorista e o resumo atualizado.

### Percurso de uma entrada inválida (Violação de Regra de Negócio ou Formato)
1. **Formulário (`templates/form_rota.html`):** O usuário escolhe tipo `Universitário` com tarifa `5.00` (ou digita `"abc"` na tarifa) e envia `POST /rotas/nova`.
2. **Rota (`app.py` -> `nova_rota`):** Envia `request.form` para `validar_rota(request.form)`.
3. **Função de validação (`services.py` -> `validar_rota`):** Detecta a falha de conversão ou a violação da regra de negócio e adiciona uma mensagem clara à lista `erros`.
4. **Banco:** Nenhuma operação de gravação (`add`/`commit`) é executada, preservando a integridade do banco.
5. **Resposta:** Cada mensagem de `erros` é enviada via `flash(..., "danger")` e o template `form_rota.html` é renderizado novamente preservando os valores digitados para correção.

---

## 6. Consultas SQL Comentadas

### Consulta 1 — Relacionamento entre tabelas (`JOIN`)
**Finalidade:** Listar as rotas ordenadas por horário exibindo o nome e a identificação do motorista relacionado em vez do ID numérico (equivalente ao `Rota.query.join(Motorista)` em `app.py`).
```sql
SELECT
    r.nome AS rota,
    r.tipo,
    r.origem,
    r.horario_partida,
    r.tarifa,
    r.acessivel,
    m.nome AS motorista,
    m.identificacao
FROM rotas r
INNER JOIN motoristas m ON m.id = r.motorista_id
ORDER BY r.horario_partida ASC;
```
**Resultado esperado (com dados do `seed.py`):** 5 registros ordenados das `05:50` (`Expresso Jucurutu - Caicó` — `João Batista Araújo`) até as `17:45` (`Linha Castelo Branco - IFRN` — `Carlos Eduardo Silva`).

### Consulta 2 — Resumo dos dados (`GROUP BY`)
**Finalidade:** Contabilizar quantas rotas estão cadastradas em cada categoria de transporte para alimentar os cartões de resumo na página inicial.
```sql
SELECT
    tipo,
    COUNT(*) AS total_rotas,
    SUM(CASE WHEN acessivel = 1 THEN 1 ELSE 0 END) AS rotas_acessiveis
FROM rotas
GROUP BY tipo;
```
**Resultado esperado (com dados do `seed.py`):**
- `Municipal`: 2 rotas (1 acessível)
- `Intermunicipal`: 1 rota (1 acessível)
- `Universitário`: 2 rotas (1 acessível)

---

## 7. Registro de Testes

> **Nota metodológica:** Os casos de teste abaixo estão especificados para validação local após a execução de `python seed.py` e `python app.py`. Conforme orientação da disciplina, casos ainda não executados pela equipe estão sinalizados como `Não executado` para evitar resultados inventados — basta preencher a coluna **Resultado Observado** durante a bateria de testes do grupo.

| ID | Operação | Entrada | Resultado Esperado | Resultado Observado |
|----|----------|---------|--------------------|---------------------|
| CT01 | Cadastro válido de rota | Nome `"Linha Paraíba"`, tipo `"Municipal"`, origem `"Paraíba"`, destino `"IFRN"`, tarifa `"3.50"`, horário `"07:00"`, motorista `MOT-001`, segurança `"Cintos ok"` | Gravar no SQLite, redirecionar para `/` e exibir rota com nome do motorista | Não executado |
| CT02 | Campo obrigatório somente com espaços | Nome da rota = `"     "` | Bloquear gravação e exibir mensagem de erro informando campo obrigatório | Não executado |
| CT03 | Conversão numérica inválida | Tarifa = `"quatro"` | Bloquear gravação e informar que a tarifa deve ser numérica | Não executado |
| CT04 | Formato de horário inválido | Horário = `"25:90"` | Bloquear gravação e exigir formato `HH:MM` válido | Não executado |
| CT05 | Violação de regra de negócio (Universitário pago) | Tipo = `"Universitário"`, tarifa = `"4.00"` | Bloquear gravação e avisar que rotas universitárias devem ter tarifa `R$ 0,00` | Não executado |
| CT06 | Violação de regra de negócio (Motorista duplicado) | Novo motorista com identificação `"MOT-001"` | Bloquear gravação e informar que a identificação já existe | Não executado |
| CT07 | Filtro com e sem correspondência | Busca `"Jucurutu"` / busca `"XYZ999"` | Retornar 1 rota / exibir mensagem `"Nenhuma rota encontrada"` | Não executado |
| CT08 | Edição e exclusão de rota | Editar horário de uma rota e depois excluí-la | Persistir alteração após recarregar; remover registro e atualizar o resumo | Não executado |

---

## 8. Mapa de Rastreabilidade dos Requisitos

| Requisito | Evidência no Repositório | Estado |
|-----------|--------------------------|--------|
| **R1** — Modelagem 1:N, persistência e seed | `models.py` (`Motorista`, `Rota`, FK `motorista_id`), `seed.py` | Atendido |
| **R2** — CRUD principal, cadastro/listagem auxiliar, seleção, exibição relacionada, filtro e resumo | `app.py` (`/`, `/rotas/nova`, `/rotas/<id>/editar`, `/rotas/<id>/excluir`, `/motoristas`), `templates/index.html`, `templates/form_rota.html`, `templates/motoristas.html` | Atendido |
| **R3** — Funções separadas, validação de espaços, conversão e regra de negócio | `services.py` (`texto_valido`, `validar_motorista`, `validar_rota`, `calcular_resumo`) | Atendido |
| **R4** — Organização MVC/camadas, GET/POST e interface clara | Separação em `models.py`, `services.py`, `app.py`, `templates/` e `static/` | Atendido |
| **R5** — Execução reproduzível e dados de demonstração | `requirements.txt`, `seed.py`, `README.md` | Atendido |

---

## 9. Limitações e Contribuições dos Integrantes

### Limitações Conhecidas
- Os horários e condições de segurança dependem de atualização manual pelos administradores/comunidade.
- A funcionalidade de geolocalização (`static/geo.js`) exibe a distância aproximada do usuário ao IFRN Campus Caicó, sem rastreamento GPS em tempo real dos veículos.
- Não há exclusão de motoristas com rotas vinculadas implementada neste recorte para preservar a integridade referencial.

### Registro de Contribuições (preencher conforme divisão final do grupo)
- **João Pedro de Oliveira Silva:** *(descrever contribuição e commits)*
- **Isaac Barbosa da Costa:** *(descrever contribuição e commits)*
- **Eduardo Pereira da Costa:** *(descrever contribuição e commits)*
- **Heitor Emanuel Cavalcanti:** *(descrever contribuição e commits)*
- **Joan Pietro Fernandes de Araújo:** *(descrever contribuição e commits)*
- **André Nícolas de Oliveira Santos:** *(descrever contribuição e commits)*
- **Pedro Henrique Oliveira de Araújo:** *(descrever contribuição e commits)*
