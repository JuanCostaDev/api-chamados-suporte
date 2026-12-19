import os
import sqlite3

import click
from flasgger import Swagger
from flask import Flask, g, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False
app.config["DATABASE"] = os.path.join(app.instance_path, "chamados.db")

app.config["SWAGGER"] = {"title": "API de Chamados de Suporte", "auth": {}}
template = {
    "swagger": "2.0",
    "info": {
        "title": "API de Chamados de Suporte",
        "description": "API para cadastrar, consultar, atualizar e excluir chamados de suporte, com persistência em SQLite.",
        "version": "2.0.0",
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
        "Erro": {
            "type": "object",
            "properties": {
                "mensagem": {
                    "type": "string",
                    "example": "O campo titulo é obrigatório e deve ser um texto não vazio",
                }
            },
        },
    },
}
swagger = Swagger(app, template=template)

CAMPOS_CADASTRO = ("titulo", "descricao", "solicitante", "prioridade")
CAMPOS_ATUALIZACAO = CAMPOS_CADASTRO + ("status",)


def get_db():
    if "db" not in g:
        os.makedirs(app.instance_path, exist_ok=True)
        g.db = sqlite3.connect(app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def fechar_db(erro=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


def init_db():
    db = get_db()
    with app.open_resource("schema.sql") as arquivo:
        db.executescript(arquivo.read().decode("utf-8"))
    db.commit()


@app.cli.command("init-db")
def init_db_command():
    """Cria a tabela de chamados se ela ainda não existir."""
    init_db()
    click.echo(f"Banco inicializado em {app.config['DATABASE']}")


def buscar_chamado(id_chamado):
    linha = get_db().execute(
        "SELECT id, titulo, descricao, solicitante, prioridade, status "
        "FROM chamados WHERE id = ?",
        (id_chamado,),
    ).fetchone()
    return dict(linha) if linha else None


def validar(dados, campos):
    if not isinstance(dados, dict):
        return "O corpo da requisição deve ser um objeto JSON"
    for campo in campos:
        valor = dados.get(campo)
        if not isinstance(valor, str) or not valor.strip():
            return f"O campo {campo} é obrigatório e deve ser um texto não vazio"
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
    Grava o chamado no banco SQLite, gera o identificador e define o status
    inicial como aberto.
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
      400:
        description: Corpo inválido, com campo ausente ou vazio.
        schema:
          $ref: '#/definitions/Erro'
    """
    dados = request.get_json(silent=True)
    erro = validar(dados, CAMPOS_CADASTRO)
    if erro:
        return jsonify({"mensagem": erro}), 400
    db = get_db()
    cursor = db.execute(
        "INSERT INTO chamados (titulo, descricao, solicitante, prioridade, status) "
        "VALUES (?, ?, ?, ?, ?)",
        (
            dados["titulo"],
            dados["descricao"],
            dados["solicitante"],
            dados["prioridade"],
            "aberto",
        ),
    )
    db.commit()
    return jsonify(buscar_chamado(cursor.lastrowid)), 201


@app.get("/chamados")
def listar_chamados():
    """Lista todos os chamados cadastrados.
    Consulta o banco e retorna os chamados em ordem de identificador. Quando
    não há registros, retorna um array vazio.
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
    linhas = get_db().execute(
        "SELECT id, titulo, descricao, solicitante, prioridade, status "
        "FROM chamados ORDER BY id"
    ).fetchall()
    return jsonify([dict(linha) for linha in linhas])


@app.get("/chamados/<int:id_chamado>")
def consultar_chamado(id_chamado):
    """Consulta um chamado pelo identificador.
    Busca no banco o chamado cujo id foi informado no caminho.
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
    Substitui no banco os campos editáveis do chamado e preserva o seu
    identificador. Os demais chamados não são alterados.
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
      400:
        description: Corpo inválido, com campo ausente ou vazio.
        schema:
          $ref: '#/definitions/Erro'
      404:
        description: Não existe chamado com o identificador informado.
        schema:
          $ref: '#/definitions/Mensagem'
    """
    if buscar_chamado(id_chamado) is None:
        return nao_encontrado()
    dados = request.get_json(silent=True)
    erro = validar(dados, CAMPOS_ATUALIZACAO)
    if erro:
        return jsonify({"mensagem": erro}), 400
    db = get_db()
    db.execute(
        "UPDATE chamados SET titulo = ?, descricao = ?, solicitante = ?, "
        "prioridade = ?, status = ? WHERE id = ?",
        (
            dados["titulo"],
            dados["descricao"],
            dados["solicitante"],
            dados["prioridade"],
            dados["status"],
            id_chamado,
        ),
    )
    db.commit()
    return jsonify(buscar_chamado(id_chamado))


@app.delete("/chamados/<int:id_chamado>")
def excluir_chamado(id_chamado):
    """Exclui um chamado.
    Remove o chamado do banco. A resposta não tem corpo.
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
    if buscar_chamado(id_chamado) is None:
        return nao_encontrado()
    db = get_db()
    db.execute("DELETE FROM chamados WHERE id = ?", (id_chamado,))
    db.commit()
    return "", 204