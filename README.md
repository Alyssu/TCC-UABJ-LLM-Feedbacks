# Análise comparativa de feedback gerado por LLMs para ensino de programação

Alysson Costa Pereira · Engenharia da Computação · UFRPE/UABJ · 2026  
Orientação de Anderson Pinheiro Cavalcanti

O estudo compara GPT-4o e Gemini 3.5 Flash sob duas estratégias de instrução para exercícios em Java. Dois avaliadores julgaram os mesmos 60 feedbacks. A unidade de pareamento é o feedback, identificado pela coluna `feedback`.

## Reproduzir os resultados do Capítulo 4

Em Python 3.11 ou superior, abra o terminal na raiz do projeto. A análise local não requer banco de dados nem chaves de API.

```sh
python -m pip install -r requirements.txt
python analise.py
```

O script grava em `resultados/` três gráficos em PDF e cinco arquivos CSV com separador ponto e vírgula e vírgula decimal. Os gráficos foram reconstruídos a partir dos dados e podem diferir visualmente da versão impressa.

| Arquivo | Conteúdo |
|---|---|
| tabela3.csv | Médias e desvios-padrão amostrais por avaliador |
| indicadores.csv | Concordância exata, diferença de até um ponto, divergência de dois ou mais pontos e diferença média absoluta |
| medias_prompts.csv | Médias por avaliador e estratégia |
| tabela4.csv | Médias por avaliador e modelo |
| tabela5.csv | Médias agrupadas por solução igual a 1 ou superior a 1 |

Conferência rápida das médias gerais, na ordem Prompt 1 e Prompt 2. Avaliador 1 obteve 4,07 e 2,15. Avaliador 2 obteve 3,12 e 4,77.

## Dados e seleção

A exportação continha 181 avaliações. O conjunto A reuniu duas séries completas de 60 avaliações dos mesmos itens. O conjunto B continha uma série completa e um registro isolado de outra conta. Somente A permitia a comparação pareada integral. As 120 linhas em `dados/notas.csv` apresentam 720 notas de 1 a 5. Foram removidos identificadores de conta, datas, comentários, códigos dos estudantes e textos livres. Os números de questão e feedback foram recodificados. Os números dos avaliadores seguem a Tabela 3.

Cada questão aparece em quatro combinações. As notas medem utilidade, clareza, adequação, especificidade, aprendizagem e solução. A média geral considera as cinco primeiras. Uma nota alta em solução indica maior fornecimento da resposta.

| Código de geração | TCC e dados publicados | Estratégia |
|---|---|---|
| PROMPT_1 | Fora da comparação | Solicitação direta sem avaliação pareada suficiente |
| PROMPT_2 | 1 | Questionamento socrático e mindset de crescimento |
| PROMPT_3 | 2 | Revisão pedagógica de código |

A aplicação apresenta a primeira pendência em ordem crescente de ID. Na amostra pareada, a sequência foi GPT-4o e Gemini 3.5 Flash no Prompt 1, depois GPT-4o e Gemini 3.5 Flash no Prompt 2, em blocos de 15. A interface não identificava a origem de cada resposta. A ordem fixa limita a separação dos efeitos de ordem e de condição experimental.

## Geração opcional

O notebook `feedback_questoes.ipynb` preserva as três estratégias históricas e usa um exemplo sintético em `dados/exemplo.csv`. A pasta `prompts/` contém as instruções comparadas e o modelo de entrada. Instale também `python -m pip install -r requisitos_opcionais.txt`. Configure OPENAI_API_KEY e GEMINI_API_KEY como variáveis de ambiente locais e execute o notebook a partir da raiz. As chamadas externas podem gerar custos. Os identificadores de modelo são os do notebook da pesquisa. A disponibilidade das APIs e a repetição literal dos textos não são garantidas. Os CSVs produzidos na demonstração não alimentam a análise histórica.

## Interface de coleta

O código da interface foi preservado para consulta em `appy.py`, `pages/` e `utils/`. O ponto de entrada histórico é `streamlit run appy.py`. A implantação original depende de Supabase Auth, das configurações locais SUPABASE_URL e SUPABASE_KEY e das tabelas profiles, feedbacks_base e avaliacoes_usuarios. A definição SQL e as políticas originais não acompanharam o código. O botão de retorno exclui o registro anterior para novo preenchimento. A aplicação arquivada usa um cliente compartilhado e não deve ser implantada com dados reais sem revisão do isolamento de sessões e das permissões. Nenhum acesso ao serviço original é necessário para reproduzir as estatísticas.
