import os
import csv
import io

from datetime import date

from fastapi import FastAPI, Depends, Form, Request, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from starlette.middleware.sessions import SessionMiddleware

from sqlmodel import Session, select
from sqlalchemy.exc import IntegrityError

from database import engine, criar_tabelas, obter_sessao
from models import Movimentacao, Usuario, Categoria, Orcamento
from seguranca import gerar_hash, verificar_senha


app = FastAPI(title="Finance+")

app.add_middleware(
    SessionMiddleware,
    secret_key=os.environ["FINANCE_SECRET_KEY"],
    max_age=3600
)

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")


# ==========================================
# INICIALIZAÇÃO DO SISTEMA
# ==========================================

@app.on_event("startup")
def iniciar():
    criar_tabelas()

    with Session(engine) as sessao:
        categoria_existente = sessao.exec(
            select(Categoria).where(
                Categoria.usuario_id == None
            )
        ).first()

        if categoria_existente is None:
            categorias = [
                Categoria(
                    nome="Alimentação",
                    descricao="Gastos com alimentos"
                ),
                Categoria(
                    nome="Transporte",
                    descricao="Gastos com deslocamento"
                ),
                Categoria(
                    nome="Educação",
                    descricao="Gastos com estudos"
                ),
                Categoria(
                    nome="Lazer",
                    descricao="Gastos com entretenimento"
                ),
                Categoria(
                    nome="Saúde",
                    descricao="Gastos com saúde"
                ),
                Categoria(
                    nome="Moradia",
                    descricao="Gastos com residência"
                ),
                Categoria(
                    nome="Salário",
                    descricao="Recebimentos salariais"
                ),
                Categoria(
                    nome="Outros",
                    descricao="Demais movimentações"
                )
            ]

            sessao.add_all(categorias)
            sessao.commit()


# ==========================================
# FUNÇÕES AUXILIARES
# ==========================================

def usuario_atual(request, sessao):
    usuario_id = request.session.get("usuario_id")

    if usuario_id is None:
        return None

    usuario = sessao.get(Usuario, usuario_id)

    if usuario is None:
        request.session.clear()

    return usuario


def listar_categorias(sessao, usuario_id):
    return sessao.exec(
        select(Categoria).where(
            (Categoria.usuario_id == None) |
            (Categoria.usuario_id == usuario_id)
        ).order_by(Categoria.nome)
    ).all()


def validar_categoria(sessao, categoria_id, usuario_id):
    if categoria_id is None:
        return

    categoria = sessao.get(Categoria, categoria_id)

    if categoria is None or categoria.usuario_id not in (
        None, usuario_id
    ):
        raise HTTPException(
            status_code=400,
            detail="Categoria inválida"
        )


# ==========================================
# PÁGINA PRINCIPAL - DASHBOARD
# ==========================================

@app.get("/", response_class=HTMLResponse)
def inicio(
    request: Request,
    ano: int | None = None,
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    movimentacoes = sessao.exec(
        select(Movimentacao).where(
            Movimentacao.usuario_id == usuario.id
        )
    ).all()

    categorias = listar_categorias(sessao, usuario.id)

    nomes_categorias = {
        c.id: c.nome for c in categorias
    }

    # Totais gerais

    receitas = sum(
        m.valor for m in movimentacoes
        if m.tipo == "receita"
    )

    despesas = sum(
        m.valor for m in movimentacoes
        if m.tipo == "despesa"
    )

    saldo = receitas - despesas

    # Dados do resumo mensal

    hoje = date.today()

    receitas_mes = sum(
        m.valor for m in movimentacoes
        if m.tipo == "receita"
        and m.data.month == hoje.month
        and m.data.year == hoje.year
    )

    despesas_mes = sum(
        m.valor for m in movimentacoes
        if m.tipo == "despesa"
        and m.data.month == hoje.month
        and m.data.year == hoje.year
    )

    saldo_mes = receitas_mes - despesas_mes

    meses = [
        "Jan", "Fev", "Mar", "Abr",
        "Mai", "Jun", "Jul", "Ago",
        "Set", "Out", "Nov", "Dez"
    ]

    meses_completos = [
        "Janeiro", "Fevereiro", "Março",
        "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro",
        "Outubro", "Novembro", "Dezembro"
    ]

    mes_atual = meses_completos[hoje.month - 1]

    # ==========================================
    # FILTRO ANUAL DO GRÁFICO FINANCEIRO
    # ==========================================

    anos_disponiveis = sorted(
        {hoje.year} | {m.data.year for m in movimentacoes},
        reverse=True
    )

    ano_selecionado = (
        ano if ano in anos_disponiveis else hoje.year
    )

    grafico_receitas = [0.0] * 12
    grafico_despesas = [0.0] * 12

    for m in movimentacoes:

        if m.data.year == ano_selecionado:

            indice = m.data.month - 1

            if m.tipo == "receita":
                grafico_receitas[indice] += m.valor

            elif m.tipo == "despesa":
                grafico_despesas[indice] += m.valor

    # Totais do ano selecionado

    receitas_ano = sum(grafico_receitas)
    despesas_ano = sum(grafico_despesas)
    saldo_ano = receitas_ano - despesas_ano

    # Ordenar movimentações da mais recente
    # para a mais antiga

    movimentacoes.sort(
        key=lambda m: (m.data, m.id),
        reverse=True
    )

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "usuario": usuario,
            "movimentacoes": movimentacoes,
            "categorias": categorias,
            "nomes_categorias": nomes_categorias,
            "receitas": receitas,
            "despesas": despesas,
            "saldo": saldo,
            "receitas_mes": receitas_mes,
            "despesas_mes": despesas_mes,
            "saldo_mes": saldo_mes,
            "mes_atual": mes_atual,
            "hoje": hoje,
            "meses": meses,
            "anos_disponiveis": anos_disponiveis,
            "ano_selecionado": ano_selecionado,
            "receitas_ano": receitas_ano,
            "despesas_ano": despesas_ano,
            "saldo_ano": saldo_ano,
            "grafico_receitas": grafico_receitas,
            "grafico_despesas": grafico_despesas
        }
    )


