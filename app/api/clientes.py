from fastapi import APIRouter, HTTPException, status
from mysql.connector import Error

from app.database import obter_conexao
from app.models.cliente import Cliente, ClienteCreate, ClienteUpdate

router = APIRouter(
    prefix="/api/clientes",
    tags=["Clientes"],
)


@router.get(
    "",
    response_model=list[Cliente],
    summary="Listar clientes",
    description="Consulta no MySQL todos os clientes ativos.",
)
def listar_clientes() -> list[Cliente]:
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                id_cliente,
                nome,
                telefone,
                email,
                status AS ativo
            FROM clientes
            WHERE status = 1
            ORDER BY nome
            """
        )

        return cursor.fetchall()

    except Error as erro:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao consultar a base de dados: {erro}",
        ) from erro

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None and conexao.is_connected():
            conexao.close()


@router.get(
    "/{id_cliente}",
    response_model=Cliente,
    summary="Consultar cliente por ID",
    description="Consulta no MySQL um cliente ativo através do seu ID.",
)
def consultar_cliente_por_id(id_cliente: int) -> Cliente:
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()

        cursor = conexao.cursor(dictionary=True)

        cursor.execute(
            """
            SELECT
                id_cliente,
                nome,
                telefone,
                email,
                status AS ativo
            FROM clientes
            WHERE id_cliente = %s
              AND status = 1
            """,
            (id_cliente,),
        )

        cliente = cursor.fetchone()

        if cliente is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente com ID {id_cliente} não encontrado.",
            )

        return cliente

    except HTTPException:
        raise

    except Error as erro:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao consultar a base de dados: {erro}",
        ) from erro

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None and conexao.is_connected():
            conexao.close()


@router.post(
    "",
    response_model=Cliente,
    status_code=status.HTTP_201_CREATED,
    summary="Criar cliente",
    description="Cria um novo cliente na base de dados e devolve o registo criado.",
)
def criar_cliente(dados: ClienteCreate) -> Cliente:
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute(
            """
            INSERT INTO clientes (nome, telefone, email, status)
            VALUES (%s, %s, %s, %s)
            """,
            (dados.nome, dados.telefone, dados.email, int(dados.ativo)),
        )
        conexao.commit()

        novo_id = cursor.lastrowid

        cursor.execute(
            """
            SELECT
                id_cliente,
                nome,
                telefone,
                email,
                status AS ativo
            FROM clientes
            WHERE id_cliente = %s
            """,
            (novo_id,),
        )

        cliente_criado = cursor.fetchone()

        if cliente_criado is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="O cliente foi criado, mas não pôde ser consultado.",
            )

        return cliente_criado

    except HTTPException:
        if conexao is not None and conexao.is_connected():
            conexao.rollback()
        raise

    except Error as erro:
        if conexao is not None and conexao.is_connected():
            conexao.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao criar o cliente: {erro}",
        ) from erro

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None and conexao.is_connected():
            conexao.close()


@router.put(
    "/{id_cliente}",
    response_model=Cliente,
    summary="Atualizar cliente por ID",
    description="Atualiza os campos enviados de um cliente existente e devolve o registo atualizado.",
)
def atualizar_cliente_por_id(
    id_cliente: int,
    dados: ClienteUpdate,
) -> Cliente:
    conexao = None
    cursor = None

    try:
        campos_recebidos = dados.model_dump(exclude_unset=True)

        if not campos_recebidos:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Informe pelo menos um campo para atualizar.",
            )

        if "ativo" in campos_recebidos:
            campos_recebidos["status"] = campos_recebidos.pop("ativo")

        colunas_permitidas = {"nome", "telefone", "email", "status"}
        campos_invalidos = set(campos_recebidos) - colunas_permitidas

        if campos_invalidos:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Existem campos que não podem ser atualizados.",
            )

        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute(
            "SELECT id_cliente FROM clientes WHERE id_cliente = %s",
            (id_cliente,),
        )

        if cursor.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente com ID {id_cliente} não encontrado.",
            )

        atribuicoes = ", ".join(
            f"{coluna} = %s" for coluna in campos_recebidos
        )
        valores = list(campos_recebidos.values())
        valores.append(id_cliente)

        cursor.execute(
            f"UPDATE clientes SET {atribuicoes} WHERE id_cliente = %s",
            tuple(valores),
        )
        conexao.commit()

        cursor.execute(
            """
            SELECT
                id_cliente,
                nome,
                telefone,
                email,
                status AS ativo
            FROM clientes
            WHERE id_cliente = %s
            """,
            (id_cliente,),
        )

        cliente_atualizado = cursor.fetchone()

        if cliente_atualizado is None:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="O cliente foi atualizado, mas não pôde ser consultado.",
            )

        return cliente_atualizado

    except HTTPException:
        if conexao is not None and conexao.is_connected():
            conexao.rollback()
        raise

    except Error as erro:
        if conexao is not None and conexao.is_connected():
            conexao.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao atualizar a base de dados: {erro}",
        ) from erro

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None and conexao.is_connected():
            conexao.close()


@router.delete(
    "/{id_cliente}",
    status_code=status.HTTP_200_OK,
    summary="Eliminar cliente por ID",
    description="Desativa (elimina logicamente) um cliente ativo através do seu ID.",
)
def eliminar_cliente_por_id(id_cliente: int) -> dict[str, str]:
    conexao = None
    cursor = None

    try:
        conexao = obter_conexao()
        cursor = conexao.cursor(dictionary=True)

        cursor.execute(
            "SELECT id_cliente FROM clientes WHERE id_cliente = %s AND status = 1",
            (id_cliente,),
        )

        if cursor.fetchone() is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Cliente com ID {id_cliente} não encontrado.",
            )

        cursor.execute(
            "UPDATE clientes SET status = 0 WHERE id_cliente = %s",
            (id_cliente,),
        )
        conexao.commit()

        return {"mensagem": f"Cliente com ID {id_cliente} eliminado com sucesso."}

    except HTTPException:
        if conexao is not None and conexao.is_connected():
            conexao.rollback()
        raise

    except Error as erro:
        if conexao is not None and conexao.is_connected():
            conexao.rollback()

        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Erro ao eliminar o cliente: {erro}",
        ) from erro

    finally:
        if cursor is not None:
            cursor.close()

        if conexao is not None and conexao.is_connected():
            conexao.close()