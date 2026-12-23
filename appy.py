import streamlit as st

# --- CONFIGURAÇÃO INICIAL ---
st.set_page_config(
    page_title="Avaliação de Feedback - TCC", 
    page_icon="logo-UFRPE.ico", 
    layout="wide"
)

# Inicializa o estado de sessão para o usuário, se não existir
if 'user_id' not in st.session_state:
    st.session_state['user_id'] = None
if 'user_email' not in st.session_state:
    st.session_state['user_email'] = None

# Definição das páginas (apontando para os arquivos na pasta 'pages')
login_page = st.Page("pages/login.py", title="Entrar no Sistema", icon="🔐")
area_aluno_page = st.Page("pages/area_aluno.py", title="Área de Resolução", icon="📝")

# Lógica de Roteamento
if st.session_state['user_id'] is None:
    # Se NÃO estiver logado, a única página que existe na navegação é o Login
    pg = st.navigation([login_page])
else:
    # Se ESTIVER logado, ele esconde o login e mostra as páginas restritas
    pg = st.navigation([area_aluno_page])

# Executa a navegação
pg.run()
