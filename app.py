from flasgger import Swagger
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False

app.config["SWAGGER"] = {"title": "API de Chamados de Suporte", "auth": {}}
template = {
    "swagger": "2.0",
    "info": {
        "title": "API de Chamados de Suporte",
        "description": "API em memória para cadastrar, consultar, atualizar e excluir chamados de suporte.",
        "version": "1.0.0",
    },
    "definitions": {
        "Chamado": {
            "type": "object",
            "properties": {
                "id": {"type": "integer", "example": 1},
                "titulo": {"type": "string", "example": "Impressora sem conexão"},
                "descricao": {
                    "type": "string",
                    "example": "A impressora do laboratório não aparece na rede.",
                },
                "solicitante": {"type": "string", "example": "Ana"},
                "prioridade": {"type": "string", "example": "media"},
                "status": {"type": "string", "example": "aberto"},
            },
        },
        "Mensagem": {
            "type": "object",
            "properties": {
                "mensagem": {"type": "string", "example": "Chamado não encontrado"}
            },
        },
    },
}
swagger = Swagger(app, template=template)

chamados = []
proximo_id = 1


def buscar_chamado(id_chamado):
    for chamado in chamados:
        if chamado["id"] == id_chamado:
            return chamado
    return None


def nao_encontrado():
    return jsonify({"mensagem": "Chamado não encontrado"}), 404


@app.get("/")
def inicio():
    """Verifica se a API está em funcionamento.
    Rota inicial usada para confirmar que o servidor está no ar.
    ---
    tags:
      - Geral
    responses:
      200:
        description: A API está em funcionamento.
        schema:
          type: object
          properties:
            mensagem:
              type: string
              example: API de chamados em funcionamento
    """
    return jsonify({"mensagem": "API de chamados em funcionamento"})


@app.post("/chamados")
def cadastrar_chamado():
    """Cadastra um novo chamado.
    Gera um identificador inteiro único, define o status inicial como aberto
    e guarda o chamado em memória.
    ---
    tags:
      - Chamados
    parameters:
      - in: body
        name: corpo
        required: true
        description: Dados do chamado a ser cadastrado.
        schema:
          type: object
          required:
            - titulo
            - descricao
            - solicitante
            - prioridade
          properties:
            titulo:
              type: string
              description: Resumo curto do problema.
              example: Impressora sem conexão
            descricao:
              type: string
              description: Detalhes do problema relatado.
              example: A impressora do laboratório não aparece na rede.
            solicitante:
              type: string
              description: Nome de quem abriu o chamado.
              example: Ana
            prioridade:
              type: string
              description: Prioridade do atendimento.
              example: media
    responses:
      201:
        description: Chamado criado com sucesso, com id e status aberto.
        schema:
          $ref: '#/definitions/Chamado'
    """
    global proximo_id
    dados = request.get_json()
    chamado = {
        "id": proximo_id,
        "titulo": dados["titulo"],
        "descricao": dados["descricao"],
        "solicitante": dados["solicitante"],
        "prioridade": dados["prioridade"],
        "status": "aberto",
    }
    chamados.append(chamado)
    proximo_id += 1
    return jsonify(chamado), 201


@app.get("/chamados")
def listar_chamados():
    """Lista todos os chamados cadastrados.
    Quando não há chamados, retorna um array vazio.
    ---
    tags:
      - Chamados
    responses:
      200:
        description: Lista de chamados, vazia quando não há registros.
        schema:
          type: array
          items:
            $ref: '#/definitions/Chamado'
    """
    return jsonify(chamados)


@app.get("/chamados/<int:id_chamado>")
def consultar_chamado(id_chamado):
    """Consulta um chamado pelo identificador.
    Retorna os dados do chamado cujo id foi informado no caminho.
    ---
    tags:
      - Chamados
    parameters:
      - in: path
        name: id_chamado
        type: integer
        required: true
        description: Identificador do chamado.
        example: 1
    responses:
      200:
        description: Chamado encontrado.
        schema:
          $ref: '#/definitions/Chamado'
      404:
        description: Não existe chamado com o identificador informado.
        schema:
          $ref: '#/definitions/Mensagem'
    """
    chamado = buscar_chamado(id_chamado)
    if chamado is None:
        return nao_encontrado()
    return jsonify(chamado)


@app.put("/chamados/<int:id_chamado>")
def atualizar_chamado(id_chamado):
    """Atualiza um chamado existente.
    Substitui os campos editáveis do chamado e preserva o seu identificador.
    ---
    tags:
      - Chamados
    parameters:
      - in: path
        name: id_chamado
        type: integer
        required: true
        description: Identificador do chamado a atualizar.
        example: 1
      - in: body
        name: corpo
        required: true
        description: Novos valores dos campos editáveis.
        schema:
          type: object
          required:
            - titulo
            - descricao
            - solicitante
            - status
            - prioridade
          properties:
            titulo:
              type: string
              description: Resumo curto do problema.
              example: Impressora sem conexão
            descricao:
              type: string
              description: Detalhes do problema relatado.
              example: A impressora continua fora da rede após reiniciar o roteador.
            solicitante:
              type: string
              description: Nome de quem abriu o chamado.
              example: Ana
            status:
              type: string
              description: Situação atual do chamado.
              example: em_andamento
            prioridade:
              type: string
              description: Prioridade do atendimento.
              example: alta
    responses:
      200:
        description: Chamado atualizado, com o mesmo id.
        schema:
          $ref: '#/definitions/Chamado'
      404:
        description: Não existe chamado com o identificador informado.
        schema:
          $ref: '#/definitions/Mensagem'
    """
    chamado = buscar_chamado(id_chamado)
    if chamado is None:
        return nao_encontrado()
    dados = request.get_json()
    for campo in ("titulo", "descricao", "solicitante", "status", "prioridade"):
        chamado[campo] = dados.get(campo, chamado[campo])
    return jsonify(chamado)


@app.delete("/chamados/<int:id_chamado>")
def excluir_chamado(id_chamado):
    """Exclui um chamado.
    Remove da memória o chamado cujo id foi informado. A resposta não tem corpo.
    ---
    tags:
      - Chamados
    parameters:
      - in: path
        name: id_chamado
        type: integer
        required: true
        description: Identificador do chamado a excluir.
        example: 1
    responses:
      204:
        description: Chamado excluído, sem corpo na resposta.
      404:
        description: Não existe chamado com o identificador informado.
        schema:
          $ref: '#/definitions/Mensagem'
    """
    chamado = buscar_chamado(id_chamado)
    if chamado is None:
        return nao_encontrado()
    chamados.remove(chamado)
    return "", 204