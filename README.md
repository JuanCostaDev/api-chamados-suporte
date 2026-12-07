# API de Chamados de Suporte

**Estudante:** Juan Carlos Oliveira da Costa  
**Curso:** Análise e Desenvolvimento de Sistemas, UFCA  
**Disciplina:** Programação para Web

## Objetivo

Esta API registra chamados de suporte em memória e oferece o CRUD completo, com cadastro, listagem, consulta, atualização e exclusão. A documentação é gerada com Flasgger em Swagger 2.0 e pode ser testada pela Swagger UI. Os dados somem quando o servidor é reiniciado, o que é esperado nesta etapa.

## Instalação das dependências

Com o uv instalado, rode o comando abaixo na pasta do projeto. Ele cria o ambiente virtual `.venv` e instala exatamente as versões registradas no `uv.lock`.

```
uv sync --locked
```

## Como executar

Inicie o servidor com o comando abaixo. A API passa a responder em `http://localhost:5000`.

```
uv run flask --app app run --host=0.0.0.0 --port=5000
```

Evite o modo debug durante os testes. A recarga automática reinicia o servidor e apaga os dados em memória.

## Endpoints

### GET /

Confirma que a API está no ar. Retorna status `200` e `{"mensagem": "API de chamados em funcionamento"}`.

### POST /chamados

Cadastra um chamado. O corpo é um JSON com `titulo`, `descricao`, `solicitante` e `prioridade`. A API gera o `id`, define o `status` como `aberto` e responde com status `201` e o chamado criado.

### GET /chamados

Retorna status `200` e um array com todos os chamados. Sem registros, o array vem vazio.

### GET /chamados/{id}

Devolve o chamado com o identificador informado e status `200`. Quando ele não existe, a resposta é `404` com `{"mensagem": "Chamado não encontrado"}`.

### PUT /chamados/{id}

Atualiza um chamado. O corpo é um JSON com `titulo`, `descricao`, `solicitante`, `status` e `prioridade`. O `id` é preservado e a resposta traz o chamado atualizado com status `200`. Para um identificador inexistente, o retorno é `404`.

### DELETE /chamados/{id}

Remove o chamado e responde com status `204`, sem corpo. Para um identificador inexistente, o retorno é `404`.

## Documentação

Com o servidor em execução, a Swagger UI fica em `http://localhost:5000/apidocs/` e a especificação JSON em `http://localhost:5000/apispec_1.json`.

## Exemplo de cadastro

Requisição.

```
curl -i -X POST http://localhost:5000/chamados \
  -H "Content-Type: application/json" \
  -d '{"titulo": "Impressora sem conexão", "descricao": "A impressora do laboratório não aparece na rede.", "solicitante": "Ana", "prioridade": "media"}'
```

Resposta com status `201`.

```json
{
  "id": 1,
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora do laboratório não aparece na rede.",
  "solicitante": "Ana",
  "prioridade": "media",
  "status": "aberto"
}
```

## Testes

O roteiro de testes manuais feito pela Swagger UI e seus resultados estão registrados em `TESTES.md`.