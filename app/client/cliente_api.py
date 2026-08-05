import requests

BASE_URL = "http://127.0.0.1:8001"


def listar_clientes() -> None:
    try:
        resposta = requests.get(f"{BASE_URL}/api/clientes", timeout=10)
        resposta.raise_for_status()

        print("\nCLIENTES RECEBIDOS DA API")
        print("-" * 50)

        for cliente in resposta.json():
            print(
                f'{cliente["id_cliente"]} - '
                f'{cliente["nome"]} - '
                f'{cliente.get("email") or "sem email"}'
            )

    except requests.RequestException as erro:
        print(f"Não foi possível consultar a API: {erro}")


def consultar_cliente_por_id(id_cliente: int) -> None:
    try:
        resposta = requests.get(
            f"{BASE_URL}/api/clientes/{id_cliente}",
            timeout=10,
        )

        if resposta.status_code == 404:
            detalhe = resposta.json().get("detail", "Cliente não encontrado.")
            print(f"\n{detalhe}")
            return

        resposta.raise_for_status()
        exibir_cliente(resposta.json(), "CLIENTE RECEBIDO DA API")

    except requests.RequestException as erro:
        print(f"Não foi possível consultar a API: {erro}")


def criar_cliente() -> None:
    print("\nPreenchimento do novo cliente.")

    nome = input("Nome: ").strip()
    telefone = input("Telefone (opcional): ").strip()
    email = input("Email (opcional): ").strip()

    if not nome:
        print("O nome é obrigatório. Criação cancelada.")
        return

    dados: dict[str, str] = {"nome": nome}

    if telefone:
        dados["telefone"] = telefone
    if email:
        dados["email"] = email

    try:
        resposta = requests.post(
            f"{BASE_URL}/api/clientes",
            json=dados,
            timeout=10,
        )

        if resposta.status_code in {400, 422}:
            detalhe = resposta.json().get("detail", "Não foi possível criar o cliente.")
            print(f"\nErro: {detalhe}")
            return

        resposta.raise_for_status()
        exibir_cliente(resposta.json(), "CLIENTE CRIADO")

    except requests.RequestException as erro:
        print(f"Não foi possível criar o cliente: {erro}")


def atualizar_cliente_por_id(id_cliente: int) -> None:
    print("\nDeixe o campo vazio para manter o valor atual.")

    nome = input("Novo nome: ").strip()
    telefone = input("Novo telefone: ").strip()
    email = input("Novo email: ").strip()
    ativo = input("Ativo? [s/n]: ").strip().lower()

    dados: dict[str, str | bool] = {}

    if nome:
        dados["nome"] = nome
    if telefone:
        dados["telefone"] = telefone
    if email:
        dados["email"] = email
    if ativo in {"s", "n"}:
        dados["ativo"] = ativo == "s"

    if not dados:
        print("Nenhum campo foi informado. Atualização cancelada.")
        return

    try:
        resposta = requests.put(
            f"{BASE_URL}/api/clientes/{id_cliente}",
            json=dados,
            timeout=10,
        )

        if resposta.status_code in {400, 404, 422}:
            detalhe = resposta.json().get("detail", "Não foi possível atualizar.")
            print(f"\nErro: {detalhe}")
            return

        resposta.raise_for_status()
        exibir_cliente(resposta.json(), "CLIENTE ATUALIZADO")

    except requests.RequestException as erro:
        print(f"Não foi possível atualizar o cliente: {erro}")


def eliminar_cliente_por_id(id_cliente: int) -> None:
    confirmar = input(f"Confirma eliminar o cliente {id_cliente}? [s/n]: ").strip().lower()

    if confirmar != "s":
        print("Eliminação cancelada.")
        return

    try:
        resposta = requests.delete(
            f"{BASE_URL}/api/clientes/{id_cliente}",
            timeout=10,
        )

        if resposta.status_code == 404:
            detalhe = resposta.json().get("detail", "Cliente não encontrado.")
            print(f"\n{detalhe}")
            return

        resposta.raise_for_status()
        print(f"\n{resposta.json().get('mensagem', 'Cliente eliminado.')}")

    except requests.RequestException as erro:
        print(f"Não foi possível eliminar o cliente: {erro}")


def exibir_cliente(cliente: dict, titulo: str) -> None:
    print(f"\n{titulo}")
    print("-" * 50)
    print(f'ID:       {cliente["id_cliente"]}')
    print(f'Nome:     {cliente["nome"]}')
    print(f'Telefone: {cliente.get("telefone") or "não informado"}')
    print(f'Email:    {cliente.get("email") or "não informado"}')
    print(f'Ativo:    {cliente["ativo"]}')


def ler_id_cliente() -> int | None:
    try:
        return int(input("Informe o ID do cliente: "))
    except ValueError:
        print("O ID deve ser um número inteiro.")
        return None


def menu() -> None:
    while True:
        print("\n=== CLIENTES API ===")
        print("1 - Listar clientes")
        print("2 - Consultar cliente por ID")
        print("3 - Atualizar cliente por ID")
        print("4 - Criar cliente")
        print("5 - Eliminar cliente por ID")
        print("0 - Sair")

        opcao = input("Escolha uma opção: ").strip()

        if opcao == "1":
            listar_clientes()
        elif opcao == "2":
            id_cliente = ler_id_cliente()
            if id_cliente is not None:
                consultar_cliente_por_id(id_cliente)
        elif opcao == "3":
            id_cliente = ler_id_cliente()
            if id_cliente is not None:
                atualizar_cliente_por_id(id_cliente)
        elif opcao == "4":
            criar_cliente()
        elif opcao == "5":
            id_cliente = ler_id_cliente()
            if id_cliente is not None:
                eliminar_cliente_por_id(id_cliente)
        elif opcao == "0":
            print("Programa encerrado.")
            break
        else:
            print("Opção inválida.")


if __name__ == "__main__":
    menu()