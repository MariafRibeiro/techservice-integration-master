# Comparação da Versão 0 com a Versão 1

## Visão geral

A Versão 0 era uma demonstração simples de API REST. O endpoint de clientes devolvia uma lista fixa, escrita diretamente no `main.py`.

A Versão 1 introduziu integração real com MySQL, organização por camadas, validação Pydantic e teste da ligação à base de dados.

## Alterações principais

### `main.py`

- removeu o endpoint de clientes escrito diretamente no ficheiro;
- importou e registou `clientes_router`;
- passou a testar a conexão real no endpoint `/api/status`;
- atualizou a versão da API de `1.0.0` para `1.1.0`;
- adicionou tipos de retorno e resumos para Swagger.

### `app/database.py`

Novo ficheiro responsável por:

- carregar o `.env`;
- validar variáveis obrigatórias;
- abrir conexão com MySQL;
- testar a conexão;
- fechar a conexão com segurança.

### `app/api/clientes.py`

Novo ficheiro responsável pelo endpoint `GET /api/clientes`.

A lista fixa da V0 foi substituída por uma consulta SQL:

```sql
SELECT id_cliente, nome, telefone, email, status
FROM clientes
WHERE status = 1
ORDER BY nome;
```

### `app/models/cliente.py`

Novo ficheiro com schemas Pydantic para:

- validar dados;
- tipar as respostas;
- validar emails;
- gerar documentação Swagger automaticamente;
- preparar POST e PUT futuros.

### Consumidor

O consumidor principal passou para `app/client/cliente_api.py` e foi ajustado para:

- usar `id_cliente`;
- aceitar email nulo;
- mostrar `sem email` quando necessário.

## Observação importante

O ficheiro antigo `app/cliente_api.py` ainda existe na V1 e contém o código da V0. Ele é duplicado e pode causar confusão. O consumidor atualizado é:

```text
app/client/cliente_api.py
```

Recomenda-se remover o ficheiro antigo numa próxima limpeza do projeto.
