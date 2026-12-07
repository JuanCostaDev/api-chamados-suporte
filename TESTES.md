# Testes manuais do CRUD de chamados

**Estudante:** Juan Carlos Oliveira da Costa  
**Curso:** Análise e Desenvolvimento de Sistemas, UFCA  
**Disciplina:** Programação para Web

Os testes foram feitos pela Swagger UI, em `http://localhost:5000/apidocs/`, com o servidor recém-iniciado por `uv run flask --app app run --port=5000` e sem edição de código durante a sequência. Os identificadores usados nos passos seguintes vieram das respostas de cadastro.

## Passo 1. Listar sem registros

**Operação.** `GET /chamados`

**Resultado esperado.** Status 200 e array vazio.

**Resultado observado.** Status 200 e corpo `[]`.

**Situação.** Sucesso.

## Passo 2. Cadastrar dois chamados diferentes

**Operação.** `POST /chamados`, executado duas vezes.

**Resultado esperado.** Status 201 nos dois cadastros, com IDs distintos e status inicial `aberto`.

**JSON enviado no primeiro cadastro.**

```json
{
  "descricao": "A impressora do laboratório não aparece na rede.",
  "prioridade": "media",
  "solicitante": "Ana",
  "titulo": "Impressora sem conexão"
}
```

**JSON enviado no segundo cadastro.**

```json
{
  "titulo": "Sem acesso à internet",
  "descricao": "O Wi-Fi da sala 3 caiu.",
  "solicitante": "Bruno",
  "prioridade": "alta"
}
```

**Resultado observado.** Os dois retornaram status 201. O primeiro ficou com `id` 1 e o segundo com `id` 2, ambos com `"status": "aberto"`.

**Situação.** Sucesso.

## Passo 3. Listar os chamados

**Operação.** `GET /chamados`

**Resultado esperado.** Os dois registros cadastrados.

**Resultado observado.** Status 200 e um array com o chamado 1 (Ana) e o chamado 2 (Bruno).

**Situação.** Sucesso.

## Passo 4. Consultar cada chamado pelo ID

**Operação.** `GET /chamados/1` e `GET /chamados/2`

**Resultado esperado.** Status 200 e os dados do chamado correspondente a cada ID.

**Resultado observado.** Os dois retornaram status 200. O ID 1 trouxe o chamado da Ana e o ID 2 trouxe o chamado do Bruno.

**Situação.** Sucesso.

## Passo 5. Atualizar o primeiro chamado

**Operação.** `PUT /chamados/1`

**Resultado esperado.** Status 200, mesmo ID e campos atualizados.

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

**Resultado observado.** Status 200. A resposta manteve `"id": 1` e trouxe `"status": "em_andamento"`, `"prioridade": "alta"` e a nova descrição.

**Situação.** Sucesso.

## Passo 6. Consultar os dois chamados novamente

**Operação.** `GET /chamados/1` e `GET /chamados/2`

**Resultado esperado.** Primeiro chamado atualizado e segundo preservado.

**Resultado observado.** Os dois retornaram status 200. O chamado 1 apareceu com os valores do passo 5, e o chamado 2 continuou com `"status": "aberto"` e os dados originais do cadastro.

**Situação.** Sucesso.

## Passo 7. Excluir o primeiro chamado

**Operação.** `DELETE /chamados/1`

**Resultado esperado.** Status 204, sem corpo.

**Resultado observado.** O botão Execute foi clicado duas vezes por engano. A listagem feita logo depois mostrou apenas o chamado 2, o que confirma que o primeiro clique removeu o chamado 1. O segundo clique retornou status 404 com `{"mensagem": "Chamado não encontrado"}`, comportamento correto para um ID que já não existe. Como a interface mostra só a última resposta, o código do primeiro clique não foi visto na tela.

**Situação.** Sucesso. A remoção foi confirmada pela listagem, mas o status 204 não foi capturado na execução.

## Passo 8. Consultar o chamado excluído

**Operação.** `GET /chamados/1`

**Resultado esperado.** Status 404 e mensagem JSON informando que o chamado não foi encontrado.

**Resultado observado.** Status 404 e corpo `{"mensagem": "Chamado não encontrado"}`.

**Situação.** Sucesso.

## Passo 9. Listar novamente

**Operação.** `GET /chamados`

**Resultado esperado.** Apenas o segundo chamado.

**Resultado observado.** Status 200 e um array com um único registro, o chamado 2 (Bruno).

**Situação.** Sucesso.

## Passo 10. Atualizar e excluir um ID inexistente

**Operação.** `PUT /chamados/999` e `DELETE /chamados/999`

**Resultado esperado.** Status 404 nas duas operações, sem alterar os registros existentes.

**JSON enviado no PUT.** O mesmo corpo do passo 5.

**Resultado observado.** As duas operações retornaram status 404 com `{"mensagem": "Chamado não encontrado"}`. Uma listagem feita em seguida continuou mostrando apenas o chamado 2, sem alteração.

**Situação.** Sucesso.

## Conclusão

Nenhuma falha de implementação apareceu durante o roteiro, então não foi necessária correção no código. O único desvio foi o clique duplo no passo 7, descrito acima.