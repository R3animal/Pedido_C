import streamlit as st
from streamlit_gsheets import GSheetsConnection
import pandas as pd
from datetime import datetime, date
import os
# para envio de msg automatica para email
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

st.set_page_config(
    page_title="R3 Animal - Controle de Pedidos de Compra",
    page_icon="LogoR3.png" if os.path.exists("LogoR3.png") else "📦",
    layout="wide"
)

def enviar_aviso_email(novo_id, solicitante, setor, item, qtd, fornecedor, prioridade, justificativa, obs):
    try:
        remetente = st.secrets["EMAIL_REMETENTE"]
        senha = st.secrets["EMAIL_SENHA"]
        destinatarios = st.secrets["EMAILS_DESTINO"]

        msg = MIMEMultipart()
        msg["From"] = remetente
        msg["To"] = ", ".join(destinatarios)
        msg["Subject"] = f"[Novo Pedido #{novo_id}] {item} - {setor} ({prioridade})"

        corpo = f"""
        Um novo pedido de compra foi registrado no sistema R3 Animal!

        • ID do Pedido: {novo_id}
        • Solicitante: {solicitante}
        • Setor: {setor}
        • Item: {item}
        • Quantidade: {qtd}
        • Fornecedor sugerido ou link: {fornecedor or '-'}
        • Prioridade: {prioridade}
        • Justificativa: {justificativa or '-'}
        • Observações: {obs or '-'}

        Acesse o painel para atualizar o status e a data de entrega.
        """
        msg.attach(MIMEText(corpo, "plain", "utf-8"))

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as servidor:
            servidor.login(remetente, senha)
            servidor.sendmail(remetente, destinatarios, msg.as_string())
        return True
    except Exception as e:
        st.warning(f"Pedido salvo na planilha, mas não foi possível enviar o e-mail de aviso: {e}")
        return False

# ==========================================
# CSS PERSONALIZADO (Paleta R3 Animal + Alto Contraste)
# ==========================================
st.markdown("""
<style>
    /* Fundo principal na paleta verde suave da logo R3 */
    .stApp {
        background-color: #EEF4F2;
        color: #082921;
    }
    .block-container {
        padding-top: 1.8rem;
        padding-bottom: 2.5rem;
        max-width: 1280px;
    }

    /* Força alto contraste em TODOS os textos, rótulos e títulos */
    h1, h2, h3, h4, p, span, label, div, li {
        color: #082921;
    }
    [data-testid="stWidgetLabel"] p,
    [data-testid="stWidgetLabel"] label {
        color: #082921 !important;
        font-weight: 600 !important;
    }

    /* Cartão de aviso / descrição institucional */
    .info-box-r3 {
        background-color: #FFFFFF;
        border-left: 5px solid #0A362C;
        border-top: 1px solid #C8DDD7;
        border-right: 1px solid #C8DDD7;
        border-bottom: 1px solid #C8DDD7;
        border-radius: 8px;
        padding: 14px 18px;
        margin-top: 10px;
        margin-bottom: 18px;
        color: #082921;
        font-size: 0.96rem;
        line-height: 1.5;
        box-shadow: 0 1px 3px rgba(10, 54, 44, 0.06);
    }
    .info-box-r3 a {
        color: #0A362C;
        font-weight: 700;
        text-decoration: underline;
    }

    /* Cartões de KPI */
    [data-testid="stMetric"] {
        background-color: #FFFFFF;
        border: 1px solid #C8DDD7;
        border-radius: 12px;
        padding: 16px 20px;
        box-shadow: 0 2px 5px rgba(10, 54, 44, 0.05);
    }
    [data-testid="stMetricLabel"] p {
        font-size: 0.95rem !important;
        color: #0A362C !important;
        font-weight: 600 !important;
    }
    [data-testid="stMetricValue"] {
        font-size: 2.1rem !important;
        color: #041A15 !important;
        font-weight: 800 !important;
    }

    /* Botões principais no verde escuro da logo */
    .stButton > button[kind="primary"],
    .stFormSubmitButton > button {
        background-color: #0A362C !important;
        color: #FFFFFF !important;
        border: none !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
    }
    .stButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button:hover {
        background-color: #135344 !important;
        color: #FFFFFF !important;
    }
    .stButton > button[kind="primary"] p,
    .stFormSubmitButton > button p {
        color: #FFFFFF !important;
    }

    /* Botões secundários (ex: Atualizar lista) */
    .stButton > button:not([kind="primary"]) {
        background-color: #FFFFFF !important;
        color: #0A362C !important;
        border: 1px solid #0A362C !important;
        font-weight: 600 !important;
        border-radius: 8px !important;
    }

    /* Abas */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
        border-bottom: 2px solid #C8DDD7;
    }
    .stTabs [data-baseweb="tab"] p {
        color: #082921 !important;
        font-weight: 600 !important;
        font-size: 1rem !important;
    }
    .stTabs [aria-selected="true"] {
        border-bottom: 3px solid #0A362C !important;
    }

    /* Campos de formulário com fundo branco e borda visível */
    input, textarea, select {
        color: #041A15 !important;
        background-color: #FFFFFF !important;
    }
    /* Força o menu dropdown (selectbox/multiselect) a ter fundo branco no celular e PC */
    div[data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        color: #082921 !important;
        border-color: #C8DDD7 !important;
    }

    /* Lista suspensa que abre ao tocar no dropdown (popup) */
    div[data-baseweb="popover"],
    div[data-baseweb="popover"] > div,
    ul[data-baseweb="menu"],
    div[role="listbox"] {
        background-color: #FFFFFF !important;
        color: #082921 !important;
    }

    /* Cada opção individual dentro da lista suspensa */
    li[role="option"],
    ul[data-baseweb="menu"] li {
        background-color: #FFFFFF !important;
        color: #082921 !important;
    }

    /* Destaque da opção ao passar o dedo/mouse ou selecionada */
    li[role="option"]:hover,
    li[role="option"][aria-selected="true"],
    ul[data-baseweb="menu"] li:hover {
        background-color: #D1FAE5 !important;
        color: #041A15 !important;
    }

    /* Ícone da setinha do dropdown */
    div[data-baseweb="select"] svg {
        fill: #0A362C !important;
    }
</style>
""", unsafe_allow_html=True)

