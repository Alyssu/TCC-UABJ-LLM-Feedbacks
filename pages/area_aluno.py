import streamlit as st
import random
import streamlit.components.v1 as components
from utils.supabase_cliente import supabase

# Garante que o usuário tem ID na sessão (prevenido pelo app.py, mas boa prática)
user_id = st.session_state.get('user_id')

if not user_id:
    st.error("Usuário não autenticado.")
    st.stop()

# --- 1. SISTEMA DE DISTRIBUIÇÃO A/B ---
resposta_perfil = supabase.table("profiles").select("conjunto_atribuido").eq("id", user_id).execute()
conjunto_do_usuario = resposta_perfil.data[0].get("conjunto_atribuido")

if not conjunto_do_usuario:
    # Lógica de balanceamento
    contagem = supabase.table("profiles").select("conjunto_atribuido").execute()
    total_a = sum(1 for p in contagem.data if p.get('conjunto_atribuido') == 'A')
    total_b = sum(1 for p in contagem.data if p.get('conjunto_atribuido') == 'B')
    
    conjunto_do_usuario = 'A' if total_a <= total_b else 'B'
    supabase.table("profiles").update({"conjunto_atribuido": conjunto_do_usuario}).eq("id", user_id).execute()
    st.toast(f"Você foi alocado automaticamente para o Conjunto {conjunto_do_usuario}!", icon="🎯")

# --- 2. BUSCA DE DADOS (ESTADO DA FILA) ---
# Busca o estoque de feedbacks (60 itens) pertencentes a este usuário
resposta_feedbacks = supabase.table("feedbacks_base").select("*").eq("conjunto", conjunto_do_usuario).order("id").execute()
feedbacks_para_avaliar = resposta_feedbacks.data

# Busca as questões já avaliadas por este usuário
resposta_avaliados = supabase.table("avaliacoes_usuarios").select("feedback_id").eq("user_id", user_id).execute()
ids_ja_avaliados = [item['feedback_id'] for item in resposta_avaliados.data]

# Filtra as pendentes
feedbacks_pendentes = [f for f in feedbacks_para_avaliar if f['id'] not in ids_ja_avaliados]

# Controle de histórico local para o botão "Anterior"
if 'history' not in st.session_state:
    st.session_state.history = []

# --- 3. BARRA LATERAL (SIDEBAR) ---
with st.sidebar:
    st.header("📊 Progresso do Teste")
    
    pendentes = len(feedbacks_pendentes)
    concluidas = len(ids_ja_avaliados)
    total = len(feedbacks_para_avaliar)
    
    st.progress(concluidas / total if total > 0 else 0.0)
    st.write(f"**{concluidas}** avaliações concluídas.")
    st.write(f"**{pendentes}** questões restantes.")
    
    st.divider()
    st.info("💡 **Guia Rápido:**\n"
            "Avalie a qualidade pedagógica do feedback oculto utilizando a escala de 1 (Discordo) a 5 (Concordo).")

    # O botão de Logoff
    if st.button("🚪 Sair", use_container_width=True):
        # 1. Limpa todas as variáveis da sessão atual
        st.session_state.clear()
        
        # 2. Recarrega a página. Como a sessão foi limpa, 
        # o seu app automaticamente voltará para a tela de login
        st.rerun()

# --- VERIFICAÇÃO DE CONCLUSÃO ---
if pendentes == 0:
    st.balloons()
    st.success("🎉 Todas as avaliações foram concluídas! Muito obrigado pela participação.")
    
    # Adicionado um botão para permitir ao usuário voltar e editar a última caso tenha terminado e se arrependido
    if len(st.session_state.history) > 0:
        if st.button("⏪ Revisar Última Avaliação"):
            ultimo_id_avaliado = st.session_state.history.pop()
            supabase.table("avaliacoes_usuarios").delete().eq("user_id", user_id).eq("feedback_id", ultimo_id_avaliado).execute()
            st.rerun()
    st.stop()

# Pega o primeiro item da lista de pendentes
linha_atual = feedbacks_pendentes[0]
current_id = linha_atual['id']

# --- FORÇAR SCROLL PARA O TOPO ---
if st.session_state.get('scroll_top', False):
    js_scroll = """
    <script>
        var body = window.parent.document.querySelector(".main");
        if (body) { body.scrollTop = 0; }
        window.scrollTo(0, 0);
    </script>
    """
    components.html(js_scroll, height=0)
    st.session_state.scroll_top = False

# --- ÁREA PRINCIPAL ---
st.title("Sistema de Avaliação de Feedbacks")
st.caption("Foco: Análise Comparativa de Feedback Gerado por LLMs para Ensino de Programação")

