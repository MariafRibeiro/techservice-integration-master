from pydantic import BaseModel, ConfigDict, EmailStr, Field

class ClienteBase(BaseModel):
    nome: str = Field(min_length=2, max_length=150)
    telefone: str | None = Field(default=None, max_length=30)

    email: EmailStr | None = None

    ativo: bool = True

class Cliente(ClienteBase):
    id_cliente: int

    model_config = ConfigDict(from_attributes=True)

class ClienteCreate(ClienteBase):
    pass

class ClienteUpdate(BaseModel):
    nome: str | None = Field(default=None, min_length=2, max_length=150)
    telefone: str | None = Field(default=None, max_length=30)
    email: EmailStr | None = None
    ativo: bool | None = None