# ==========================================
# COLUNAS OFICIAIS DA PLANILHA
# ==========================================
COL_DATA = "Data solicitação"
COL_SOLICITANTE = "Solicitante / Nome"
COL_SETOR = "Setor"
COL_ITEM = "Qual item você deseja incluir no seu pedido de compra?"
COL_QTD = "Quantidade"
COL_FORNECEDOR = "Fornecedor sugerido ou link"
COL_PRIORIDADE = "Prioridade (urgente/normal)"
COL_JUSTIFICATIVA = "Justificativa do uso"
COL_OBS = "Alguma observação:"
COL_STATUS = "Status"
COL_DATA_ENTREGA = "Data de entrega"

STATUS_OPCOES = [
    "Solicitado",
    "Em cotação",
    "Aprovado",
    "Comprado",
    "Em transporte",
    "Entregue",
    "Cancelado"
]
SETORES_PADRAO = ["Manejo", "Veterinário", "Manutenção", "Administrativo", "Campo", "Outro"]

# Conexão com o Google Sheets
conn = st.connection("gsheets", type=GSheetsConnection)


def carregar_dados():
    df = conn.read(ttl=0)
    df = df.dropna(how="all")

    if "Unnamed: 9" in df.columns:
        df = df.drop(columns=["Unnamed: 9"])

    if COL_FORNECEDOR not in df.columns:
        df[COL_FORNECEDOR] = ""
    if COL_DATA_ENTREGA not in df.columns:
        df[COL_DATA_ENTREGA] = ""

    df[COL_FORNECEDOR] = df[COL_FORNECEDOR].fillna("").astype(str)
    df[COL_OBS] = df[COL_OBS].fillna("").astype(str)
    df[COL_STATUS] = df[COL_STATUS].fillna("Solicitado").astype(str)
    df[COL_PRIORIDADE] = df[COL_PRIORIDADE].fillna("Normal").astype(str)
    df[COL_DATA_ENTREGA] = df[COL_DATA_ENTREGA].fillna("").astype(str)
    return df


def salvar_dados(df_atualizado):
    conn.update(data=df_atualizado)
    st.cache_data.clear()


