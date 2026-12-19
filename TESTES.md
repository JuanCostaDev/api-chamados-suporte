# Testes da API com SQLite

**Estudante:** Juan Carlos Oliveira da Costa  
**Curso:** Análise e Desenvolvimento de Sistemas, UFCA  
**Disciplina:** Programação para Web

Os testes foram feitos pela Swagger UI, em `http://localhost:5000/apidocs/`, com um banco criado por `uv run flask --app app init-db`. A API foi iniciada com `uv run flask --app app run --port=5000`. Para reiniciar, o servidor foi parado com Ctrl + C e iniciado de novo com o mesmo comando, e a página do Swagger foi recarregada. Os identificadores usados vieram das respostas da API. Como o banco era novo, o primeiro chamado recebeu o `id` 1 e o segundo o `id` 2. Os códigos HTTP abaixo foram conferidos no log do servidor e nas respostas exibidas pela Swagger UI.

## Cenário 1. Cadastrar o primeiro chamado

**Operação.** `POST /chamados` com o exemplo da documentação.

**Resultado esperado.** Status 201 e o chamado criado, com `id` gerado e `status` igual a `aberto`.

**JSON enviado.**

```json
{
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora do laboratório não aparece na rede.",
  "solicitante": "Ana",
  "prioridade": "media"
}
```

**Resultado observado.** Status 201. O chamado recebeu o `id` 1, e a consulta do cenário 3 o devolveu com `"status": "aberto"`.

**Situação.** Sucesso.

## Cenário 2. Cadastrar o segundo chamado

**Operação.** `POST /chamados`

**Resultado esperado.** Status 201, `id` diferente do primeiro e `status` igual a `aberto`.

**JSON enviado.**

```json
{
  "titulo": "Sem acesso à internet",
  "descricao": "O Wi-Fi da sala 3 caiu.",
  "solicitante": "Bruno",
  "prioridade": "alta"
}
```

**Resultado observado.** Status 201 e `id` 2, com `"status": "aberto"`.

**Situação.** Sucesso.

## Cenário 3. Cadastro após reiniciar a API

**Operação.** Reinício da API, depois `GET /chamados/1` e `GET /chamados`.

**Resultado esperado.** Status 200 nas duas consultas, com os chamados cadastrados antes do reinício.

**Resultado observado.** A consulta do `id` 1 retornou status 200 com os dados da Ana. A listagem retornou status 200 com os dois chamados, o de `id` 1 e o de `id` 2.

**Situação.** Sucesso.

## Cenário 4. Atualização após reiniciar a API

**Operação.** `PUT /chamados/1`, reinício da API e `GET /chamados/1`.

**Resultado esperado.** O `PUT` retorna 200 com o mesmo `id` e os campos novos. Depois do reinício, a consulta retorna os dados atualizados.

**JSON enviado.**

```json
{
  "titulo": "Impressora sem conexão",
  "descricao": "A impressora continua fora da rede após reiniciar o roteador.",
  "solicitante": "Ana",
  "status": "em_andamento",
  "prioridade": "alta"
}
```

**Resultado observado.** O `PUT` retornou status 200. Depois do reinício, `GET /chamados/1` retornou status 200 com a descrição nova, `"status": "em_andamento"` e `"prioridade": "alta"`, mantendo `"id": 1`.

**Situação.** Sucesso.

## Cenário 5. Exclusão após reiniciar a API

**Operação.** `DELETE /chamados/1`, reinício da API, `GET /chamados/1` e `GET /chamados`.

**Resultado esperado.** O `DELETE` retorna 204 sem corpo. Depois do reinício, a consulta do `id` 1 retorna 404 com mensagem JSON e a listagem mostra apenas o chamado 2.

**Resultado observado.** O `DELETE` retornou status 204. O botão Execute foi acionado duas vezes seguidas por engano, e a segunda chamada retornou status 404, o que é o comportamento esperado para um chamado que acabou de ser excluído. Depois do reinício, `GET /chamados/1` retornou status 404 com `{"mensagem": "Chamado não encontrado"}`, e a listagem retornou status 200 com um único registro, o chamado 2 (Bruno).

**Situação.** Sucesso.

## Cenário 6. Os outros chamados não são modificados

**Operação.** Comparação do chamado 2 antes e depois da atualização e da exclusão do chamado 1.

**Resultado esperado.** O chamado 2 permanece igual ao cadastrado.

**Resultado observado.** Na listagem feita depois do `PUT` e do `DELETE`, o chamado 2 apareceu com os mesmos dados do cadastro, incluindo `"status": "aberto"` e `"prioridade": "alta"`.

**Situação.** Sucesso.

## Cenário 7. Consulta, atualização e exclusão de ID inexistente

**Operação.** `GET /chamados/999`, `PUT /chamados/999` e `DELETE /chamados/999`.

**Resultado esperado.** Status 404 com mensagem JSON nas três operações.

**JSON enviado no PUT.** O corpo de exemplo que a Swagger UI preenche para essa operação.

**Resultado observado.** As três operações retornaram status 404 com `{"mensagem": "Chamado não encontrado"}` e `content-type` igual a `application/json`.

**Situação.** Sucesso.

## Observações

A listagem com o banco vazio e uma listagem final depois do cenário 7 não foram executadas. O estado do banco ao fim dos testes foi conferido no cenário 5, com o chamado 2 preservado.

Nenhuma falha de implementação apareceu, então não foi necessária correção no código.