# Alterações da Versão 1 para a Versão 2

## Novo endpoint

Foi acrescentado:

```http
GET /api/clientes/{id_cliente}
```

O endpoint:

1. recebe o ID pela URL;
2. usa uma consulta SQL parametrizada;
3. procura somente clientes ativos (`status = 1`);
4. usa `fetchone()` porque deve devolver apenas um registo;
5. devolve `404 Not Found` quando o cliente não existe;
6. devolve `500 Internal Server Error` em falhas do MySQL;
7. fecha cursor e conexão no bloco `finally`.

## Consumidor

O consumidor passou a ter um menu com duas operações:

- listar todos os clientes;
- consultar um cliente por ID.

## Versão da API

A versão foi atualizada de `1.1.0` para `1.2.0`.
