# EnduroMetrics — WEC Race Analysis & Strategy Dashboard
### Bento 2 (Automobilismo e Alta Performance) — manual completo de construção

> **Nome do repositório sugerido:** `endurometrics-pipeline`
> **Título no README:** *EnduroMetrics — WEC Race Analysis & Strategy Dashboard*
> **Uma linha (tagline):** *From raw Al Kamel endurance race logs to a strategy dashboard that decodes pit stops, tire degradation, and team tactics — with a deep-dive case study on Alpine's strategy at Interlagos.*

---

## Por que ESTE projeto te contrata em 2026 (Especialmente na F1 / McLaren)

Em 2026, construir pipelines de dados tradicionais (como e-commerce ou finanças) virou o padrão básico do mercado. O que faz um recrutador de uma escuderia de ponta como a **McLaren** parar tudo para olhar o seu perfil é um projeto que lida com a complexidade e a volatilidade real do automobilismo: volumes massivos de telemetria, janelas estratégicas voláteis e dados brutos de endurance.

Ao contrário da Fórmula 1, onde a biblioteca `fastf1` entrega os dados mastigados em objetos Python prontos, a FIA WEC (World Endurance Championship) exige que o engenheiro extraia dados brutos diretamente dos servidores oficiais da **Al Kamel Systems**. 

Construir um pipeline autônomo que raspa esses CSVs reais de uma corrida de 6 horas, calcula o ritmo de corrida puro desconsiderando interrupções, agrupa as voltas em *stints* reais e entrega uma análise visual completa com case study tático prova três habilidades de nível sênior:
- **Autonomia de Ingestão Extrema:** Você sabe extrair e limpar dados diretamente da fonte oficial da FIA, sem depender de pacotes de terceiros.
- **Domínio de Regras de Negócio de Motorsport:** Você entende os conceitos reais que ditam as corridas: degradação térmica de pneus, perdas de tempo em *pit lane*, e táticas de *undercut* e *overcut*.
- **Storytelling com Dados:** Você não apresenta tabelas cruas — você transforma números em narrativas visuais que contam a história da corrida e provam cientificamente por que uma estratégia funcionou ou falhou.

---

## As 5 regras de ouro (não negocie com elas)

1. **Foque na corrida-chave primeiro.** Use as 6 Horas de São Paulo (Interlagos) 2026 como seu laboratório absoluto para a v1. Estabilize a raspagem e a modelagem desse evento antes de escalar para a temporada completa.
2. **Dados de cronometragem limpos superam qualquer algoritmo.** Se o seu script falhar em tratar strings ou falhar ao mapear entradas de box, os gráficos e métricas serão completamente incorretos. Garanta a precisão das Fases 1 e 2.
3. **Mantenha o processamento desacoplado.** O cálculo estatístico de stints e ritmos de volta devem ser funções e queries puras. O Airflow atua apenas como o maestro que aciona as engrenagens.
4. **README e documentação técnica estritamente em Inglês.** O inglês é o idioma universal dentro de qualquer garagem e *pit wall* da Fórmula 1 e do automobilismo internacional.
5. **A estratégia da Alpine é o seu teste real.** O projeto só estará concluído quando o dashboard conseguir mostrar visualmente, com dados reais, como a Alpine antecipou o pit stop antes da última hora, o que deu errado, e o que poderia ter evitado.

---

## Stack

| Camada | Ferramenta | Por quê |
|---|---|---|
| Linguagem | Python 3.11 | Padrão absoluto para processamento de dados e engenharia de análise |
| Banco | PostgreSQL | Banco robusto para armazenar telemetria relacional |
| Extração | **BeautifulSoup4 + Requests** | Essencial para varrer e raspar os repositórios HTTP abertos da Al Kamel Systems |
| Transformação | **dbt** (dbt-postgres) | Essencial para criar a lógica de corrida: marts de stints, ritmo puro e perdas de box |
| Orquestração | **Apache Airflow** (Docker) | Orquestra a execução pós-corrida e automatiza a carga e o processamento |
| Containers | **Docker** + docker-compose | Elimina problemas de ambiente local e isola o ecossistema do Airflow de forma limpa |
| Visualização | **Plotly** | Gráficos interativos profissionais (hover, zoom, pan) |
| Entrega | **Streamlit** | Interface rica e interativa para exibir o dashboard analítico e o case study |

