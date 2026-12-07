from sqlmodel import SQLModel, create_engine, Session

DATABASE_URL = "sqlite:///finance_plus.db"

engine = create_engine(
    DATABASE_URL,
    echo=True
)

def criar_tabelas():
    SQLModel.metadata.create_all(engine)

def obter_sessao():
    with Session(engine) as sessao:
        yield sessao