# --- SEÇÃO 1: CONTEXTO DA QUESTÃO ---
with st.expander(f"📌 Ver Enunciado e Solução do Aluno (Questão Original: {linha_atual.get('id_questao_original')})", expanded=False):
    col_enunciado, col_codigo = st.columns(2)
    
    with col_enunciado:
        st.markdown("### Enunciado da Questão")
        st.info(linha_atual.get('enunciado', 'Enunciado indisponível.'))
    
    with col_codigo:
        st.markdown("### Código do Aluno")
        st.code(linha_atual.get('resposta_aluno', '// Código indisponível'), language='java')

st.divider()

# --- SEÇÃO 2: FEEDBACK AVALIADO ---
st.subheader("💬 Feedback Gerado pela IA")
st.caption("O modelo gerador está oculto para garantir a imparcialidade.")

texto_feedback = linha_atual.get('feedback_gerado', 'Feedback não encontrado.')
st.success(f"**Feedback:**\n\n{texto_feedback}")

st.divider()

# --- SEÇÃO 3: FORMULÁRIO DE AVALIAÇÃO ---
st.header("📋 Critérios de Avaliação Pedagógica")
st.write("Escala: **1 = Discordo Totalmente** | **5 = Concordo Totalmente**")

with st.form(key=f"form_avaliacao_{current_id}"):
    escala = [1, 2, 3, 4, 5]
    
    col1, col2 = st.columns(2)

    # Como sempre abrimos uma questão pendente e vazia, deixamos o index no meio (2 = nota 3)
    with col1:
        utilidade = st.radio("1. Utilidade: Ajuda a avançar na resolução.", escala, index=2, horizontal=True)
        clareza = st.radio("2. Clareza: O feedback foi fácil de entender.", escala, index=2, horizontal=True)
        adequacao = st.radio("3. Adequação: Relacionado ao código e ao erro.", escala, index=2, horizontal=True)

    with col2:
        especificidade = st.radio("4. Especificidade: Indicou um próximo passo concreto.", escala, index=2, horizontal=True)
        aprendizagem = st.radio("5. Aprendizagem: Facilita a compreensão do conceito.", escala, index=2, horizontal=True)
        
        st.markdown("<span style='color:#ff4b4b; font-weight:bold'>6. Solução Excessiva (Atenção):</span>", unsafe_allow_html=True)
        solucao = st.radio("O feedback entregou código pronto ou a resposta direta.", escala, index=2, horizontal=True)

    st.markdown("### Comentários Adicionais")
    comentarios = st.text_area("Observações qualitativas (Opcional)", placeholder="Identificou algum traço de questionamento socrático específico? Digite aqui...")

    st.divider()

    col_ant, _, col_prox = st.columns([1, 4, 1])
    
    has_history = len(st.session_state.history) > 0

    with col_ant:
        submit_anterior = st.form_submit_button(
            label="⏪ Anterior", 
            use_container_width=True, 
            disabled=not has_history
        )

    with col_prox:
        submit_proximo = st.form_submit_button(
            label="Salvar e Próximo 🚀", 
            use_container_width=True
        )

# --- TRATAMENTO DAS AÇÕES ---
if submit_anterior and has_history:
    prev_id = st.session_state.history.pop()
    
    # Deleta a última avaliação para que ela volte para a lista de pendentes
    try:
        supabase.table("avaliacoes_usuarios").delete().eq("user_id", user_id).eq("feedback_id", prev_id).execute()
        st.session_state.scroll_top = True
        st.rerun()
    except Exception as e:
        st.error(f"Erro ao retornar a questão: {e}")
        st.session_state.history.append(prev_id)

if submit_proximo:
    # INSERT na tabela de avaliações do Supabase
    try:
        supabase.table("avaliacoes_usuarios").insert({
            "user_id": user_id,
            "feedback_id": current_id,
            "nota_utilidade": utilidade,
            "nota_clareza": clareza,
            "nota_adequacao": adequacao,
            "nota_especificidade": especificidade,
            "nota_aprendizagem": aprendizagem,
            "nota_solucao": solucao,
            "comentarios": comentarios
        }).execute()
        
        # Adiciona no histórico para permitir voltar
        st.session_state.history.append(current_id)
        
        st.toast(f'Avaliação {current_id} salva com sucesso!', icon='✅')
        st.session_state.scroll_top = True
        st.rerun()
        
    except Exception as e:
        st.error(f"⚠️ Falha ao salvar a avaliação: {e}")