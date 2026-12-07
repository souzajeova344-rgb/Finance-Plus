from datetime import date
from sqlmodel import SQLModel, Field


class Usuario(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str
    email: str = Field(unique=True, index=True)
    senha_hash: str


class Categoria(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    nome: str
    descricao: str
    usuario_id: int | None = Field(
        default=None,
        foreign_key="usuario.id"
    )


class Movimentacao(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    descricao: str
    valor: float
    data: date
    tipo: str
    usuario_id: int = Field(foreign_key="usuario.id")
    categoria_id: int | None = Field(
        default=None,
        foreign_key="categoria.id"
    )


class Orcamento(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    valor: float
    mes: int = Field(ge=1, le=12)
    ano: int

    usuario_id: int = Field(
        foreign_key="usuario.id"
    )

    categoria_id: int = Field(
        foreign_key="categoria.id"
    )