---

## Arquitetura (o fluxo)

```
Diretórios da Al Kamel Systems (CSVs Crus de Cronometragem da WEC)
                        │
                        │ Scraper em Python (BeautifulSoup, agendado via Airflow)
                        ▼
         PostgreSQL (Tabelas raw: raw_laps, raw_pits, raw_classification)
                        │
                        │ Transformações dbt (staging → marts)
                        ▼
       marts_race_analytics (stints, ritmo puro, perdas em pit, posições)
                        │
                        ▼
       Streamlit Dashboard (Plotly Interativo)
       ├── Visão Geral da Corrida (Lap Chart, Timeline de Líderes)
       ├── Análise de Pit Stops (Quem acertou, quem errou, ganho/perda)
       ├── Degradação & Ritmo por Stint (Curva de pneu por equipe)
       └── 🔥 Case Study: Estratégia da Alpine em Interlagos

   [Tudo orquestrado pelo Airflow, isolado dentro de containers Docker]
```

---

## Estrutura de pastas

```
EnduroSaoPaulo/
├── docker-compose.yml           # Sobe o PostgreSQL 16 (Alpine) com health check
├── .env / .env.example          # Variáveis de conexão ao banco
├── README.md                    # Documentação técnica em inglês (case study + quick start)
├── requirements.txt             # pandas, sqlalchemy, plotly, streamlit, dbt-postgres, etc.
├── download_race_data.py        # Downloader dos CSVs/PDFs da Al Kamel Systems
├── extract_pdfs.py              # Extrator PDF → texto (pit stops, lap charts)
├── db/
│   └── init.sql                 # Schema PostgreSQL (raw / staging / marts)
├── data/
│   ├── race/                    # CSVs e PDFs organizados por hora (01_hour_1 → 06_hour_6)
│   ├── championship/            # Standings do campeonato
│   └── 00_event_info/           # Informações do evento
├── scraping/
│   └── load_to_postgres.py      # CSV/PDF → PostgreSQL loader (8000+ linhas de laps, 184 pits, 210 classification)
├── scripts/
│   ├── alpine_analysis.py       # Script standalone de análise lap-by-lap Alpine #35
│   └── parse_svg.py             # Script de parsing do traçado da pista (Interlagos SVG)
├── dbt/
│   ├── dbt_project.yml
│   ├── profiles.yml
│   └── models/
│       ├── sources.yml          # Definição das raw tables (laps, classification, pit_stops)
│       ├── staging/
│       │   ├── stg_laps.sql         # Limpeza + is_clean_lap flag + conversão de tipos
│       │   ├── stg_pit_stops.sql    # Normalização de pit stops com driver change detection
│       │   ├── stg_classification.sql # Classificação hora a hora com gaps numéricos
│       │   └── schema.yml
│       └── marts/
│           ├── dim_cars.sql         # Dimensão: equipe, posição final, resumo de pits
│           ├── fct_stints.sql       # Fato: stints com pace, degradação, FCY laps
│           ├── fct_gap_evolution.sql # Fato: gap lap-a-lap ao líder e à BMW #15
│           ├── fct_pit_strategy.sql # Fato: comparativo de estratégia Hypercar
│           └── schema.yml
└── streamlit/
    ├── .streamlit/config.toml   # Tema dark + porta 8501
    ├── app.py                   # Landing page (hero, stats, case study preview)
    ├── pages/
    │   ├── 1_📊_Race_Overview.py    # Classificação, evolução por hora, líderes
    │   ├── 2_⛽_Pit_Strategy.py     # Timeline de pits, comparativo, durações
    │   ├── 3_🔍_Alpine_Case_Study.py # Gap evolution, root cause, what-if, veredicto
    │   └── 4_⏱️_Live_Tracker.py    # High-speed circuit replay & live telemetry
    └── utils/
        ├── charts.py            # Paleta de cores (17 carros), tema Plotly, formatadores
        ├── components.py        # Header, footer, CSS glassmorphism, setup_page()
        ├── db.py                # SQLAlchemy engine, queries aos marts e staging
        ├── i18n.py              # Internacionalização (7 idiomas: EN, PT, IT, DE, ES, FR, JA)
        ├── icons.py             # Biblioteca SVG inline (Lucide-style, sem emojis)
        └── track_data.py        # Processamento e interpolação de posições no traçado SVG
```


