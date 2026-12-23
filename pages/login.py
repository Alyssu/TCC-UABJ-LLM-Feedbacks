import streamlit as st
from utils.supabase_cliente import supabase

st.title("Acesso ao Sistema 🎓")
st.write("Faça login para acessar suas questões e avaliações.")

# Cria as abas de Login e Cadastro
aba_login, aba_cadastro = st.tabs(["Entrar", "Criar Conta"])

# ==========================================
# ABA 1: LOGIN
# ==========================================
with aba_login:
    st.subheader("Já tenho uma conta")
    
    # Usar st.form ajuda a enviar os dados só quando o usuário aperta "Enter"
    with st.form("form_login"):
        email_login = st.text_input("E-mail")
        senha_login = st.text_input("Senha", type="password")
        submit_login = st.form_submit_button("Entrar")

        if submit_login:
            if not email_login or not senha_login:
                st.warning("Preencha e-mail e senha.")
            else:
                try:
                    # Chama o Supabase para validar as credenciais
                    response = supabase.auth.sign_in_with_password({
                        "email": email_login,
                        "password": senha_login
                    })
                    
                    # Se não der erro, salva o ID e o Email do usuário na sessão
                    st.session_state['user_id'] = response.user.id
                    st.session_state['user_email'] = response.user.email
                    
                    st.success("Login realizado com sucesso! Redirecionando...")
                    
                    # Recarrega a página. Ao fazer isso, o app.py percebe que o user_id 
                    # não é mais nulo e esconde esta tela de login.
                    st.rerun() 
                    
                except Exception as e:
                    st.error("Erro ao fazer login: Usuário ou senha incorretos.")

# ==========================================
# ABA 2: CADASTRO
# ==========================================
with aba_cadastro:
    st.subheader("Novo Avaliador")
    
    with st.form("form_cadastro"):
        email_cad = st.text_input("E-mail")
        senha_cad = st.text_input("Senha", type="password", help="A senha deve ter no mínimo 6 caracteres.")
        submit_cad = st.form_submit_button("Cadastrar")

        if submit_cad:
            if not email_cad or not senha_cad:
                st.warning("Preencha todos os campos.")
            elif len(senha_cad) < 6:
                st.warning("A senha deve ter pelo menos 6 caracteres.")
            else:
                try:
                    # Chama o Supabase para criar o novo usuário
                    response = supabase.auth.sign_up({
                        "email": email_cad,
                        "password": senha_cad
                    })
                    
                    st.success("Conta criada com sucesso! Volte para a aba 'Entrar' para fazer o login.")
                except Exception as e:
                    # Retorna o erro exato caso o email já exista, por exemplo
                    st.error(f"Erro ao criar conta: {e}")