# ==========================================
# CORES E REALCE DA TABELA
# ==========================================
CORES_STATUS = {
    "solicitado":    "background-color: #E2E8F0; color: #334155; font-weight: 700;", # Cinza-azulado neutro
    "em cotação":    "background-color: #FEF08A; color: #854D0E; font-weight: 700;", # Amarelo vibrante
    "aprovado":      "background-color: #E9D5FF; color: #6B21A8; font-weight: 700;", # Roxo / Lilás
    "comprado":      "background-color: #DBEAFE; color: #1D4ED8; font-weight: 700;", # Azul royal claro
    "em transporte": "background-color: #FED7AA; color: #9A3412; font-weight: 700;", # Laranja suave
    "entregue":      "background-color: #DCFCE7; color: #064E3B; font-weight: 700;", # Verde claro
    "cancelado":     "background-color: #FEE2E2; color: #991B1B; font-weight: 700;", # Vermelho claro
}

CORES_PRIORIDADE = {
    "urgente": "background-color: #DC2626; color: #FFFFFF; font-weight: 700;",
    "normal":  "background-color: #E5E7EB; color: #111827; font-weight: 600;",
}


def estilizar_tabela(row):
    status_val = str(row.get(COL_STATUS, "")).strip().lower()
    prioridade_val = str(row.get(COL_PRIORIDADE, "")).strip().lower()

    if status_val == "entregue":
        estilos = ["background-color: #D1FAE5; color: #064E3B; font-weight: 500;" for _ in row.index]
    else:
        estilos = ["background-color: #FFFFFF; color: #082921;" for _ in row.index]

    for i, col in enumerate(row.index):
        if col == COL_STATUS and status_val in CORES_STATUS:
            estilos[i] = CORES_STATUS[status_val]
        elif col == COL_PRIORIDADE and prioridade_val in CORES_PRIORIDADE:
            if status_val == "entregue" and prioridade_val != "urgente":
                estilos[i] = "background-color: #D1FAE5; color: #064E3B; font-weight: 600;"
            else:
                estilos[i] = CORES_PRIORIDADE[prioridade_val]

    return estilos


# ==========================================
# CABEÇALHO COM LOGO + DESCRIÇÃO
# ==========================================
col_logo, col_titulo = st.columns([1, 4])
with col_logo:
    if os.path.exists("LogoR3.png"):
        st.image("LogoR3.png", width=210)
with col_titulo:
    st.markdown("<h1 style='margin-bottom: 0; color: #0A362C;'>Controle de Pedidos de Compra</h1>", unsafe_allow_html=True)

st.markdown("""
<div class="info-box-r3">
    Informe o responsável do setor sobre a necessidade do pedido. Depois que preencher esta solicitação,
    na aba <strong>Acompanhar Pedidos</strong> poderá verificar o <strong>ID</strong> gerado e o status atualizado.
    Se necessário confirmar os detalhes e a disponibilidade antes de o pedido ser concluído, mande mensagem para
    <a href="https://wa.me/5548991555692" target="_blank">(48) 99155-5692</a> ou envie um e-mail para
    <a href="mailto:emanuel@r3animal.org">emanuel@r3animal.org</a>.
</div>
""", unsafe_allow_html=True)

df = carregar_dados()

aba_novo, aba_acompanhar, aba_gerenciar = st.tabs([
    "➕ Novo Pedido",
    "📊 Acompanhar Pedidos",
    "🔒 Área do Gestor (Entregas)"
])