---

## As fases (siga em ordem, não pule)

### Fase 0 — Fundação da Garagem
**Objetivo:** Montar a infraestrutura básica e preparar o banco.
- Iniciar o repositório no GitHub com a estrutura de pastas proposta.
- Configurar o `docker-compose.yml` para erguer o PostgreSQL.
- **Pronto quando:** O ambiente sobe via docker e você consegue se conectar ao banco sem erros de permissão ou conexão.

### Fase 1 — Ingestão Autônoma (O Scraper de Corrida)
**Objetivo:** Capturar e persistir os logs de cronometragem diretamente do servidor oficial.
- Desenvolver o `scraper_alkamel.py`. Ele deve usar o BeautifulSoup para inspecionar os diretórios HTTP da Al Kamel para a corrida das 6H de São Paulo 2026, baixar os CSVs brutos de cronometragem e inseri-los nas tabelas `raw_laps` e `raw_classification`.
- Construir o `parser_timing.py` para converter os formatos de tempo tradicionais do automobilismo (como minutos:segundos.milissegundos) em floats numéricos de segundos totais.
- **Dados confirmados disponíveis:** `23_Analysis_Race_Hour 6.CSV` (8362 linhas, lap-by-lap completo) e `03_Classification_Race_Hour X.CSV` (classificação hora a hora).
- **Formato confirmado:** Separador `;`, encoding UTF-8 BOM, pit stops identificáveis via coluna `CROSSING_FINISH_LINE_IN_PIT='B'` e `PIT_TIME`.
- **Pronto quando:** O script executa de ponta a ponta e todas as voltas de todos os carros em Interlagos estão salvas de forma limpa no seu Postgres.

### Fase 2 — Modelagem dbt (A Inteligência das Pistas)
**Objetivo:** Transformar linhas cruas em métricas avançadas de motorsport.
- Configurar a pasta dbt e os modelos staging. Criar regras para ignorar ou marcar voltas realizadas sob bandeira amarela (Safety Car ou Full Course Yellow — identificáveis via `FLAG_AT_FL='FCY'`).
- Desenvolver o modelo avançado `race_stints.sql`: através de *window functions* (como `LAG` e `SUM OVER`), agrupar de forma sequencial todas as voltas dadas por um carro entre duas passagens consecutivas pelo *pit lane*.
- Calcular métricas críticas por stint: o ritmo médio de corrida, a taxa de perda de tempo por volta (degradação projetada) e o tempo total gasto na linha de boxes.
- Desenvolver `pit_strategy.sql`: análise comparativa de quando cada equipe parou, quantas voltas cada stint durou, e o ganho/perda de posição com cada parada.
- **Pronto quando:** `dbt run` + `dbt test` executam perfeitamente e retornam tabelas estruturadas com a linha cronológica de tática de cada equipe.

### Fase 3 — O Dashboard (Onde o Projeto Brilha) ⭐ *Aqui nasce o seu portfólio de automobilismo*
**Objetivo:** Dar forma visual, interativa e narrativa aos dados processados.
- Construir o `streamlit_dashboard.py` com **4 páginas principais**:

1. **Race Overview** — Classificação final, lap chart interativo mostrando a posição de cada carro ao longo das 242 voltas, e timeline de líderes.

2. **Pit Stop Analysis** — Quem parou quando, tempo de box de cada parada, quem ganhou posição com o undercut/overcut, quem perdeu posição por parar tarde demais. Gráfico comparativo de tempo total gasto em boxes por equipe.