# ==========================================
# MOVIMENTAÇÕES
# ==========================================

@app.post("/cadastrar")
def cadastrar(
    request: Request,
    descricao: str = Form(...),
    valor: float = Form(..., gt=0),
    data: date = Form(...),
    tipo: str = Form(...),
    categoria_id: int | None = Form(None),
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    if tipo not in ("receita", "despesa"):
        raise HTTPException(
            status_code=400,
            detail="Tipo inválido"
        )

    validar_categoria(
        sessao, categoria_id, usuario.id
    )

    movimentacao = Movimentacao(
        descricao=descricao,
        valor=valor,
        data=data,
        tipo=tipo,
        usuario_id=usuario.id,
        categoria_id=categoria_id
    )

    sessao.add(movimentacao)
    sessao.commit()

    return RedirectResponse("/", status_code=303)


@app.get("/editar/{id}", response_class=HTMLResponse)
def abrir_edicao(
    id: int,
    request: Request,
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    movimentacao = sessao.get(Movimentacao, id)

    if movimentacao is None or movimentacao.usuario_id != usuario.id:
        raise HTTPException(
            status_code=404,
            detail="Movimentação não encontrada"
        )

    categorias = listar_categorias(sessao, usuario.id)

    return templates.TemplateResponse(
        request=request,
        name="editar.html",
        context={
            "movimentacao": movimentacao,
            "categorias": categorias
        }
    )


@app.post("/editar/{id}")
def editar(
    id: int,
    request: Request,
    descricao: str = Form(...),
    valor: float = Form(..., gt=0),
    data: date = Form(...),
    tipo: str = Form(...),
    categoria_id: int | None = Form(None),
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    movimentacao = sessao.get(Movimentacao, id)

    if movimentacao is None or movimentacao.usuario_id != usuario.id:
        raise HTTPException(
            status_code=404,
            detail="Movimentação não encontrada"
        )

    if tipo not in ("receita", "despesa"):
        raise HTTPException(
            status_code=400,
            detail="Tipo inválido"
        )

    validar_categoria(
        sessao, categoria_id, usuario.id
    )

    movimentacao.descricao = descricao
    movimentacao.valor = valor
    movimentacao.data = data
    movimentacao.tipo = tipo
    movimentacao.categoria_id = categoria_id

    sessao.add(movimentacao)
    sessao.commit()

    return RedirectResponse("/", status_code=303)


@app.post("/excluir/{id}")
def excluir(
    id: int,
    request: Request,
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    movimentacao = sessao.get(Movimentacao, id)

    if movimentacao is None or movimentacao.usuario_id != usuario.id:
        raise HTTPException(
            status_code=404,
            detail="Movimentação não encontrada"
        )

    sessao.delete(movimentacao)
    sessao.commit()

    return RedirectResponse("/", status_code=303)


# ==========================================
# CADASTRO DE USUÁRIOS
# ==========================================

@app.get("/cadastro", response_class=HTMLResponse)
def abrir_cadastro(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="cadastro.html"
    )


@app.post("/cadastro")
def cadastrar_usuario(
    request: Request,
    nome: str = Form(...),
    email: str = Form(...),
    senha: str = Form(...),
    confirmar_senha: str = Form(...),
    sessao: Session = Depends(obter_sessao)
):
    nome = nome.strip()
    email = email.strip().lower()

    erro = None

    if not nome or not email:
        erro = "Preencha todos os campos"

    elif senha != confirmar_senha:
        erro = "As senhas não coincidem"

    elif len(senha) < 8:
        erro = "A senha deve ter pelo menos 8 caracteres"

    elif sessao.exec(
        select(Usuario).where(Usuario.email == email)
    ).first():
        erro = "E-mail já cadastrado"

    if erro:
        return templates.TemplateResponse(
            request=request,
            name="cadastro.html",
            context={
                "erro": erro,
                "nome": nome,
                "email": email
            },
            status_code=400
        )

    usuario = Usuario(
        nome=nome,
        email=email,
        senha_hash=gerar_hash(senha)
    )

    sessao.add(usuario)

    try:
        sessao.commit()

    except IntegrityError:
        sessao.rollback()

        return templates.TemplateResponse(
            request=request,
            name="cadastro.html",
            context={
                "erro": "Não foi possível cadastrar o usuário",
                "nome": nome,
                "email": email
            },
            status_code=409
        )

    return RedirectResponse("/login", status_code=303)


# ==========================================
# LOGIN E LOGOUT
# ==========================================

@app.get("/login", response_class=HTMLResponse)
def abrir_login(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="login.html"
    )


@app.post("/login")
def login(
    request: Request,
    email: str = Form(...),
    senha: str = Form(...),
    sessao: Session = Depends(obter_sessao)
):
    email = email.strip().lower()

    usuario = sessao.exec(
        select(Usuario).where(Usuario.email == email)
    ).first()

    if usuario is None or not verificar_senha(
        senha, usuario.senha_hash
    ):
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={
                "erro": "E-mail ou senha incorretos",
                "email": email
            },
            status_code=401
        )

    request.session.clear()
    request.session["usuario_id"] = usuario.id

    return RedirectResponse("/", status_code=303)


@app.post("/logout")
def logout(request: Request):
    request.session.clear()

    return RedirectResponse("/login", status_code=303)


# ==========================================
# CATEGORIAS
# ==========================================

@app.get("/categorias", response_class=HTMLResponse)
def abrir_categorias(
    request: Request,
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    categorias = listar_categorias(sessao, usuario.id)

    return templates.TemplateResponse(
        request=request,
        name="categorias.html",
        context={
            "categorias": categorias,
            "usuario": usuario
        }
    )


@app.post("/categorias/cadastrar")
def cadastrar_categoria(
    request: Request,
    nome: str = Form(...),
    descricao: str = Form(""),
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    nome = nome.strip()

    if not nome:
        raise HTTPException(
            status_code=400,
            detail="Informe o nome da categoria"
        )

    categoria = Categoria(
        nome=nome,
        descricao=descricao.strip(),
        usuario_id=usuario.id
    )

    sessao.add(categoria)
    sessao.commit()

    return RedirectResponse("/categorias", status_code=303)


@app.post("/categorias/editar/{id}")
def editar_categoria(
    id: int,
    request: Request,
    nome: str = Form(...),
    descricao: str = Form(""),
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    categoria = sessao.get(Categoria, id)

    if categoria is None or categoria.usuario_id != usuario.id:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada"
        )

    nome = nome.strip()

    if not nome:
        raise HTTPException(
            status_code=400,
            detail="Informe o nome da categoria"
        )

    categoria.nome = nome
    categoria.descricao = descricao.strip()

    sessao.add(categoria)
    sessao.commit()

    return RedirectResponse("/categorias", status_code=303)


@app.post("/categorias/excluir/{id}")
def excluir_categoria(
    id: int,
    request: Request,
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    categoria = sessao.get(Categoria, id)

    if categoria is None or categoria.usuario_id != usuario.id:
        raise HTTPException(
            status_code=404,
            detail="Categoria não encontrada"
        )

    movimentacao = sessao.exec(
        select(Movimentacao).where(
            Movimentacao.categoria_id == id
        )
    ).first()

    if movimentacao is not None:
        return templates.TemplateResponse(
            request=request,
            name="categorias.html",
            context={
                "usuario": usuario,
                "categorias": listar_categorias(
                    sessao, usuario.id
                ),
                "erro": "Esta categoria possui movimentações vinculadas."
            },
            status_code=400
        )

    orcamento = sessao.exec(
        select(Orcamento).where(
            Orcamento.categoria_id == id
        )
    ).first()

    if orcamento is not None:
        return templates.TemplateResponse(
            request=request,
            name="categorias.html",
            context={
                "usuario": usuario,
                "categorias": listar_categorias(
                    sessao, usuario.id
                ),
                "erro": "Esta categoria possui orçamentos vinculados."
            },
            status_code=400
        )

    sessao.delete(categoria)
    sessao.commit()

    return RedirectResponse("/categorias", status_code=303)


# ==========================================
# ORÇAMENTOS
# ==========================================

@app.get("/orcamentos", response_class=HTMLResponse)
def abrir_orcamentos(
    request: Request,
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    orcamentos = sessao.exec(
        select(Orcamento).where(
            Orcamento.usuario_id == usuario.id
        )
    ).all()

    categorias = listar_categorias(sessao, usuario.id)

    nomes_categorias = {
        c.id: c.nome for c in categorias
    }

    movimentacoes = sessao.exec(
        select(Movimentacao).where(
            Movimentacao.usuario_id == usuario.id,
            Movimentacao.tipo == "despesa"
        )
    ).all()

    dados_orcamentos = []

    for orcamento in orcamentos:

        gasto = sum(
            m.valor for m in movimentacoes
            if m.categoria_id == orcamento.categoria_id
            and m.data.month == orcamento.mes
            and m.data.year == orcamento.ano
        )

        restante = orcamento.valor - gasto

        percentual = (
            gasto / orcamento.valor * 100
            if orcamento.valor > 0 else 0
        )

        dados_orcamentos.append({
            "id": orcamento.id,
            "categoria_id": orcamento.categoria_id,
            "categoria": nomes_categorias.get(
                orcamento.categoria_id, "Sem categoria"
            ),
            "valor": orcamento.valor,
            "mes": orcamento.mes,
            "ano": orcamento.ano,
            "gasto": gasto,
            "restante": restante,
            "percentual": percentual
        })

    return templates.TemplateResponse(
        request=request,
        name="orcamentos.html",
        context={
            "usuario": usuario,
            "categorias": categorias,
            "orcamentos": dados_orcamentos,
            "hoje": date.today()
        }
    )


@app.post("/orcamentos/cadastrar")
def cadastrar_orcamento(
    request: Request,
    valor: float = Form(..., gt=0),
    mes: int = Form(..., ge=1, le=12),
    ano: int = Form(..., ge=1900, le=9999),
    categoria_id: int = Form(...),
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    validar_categoria(
        sessao, categoria_id, usuario.id
    )

    existente = sessao.exec(
        select(Orcamento).where(
            Orcamento.usuario_id == usuario.id,
            Orcamento.categoria_id == categoria_id,
            Orcamento.mes == mes,
            Orcamento.ano == ano
        )
    ).first()

    if existente is not None:
        return RedirectResponse(
            "/orcamentos?erro=duplicado",
            status_code=303
        )

    orcamento = Orcamento(
        valor=valor,
        mes=mes,
        ano=ano,
        usuario_id=usuario.id,
        categoria_id=categoria_id
    )

    sessao.add(orcamento)
    sessao.commit()

    return RedirectResponse(
        "/orcamentos", status_code=303
    )


@app.post("/orcamentos/editar/{id}")
def editar_orcamento(
    id: int,
    request: Request,
    valor: float = Form(..., gt=0),
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    orcamento = sessao.get(Orcamento, id)

    if orcamento is None or orcamento.usuario_id != usuario.id:
        raise HTTPException(
            status_code=404,
            detail="Orçamento não encontrado"
        )

    orcamento.valor = valor

    sessao.add(orcamento)
    sessao.commit()

    return RedirectResponse(
        "/orcamentos", status_code=303
    )


@app.post("/orcamentos/excluir/{id}")
def excluir_orcamento(
    id: int,
    request: Request,
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    orcamento = sessao.get(Orcamento, id)

    if orcamento is None or orcamento.usuario_id != usuario.id:
        raise HTTPException(
            status_code=404,
            detail="Orçamento não encontrado"
        )

    sessao.delete(orcamento)
    sessao.commit()

    return RedirectResponse(
        "/orcamentos", status_code=303
    )


# ==========================================
# RELATÓRIOS FINANCEIROS
# ==========================================

def filtrar_movimentacoes(
    sessao, usuario_id, mes, ano, categoria_id, tipo
):
    movimentacoes = sessao.exec(
        select(Movimentacao).where(
            Movimentacao.usuario_id == usuario_id
        )
    ).all()

    resultado = []

    for m in movimentacoes:

        if mes and m.data.month != mes:
            continue

        if ano and m.data.year != ano:
            continue

        if categoria_id == -1 and m.categoria_id is not None:
            continue

        if categoria_id > 0 and m.categoria_id != categoria_id:
            continue

        if tipo != "todos" and m.tipo != tipo:
            continue

        resultado.append(m)

    resultado.sort(
        key=lambda m: (m.data, m.id),
        reverse=True
    )

    return resultado


@app.get("/relatorios", response_class=HTMLResponse)
def abrir_relatorios(
    request: Request,
    mes: int | None = None,
    ano: int | None = None,
    categoria_id: int = 0,
    tipo: str = "todos",
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    hoje = date.today()

    if mes is None:
        mes = hoje.month

    if ano is None:
        ano = hoje.year

    categorias = listar_categorias(sessao, usuario.id)

    nomes_categorias = {
        c.id: c.nome for c in categorias
    }

    movimentacoes = filtrar_movimentacoes(
        sessao, usuario.id, mes, ano,
        categoria_id, tipo
    )

    receitas = sum(
        m.valor for m in movimentacoes
        if m.tipo == "receita"
    )

    despesas = sum(
        m.valor for m in movimentacoes
        if m.tipo == "despesa"
    )

    saldo = receitas - despesas

    # Agrupar despesas por categoria

    gastos_categorias = {}

    for m in movimentacoes:

        if m.tipo == "despesa":

            nome = nomes_categorias.get(
                m.categoria_id, "Sem categoria"
            )

            gastos_categorias[nome] = (
                gastos_categorias.get(nome, 0) + m.valor
            )

    meses = [
        "Janeiro", "Fevereiro", "Março",
        "Abril", "Maio", "Junho",
        "Julho", "Agosto", "Setembro",
        "Outubro", "Novembro", "Dezembro"
    ]

    return templates.TemplateResponse(
        request=request,
        name="relatorios.html",
        context={
            "usuario": usuario,
            "categorias": categorias,
            "nomes_categorias": nomes_categorias,
            "movimentacoes": movimentacoes,
            "receitas": receitas,
            "despesas": despesas,
            "saldo": saldo,
            "mes": mes,
            "ano": ano,
            "categoria_id": categoria_id,
            "tipo": tipo,
            "meses": meses,
            "grafico_categorias": list(
                gastos_categorias.keys()
            ),
            "grafico_valores": list(
                gastos_categorias.values()
            )
        }
    )


# ==========================================
# EXPORTAÇÃO DO RELATÓRIO EM CSV
# ==========================================

@app.get("/relatorios/exportar")
def exportar_relatorio(
    request: Request,
    mes: int | None = None,
    ano: int | None = None,
    categoria_id: int = 0,
    tipo: str = "todos",
    sessao: Session = Depends(obter_sessao)
):
    usuario = usuario_atual(request, sessao)

    if usuario is None:
        return RedirectResponse("/login", status_code=303)

    hoje = date.today()

    if mes is None:
        mes = hoje.month

    if ano is None:
        ano = hoje.year

    movimentacoes = filtrar_movimentacoes(
        sessao, usuario.id, mes, ano,
        categoria_id, tipo
    )

    categorias = listar_categorias(sessao, usuario.id)

    nomes_categorias = {
        c.id: c.nome for c in categorias
    }

    arquivo = io.StringIO()

    escritor = csv.writer(
        arquivo,
        delimiter=";"
    )

    escritor.writerow([
        "Data",
        "Descrição",
        "Categoria",
        "Tipo",
        "Valor (R$)"
    ])

    # Evitar que textos sejam interpretados
    # como fórmulas pelo Excel.

    def texto_seguro(texto):
        texto = str(texto)

        if texto.lstrip().startswith(
            ("=", "+", "-", "@")
        ) or texto.startswith(("\t", "\r", "\n")):
            return "'" + texto

        return texto

    for m in movimentacoes:

        escritor.writerow([
            m.data.strftime("%d/%m/%Y"),
            texto_seguro(m.descricao),
            texto_seguro(
                nomes_categorias.get(
                    m.categoria_id, "Sem categoria"
                )
            ),
            m.tipo.capitalize(),
            f"{m.valor:.2f}".replace(".", ",")
        ])

    conteudo = arquivo.getvalue().encode("utf-8-sig")

    return StreamingResponse(
        iter([conteudo]),
        media_type="text/csv; charset=utf-8",
        headers={
            "Content-Disposition":
                'attachment; filename="relatorio_finance_plus.csv"'
        }
    )