# ==========================================
# ABA 1: INSERIR NOVO PEDIDO
# ==========================================
with aba_novo:
    st.subheader("Cadastrar nova solicitação")
    with st.form("form_novo_pedido", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            solicitante = st.text_input("Solicitante / Nome *")
            setor = st.selectbox("Setor *", SETORES_PADRAO)
            item = st.text_input("Item desejado *")
            quantidade = st.text_input("Quantidade *", placeholder="Ex.: 2 unidades, 5 kg")
        with col2:
            prioridade = st.radio("Prioridade", ["Normal", "Urgente"], horizontal=True)
            fornecedor = st.text_input("Fornecedor sugerido ou link", placeholder="Ex.: Nome da loja ou https://...")
            justificativa = st.text_area("Justificativa do uso", height=80)
            observacao = st.text_input("Alguma observação:")

        enviado = st.form_submit_button("Registrar Pedido")

        if enviado:
            if not solicitante.strip() or not item.strip() or not quantidade.strip():
                st.error("Preencha os campos obrigatórios: Solicitante, Item e Quantidade.")
            else:
                novo_id = len(df)
                novo_registro = pd.DataFrame([{
                    COL_DATA: datetime.now().strftime("%d/%m/%Y %H:%M"),
                    COL_SOLICITANTE: solicitante.strip(),
                    COL_SETOR: setor,
                    COL_ITEM: item.strip(),
                    COL_QTD: quantidade.strip(),
                    COL_FORNECEDOR: fornecedor.strip(),
                    COL_PRIORIDADE: prioridade,
                    COL_JUSTIFICATIVA: justificativa.strip(),
                    COL_OBS: observacao.strip(),
                    COL_STATUS: "Solicitado",
                    COL_DATA_ENTREGA: ""
                }])
                df_atualizado = pd.concat([df, novo_registro], ignore_index=True)
                salvar_dados(df_atualizado)
                enviar_aviso_email(
                    novo_id,
                    solicitante.strip(),
                    setor,
                    item.strip(),
                    quantidade.strip(),
                    fornecedor.strip(),
                    prioridade,
                    justificativa.strip(),
                    observacao.strip()
                )
                st.success(f"Pedido **ID {novo_id}** ({item}) registrado com sucesso! Acompanhe na aba **Acompanhar Pedidos**.")
                st.rerun()

# ==========================================
# ABA 2: ACOMPANHAR E FILTRAR PEDIDOS
# ==========================================
with aba_acompanhar:
    topo_esq, topo_dir = st.columns([4, 1])
    with topo_esq:
        st.subheader("Acompanhamento em tempo real")
    with topo_dir:
        if st.button("🔄 Atualizar lista", use_container_width=True):
            st.cache_data.clear()
            st.rerun()

    # Cartões KPI
    total = len(df)
    entregues = int((df[COL_STATUS].astype(str).str.strip().str.lower() == "entregue").sum())
    pendentes = total - entregues
    urgentes = int((df[COL_PRIORIDADE].astype(str).str.strip().str.lower() == "urgente").sum())

    m1, m2, m3, m4 = st.columns(4)
    m1.metric("Total de Pedidos", total)
    m2.metric("Entregues", entregues)
    m3.metric("Pendentes", pendentes)
    m4.metric("Urgentes", urgentes)

    st.divider()

    # Filtros
    f1, f2, f3 = st.columns(3)
    with f1:
        filtro_setor = st.multiselect(
            "Filtrar por Setor",
            options=sorted(df[COL_SETOR].dropna().astype(str).unique())
        )
    with f2:
        filtro_status = st.multiselect(
            "Filtrar por Status",
            options=sorted(df[COL_STATUS].dropna().astype(str).unique())
        )
    with f3:
        busca_texto = st.text_input("Buscar item ou solicitante", placeholder="Digite para buscar...")

    df_filtrado = df.copy()
    df_filtrado.insert(0, "ID", df_filtrado.index)
    df_filtrado = df_filtrado.sort_values(by="ID", ascending=False)

    if filtro_setor:
        df_filtrado = df_filtrado[df_filtrado[COL_SETOR].astype(str).isin(filtro_setor)]
    if filtro_status:
        df_filtrado = df_filtrado[df_filtrado[COL_STATUS].astype(str).isin(filtro_status)]
    if busca_texto:
        mask = (
            df_filtrado[COL_ITEM].astype(str).str.contains(busca_texto, case=False, na=False) |
            df_filtrado[COL_SOLICITANTE].astype(str).str.contains(busca_texto, case=False, na=False)
        )
        df_filtrado = df_filtrado[mask]

    # Exibe apenas até a coluna Status (sem Data de entrega e sem Observações)
    colunas_exibicao = [
        "ID", COL_DATA, COL_SOLICITANTE, COL_SETOR, COL_ITEM, COL_QTD,
        COL_FORNECEDOR, COL_PRIORIDADE, COL_STATUS
    ]
    colunas_presentes = [c for c in colunas_exibicao if c in df_filtrado.columns]
    df_visual = df_filtrado[colunas_presentes].copy()

    df_estilizado = df_visual.style.apply(estilizar_tabela, axis=1)

    st.dataframe(
        df_estilizado,
        use_container_width=True,
        hide_index=True,
        column_config={
            "ID": st.column_config.NumberColumn("ID", width="small"),
            COL_ITEM: st.column_config.TextColumn("Item", width="large"),
            COL_QTD: st.column_config.TextColumn("Qtd", width="small"),
            COL_FORNECEDOR: st.column_config.TextColumn("Fornecedor / Link", width="medium"),
            COL_PRIORIDADE: st.column_config.TextColumn("Prioridade", width="small"),
            COL_STATUS: st.column_config.TextColumn("Status", width="medium"),
        }
    )

# ==========================================
# ABA 3: GERENCIAR ENTREGAS (Apenas Gestor)
# ==========================================
with aba_gerenciar:
    st.subheader("Atualizar Status e Data de Entrega")
    senha_digitada = st.text_input("Digite a senha do gestor para editar:", type="password")
    senha_correta = st.secrets.get("GESTOR_PASSWORD", "admin123")

    if senha_digitada == "":
        st.info("Área restrita ao gestor. Colaboradores podem acompanhar o status na aba 'Acompanhar Pedidos'.")
    elif senha_digitada != senha_correta:
        st.error("Senha incorreta.")
    else:
        st.success("Acesso liberado!")
        if df.empty:
            st.info("Nenhum pedido cadastrado ainda.")
        else:
            opcoes = [
                f"ID {idx} | {row[COL_ITEM]} ({row[COL_SOLICITANTE]} - {row[COL_STATUS]})"
                for idx, row in df.iloc[::-1].iterrows()
            ]
            escolha = st.selectbox("Selecione o pedido para atualizar", options=opcoes)
            idx_selecionado = int(escolha.split(" | ")[0].replace("ID ", ""))

            pedido_atual = df.loc[idx_selecionado]
            status_atual = str(pedido_atual[COL_STATUS])
            indice_status = STATUS_OPCOES.index(status_atual) if status_atual in STATUS_OPCOES else 0

            col_g1, col_g2 = st.columns(2)
            with col_g1:
                novo_status = st.selectbox("Novo Status", STATUS_OPCOES, index=indice_status)
            with col_g2:
                data_entrega_atual = str(pedido_atual.get(COL_DATA_ENTREGA, "")).strip()
                data_padrao = date.today()
                if data_entrega_atual:
                    try:
                        data_padrao = datetime.strptime(data_entrega_atual, "%d/%m/%Y").date()
                    except ValueError:
                        data_padrao = date.today()

                incluir_data = st.checkbox(
                    "Registrar / atualizar Data de entrega",
                    value=(novo_status == "Entregue" or bool(data_entrega_atual))
                )
                data_entrega_escolhida = st.date_input(
                    "Data de entrega",
                    value=data_padrao,
                    disabled=not incluir_data
                )

            valor_forn = "" if pd.isna(pedido_atual.get(COL_FORNECEDOR, "")) else str(pedido_atual.get(COL_FORNECEDOR, ""))
            novo_fornecedor = st.text_input("Fornecedor sugerido ou link", value=valor_forn)

            valor_obs = "" if pd.isna(pedido_atual[COL_OBS]) else str(pedido_atual[COL_OBS])
            nova_obs = st.text_input("Observação de entrega / compras", value=valor_obs)

            if st.button("Salvar Atualização", type="primary"):
                for col in [COL_STATUS, COL_FORNECEDOR, COL_OBS, COL_DATA_ENTREGA]:
                    if col in df.columns:
                        df[col] = df[col].fillna("").astype(str)

                df.at[idx_selecionado, COL_STATUS] = str(novo_status)
                df.at[idx_selecionado, COL_FORNECEDOR] = str(novo_fornecedor)
                df.at[idx_selecionado, COL_OBS] = str(nova_obs)
                df.at[idx_selecionado, COL_DATA_ENTREGA] = (
                    data_entrega_escolhida.strftime("%d/%m/%Y") if incluir_data else ""
                )
                salvar_dados(df)
                st.success(f"Pedido ID {idx_selecionado} atualizado com sucesso!")
                st.rerun()