3. **🔥 Case Study: Estratégia da Alpine (A página mais importante)**
   - Análise detalhada em 4 fases da corrida (A Estratégia, A Caçada, A Falsa Esperança e O Colapso).
   - Visualização da evolução do gap volta a volta em relação à BMW #15.
   - Análise de causa raiz da parada extra (combustível) sob condições molhadas.
   - Cenário "what-if" dinâmico mostrando a vitória projetada de ~14 segundos sem a parada extra.

4. **⏱️ Live Tracker — Simulador Visual de Pista**
   - Rastreamento dos carros Alpine #35 e BMW #15 ao vivo em um mapa 2D realista do Autódromo de Interlagos extraído via SVG.
   - Simulação acelerada com controle de timeline e botão Auto Play.
   - Painel de telemetria em tempo real com cálculo dinâmico do Gap físico/temporal, velocidade (KPH) e tempos de setor da última volta.

- **Dica crucial:** Hospede no Streamlit Cloud de graça, atualize seu GitHub e marque recrutadores técnicos. Isso prova de cara que você domina engenharia de dados aplicada a corridas.

### Fase 4 — Orquestração (Airflow)
**Objetivo:** Automatizar todo o fluxo com resiliência.
- Construir a DAG no Airflow conectando as tarefas: Scraper -> Carga Postgres -> `dbt run` -> `dbt test`.
- Adicionar políticas de retries automáticos no Airflow.
- **Nota:** Essa fase é importante mas não bloqueia o portfólio. O dashboard é o produto principal.
- **Pronto quando:** Disparar a DAG no painel do Airflow executa e completa todo o fluxo analítico em verde de forma autônoma.

### Fase 5 — Polimento e Estudo de Caso
**Objetivo:** Prender a atenção do recrutador nos primeiros 30 segundos.
- Escrever um README impecável em inglês, adicionando um diagrama visual da arquitetura técnica.
- Incluir uma seção de destaque: **"Strategic Analysis Case Study: Alpine's Strategy at the 6H of São Paulo"**, detalhando como os dados extraídos pelo seu pipeline provaram cientificamente a tentativa de undercut da equipe e o momento exato em que o plano ruiu.

---

## v2 (Próximos Passos de Desenvolvimento)
- **Live Timing Simulador (Concluído na v1.5):** Implementado diretamente no dashboard (`Live Tracker`) realizando o replay e interpolação física em tempo real das posições dos carros no traçado oficial do circuito de Interlagos extraído via SVG.
- **AI Strategy RAG Advisor:** Adicionar uma camada de IA com pgvector + sentence-transformers + LLM API para criar um conselheiro tático que responde perguntas em linguagem natural sobre a corrida.
- **Machine Learning de Janela de Box:** Implementar um modelo básico (como XGBoost) para prever a probabilidade de um carro entrar no box na volta seguinte baseado na perda de ritmo acumulada e no tempo de stint dos rivais.

---

## Pontos de Entrevista na F1 (Decore o PORQUÊ das suas decisões)
- **"Por que construir um scraper para dados da Al Kamel se existem bibliotecas abertas para outras categorias?"** → Porque na engenharia de dados real e em categorias de ponta, as soluções prontas não existem. Criar a extração do zero prova que sou autônomo, sei analisar tráfego de rede e lidar com repositórios de dados brutos e não estruturados da própria FIA.
- **"Como você evitou que períodos de Safety Car sujassem as métricas de ritmo e degradação?"** → No dbt staging, isolei e marquei todas as voltas com `FLAG_AT_FL='FCY'`. Isso garantiu que os cálculos de degradação térmica de pneu e ritmo puro refletissem apenas velocidade em pista limpa.
- **"Por que um dashboard de análise ao invés de um chatbot com IA?"** → Porque um dashboard data-driven conta a história da corrida com evidências visuais irrefutáveis. Gráficos de degradação, timelines de pit stop e comparativos de estratégia falam por si. IA pode ser uma v2, mas a análise pura é o que prova domínio real de regra de negócio de motorsport.
