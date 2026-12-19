# API de Chamados de Suporte

**Estudante:** Juan Carlos Oliveira da Costa  
**Curso:** Análise e Desenvolvimento de Sistemas, UFCA  
**Disciplina:** Programação para Web

## Objetivo

Esta é uma API de chamados de suporte feita com Flask, com os dados gravados em SQLite. Cada chamado tem `id`, `titulo`, `descricao`, `solicitante`, `prioridade` e `status`, e a API permite cadastrar, listar, consultar, atualizar e excluir. Os registros ficam no arquivo do banco, então continuam disponíveis depois que a API é reiniciada. A documentação é gerada com Flasgger e pode ser testada pela Swagger UI.

## Requisitos

É preciso ter o Git e o uv instalados. O uv baixa a versão do Python exigida pelo projeto (3.13 ou mais recente) caso ela não esteja na máquina. O SQLite já vem com o Python, então não há nada a instalar para o banco.

## Instalação das dependências

Clone o repositório e instale as dependências nas versões registradas no `uv.lock`.

```
git clone https://github.com/JuanCostaDev/api-chamados-suporte.git
cd api-chamados-suporte
uv sync --locked
```

## Como inicializar o banco

Rode o comando abaixo uma vez antes de iniciar a API.

```
uv run flask --app app init-db
```

Ele cria a pasta `instance/` e a tabela `chamados` a partir do `schema.sql`. O script usa `CREATE TABLE IF NOT EXISTS`, então o comando pode ser repetido sem apagar os registros de um banco que já foi inicializado. Para recomeçar do zero, apague o arquivo `instance/chamados.db` e rode o comando de novo. A pasta `instance/` fica fora do versionamento.

## Como executar

```
uv run flask --app app run --host=0.0.0.0 --port=5000
```

A API passa a responder em `http://localhost:5000`. Evite o modo debug durante os testes, porque a recarga reinicia o servidor.

## Documentação

Com a API em execução, a Swagger UI fica em `http://localhost:5000/apidocs/` e a especificação JSON em `http://localhost:5000/apispec_1.json`.

## Endpoints

### GET /

Confirma que a API está no ar e retorna status `200`.

### POST /chamados

Cadastra um chamado. O corpo é um JSON com `titulo`, `descricao`, `solicitante` e `prioridade`. A API gera o `id`, define o `status` como `aberto` e responde com status `201` e o chamado criado. Se algum campo estiver ausente ou vazio, a resposta é `400` com uma mensagem JSON.

### GET /chamados

Retorna status `200` e um array com todos os chamados, que vem vazio quando não há registros.

### GET /chamados/{id}

Devolve o chamado com o identificador informado e status `200`. Quando ele não existe, a resposta é `404` com `{"mensagem": "Chamado não encontrado"}`.

### PUT /chamados/{id}

Atualiza `titulo`, `descricao`, `solicitante`, `prioridade` e `status`, preservando o `id`. Responde com status `200` e o chamado atualizado. Para um identificador inexistente o retorno é `404`, e para um corpo com campo ausente ou vazio é `400`.

### DELETE /chamados/{id}

Exclui o chamado e responde com status `204`, sem corpo. Para um identificador inexistente o retorno é `404`.

## Exemplos de JSON

Corpo do cadastro, enviado em `POST /chamados`.

```json
{
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora do laboratório não aparece na rede.",
  "solicitante": "Ana",
  "prioridade": "media"
}
```

Corpo da atualização, enviado em `PUT /chamados/{id}`.

```json
{
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora continua fora da rede após reiniciar o roteador.",
  "solicitante": "Ana",
  "status": "em_andamento",
  "prioridade": "alta"
}
```

O mesmo cadastro pelo terminal.

```
curl -i -X POST http://localhost:5000/chamados \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Impressora sem conexão", "descricao": "A impressora do laboratório não aparece na rede.", "solicitante": "Ana", "prioridade": "media"}'
```

## Testes

O roteiro de testes feito pela Swagger UI, incluindo a verificação da persistência após reiniciar a API, está registrado em `TESTES.md`.