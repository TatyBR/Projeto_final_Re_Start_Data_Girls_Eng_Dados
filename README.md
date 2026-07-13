# 📊 🤖 Pipeline ETL Automatizado — Credit Score Classification

### Bootcamp (Re)Start · Trilha Engenharia de Dados · Data Girls
![License](https://img.shields.io/badge/license-MIT-blue.svg)
---

## 📌 Sobre o Projeto

Este projeto foi desenvolvido como projeto final da **4ª edição do Bootcamp (Re)Start — Trilha de Engenharia de Dados**, promovido pela Data Girls.

O objetivo é construir um **pipeline ETL automatizado** simulando uma etapa real de um projeto de Engenharia de Dados. O pipeline será responsável por coletar, transformar, validar e armazenar dados de clientes da empresa fictícia **Data Girls Finance**, uma fintech especializada em análise de crédito. Os dados processados devem ficar prontos para serem utilizados por equipes de Analytics e Crédito na construção de modelos de score de crédito, análises de risco e tomada de decisão.

---

## 📋 Caracterísitcas dos Dados

O dataset base utilizado é o [Credit Score Classification](https://www.kaggle.com/datasets/parisrohan/credit-score-classification), disponível no Kaggle.

Ele é composto por 2 arquivos: train.csv e test.csv, estão delimitados por vírgula (,) e possuem a seguinte estrutura:

- Dataset Train (`train.csv`) — 100.000 registros:

| #  | Coluna                       | Tipo    | Descrição                                                |
| -- | ---------------------------- | ------- | ---------------------------------------------------------- |
| 0  | `ID`                       | str     | Identificador único do registro                           |
| 1  | `Customer_ID`              | str     | Identificador único do cliente                            |
| 2  | `Month`                    | str     | Mês de referência do registro                            |
| 3  | `Name`                     | str     | Nome do cliente                                            |
| 4  | `Age`                      | str     | Idade do cliente                                           |
| 5  | `SSN`                      | str     | Número de segurança social                               |
| 6  | `Occupation`               | str     | Profissão do cliente                                      |
| 7  | `Annual_Income`            | str     | Renda anual                                                |
| 8  | `Monthly_Inhand_Salary`    | float64 | Salário líquido mensal                                   |
| 9  | `Num_Bank_Accounts`        | int64   | Quantidade de contas bancárias                            |
| 10 | `Num_Credit_Card`          | int64   | Quantidade de cartões de crédito                         |
| 11 | `Interest_Rate`            | int64   | Taxa de juros                                              |
| 12 | `Num_of_Loan`              | str     | Quantidade de empréstimos                                 |
| 13 | `Type_of_Loan`             | str     | Tipo de empréstimo                                        |
| 14 | `Delay_from_due_date`      | int64   | Dias de atraso no pagamento                                |
| 15 | `Num_of_Delayed_Payment`   | str     | Quantidade de pagamentos atrasados                         |
| 16 | `Changed_Credit_Limit`     | str     | Variação do limite de crédito                           |
| 17 | `Num_Credit_Inquiries`     | float64 | Quantidade de consultas de crédito                        |
| 18 | `Credit_Mix`               | str     | Mix de crédito                                            |
| 19 | `Outstanding_Debt`         | str     | Saldo devedor restante                                     |
| 20 | `Credit_Utilization_Ratio` | float64 | Razão de utilização do crédito                         |
| 21 | `Credit_History_Age`       | str     | Histórico de crédito do cliente, contato em anos e meses |
| 22 | `Payment_of_Min_Amount`    | str     | Pagamento do valor mínimo                                 |
| 23 | `Total_EMI_per_month`      | float64 | Total de parcelas mensais                                  |
| 24 | `Amount_invested_monthly`  | str     | Valor investido mensalmente                                |
| 25 | `Payment_Behaviour`        | str     | Comportamento de pagamento                                 |
| 26 | `Monthly_Balance`          | object  | Saldo mensal                                               |
| 27 | `Credit_Score`             | str     | Classificação de crédito (Good/Standard/Poor)           |

- Dataset Test (`test.csv`) — 50.000 registros:

| #  | Coluna                       | Tipo    | Descrição                                                |
| -- | ---------------------------- | ------- | ---------------------------------------------------------- |
| 0  | `ID`                       | str     | Identificador único do registro                           |
| 1  | `Customer_ID`              | str     | Identificador único do cliente                            |
| 2  | `Month`                    | str     | Mês de referência do registro                            |
| 3  | `Name`                     | str     | Nome do cliente                                            |
| 4  | `Age`                      | str     | Idade do cliente                                           |
| 5  | `SSN`                      | str     | Número de segurança social                               |
| 6  | `Occupation`               | str     | Profissão do cliente                                      |
| 7  | `Annual_Income`            | str     | Renda anual                                                |
| 8  | `Monthly_Inhand_Salary`    | float64 | Salário líquido mensal                                   |
| 9  | `Num_Bank_Accounts`        | int64   | Quantidade de contas bancárias                            |
| 10 | `Num_Credit_Card`          | int64   | Quantidade de cartões de crédito                         |
| 11 | `Interest_Rate`            | int64   | Taxa de juros                                              |
| 12 | `Num_of_Loan`              | str     | Quantidade de empréstimos                                 |
| 13 | `Type_of_Loan`             | str     | Tipo de empréstimo                                        |
| 14 | `Delay_from_due_date`      | int64   | Dias de atraso no pagamento                                |
| 15 | `Num_of_Delayed_Payment`   | str     | Quantidade de pagamentos atrasados                         |
| 16 | `Changed_Credit_Limit`     | str     | Variação do limite de crédito                           |
| 17 | `Num_Credit_Inquiries`     | float64 | Quantidade de consultas de crédito                        |
| 18 | `Credit_Mix`               | str     | Mix de crédito                                            |
| 19 | `Outstanding_Debt`         | str     | Saldo devedor restante                                     |
| 20 | `Credit_Utilization_Ratio` | float64 | Razão de utilização do crédito                         |
| 21 | `Credit_History_Age`       | str     | Histórico de crédito do cliente, contato em anos e meses |
| 22 | `Payment_of_Min_Amount`    | str     | Pagamento do valor mínimo                                 |
| 23 | `Total_EMI_per_month`      | float64 | Total de parcelas mensais                                  |
| 24 | `Amount_invested_monthly`  | str     | Valor investido mensalmente                                |
| 25 | `Payment_Behaviour`        | str     | Comportamento de pagamento                                 |
| 26 | `Monthly_Balance`          | str     | Saldo mensal                                               |

> **Nota:** O dataset `test.csv` não possui a coluna `Credit_Score` — ela é a variável alvo presente apenas no `train.csv`.

---

## 🏗️ Arquitetura do Pipeline

![Arquitetura_Pipeline](assets/arquitetura.png)

Todo o processo é orquestrado pelo **Apache Airflow** rodando em containers **Docker**.

---

## 🗂️ Estrutura do Projeto

```
Projeto_final_Re_Start_Data_Girls_Eng_Dados/
│
├── assets/                      # arquivos png
│
├── dags/
│   └── dag_pipeline.py          # DAG do Airflow
│
├── src/
│   ├── config/
│   │   ├── .env                 # Variáveis de ambiente
│   │   └── credentials.json     # Credenciais GCP (não sobe ao GitHub)
│   ├── extracao_gcp.py          # Extração dos dados do Kaggle
│   ├── transformacao_gcp.py     # Transformação e limpeza (camada Silver)
│   ├── analise_gcp.py           # Enriquecimento dos dados (camada Gold)
│   ├── upload_gcp.py            # Upload para o GCP
│   └── bigquery_gcp.py          # Carga no BigQuery
│
├── dataset/
│   ├── raw/                     # Dados brutos
│   ├── silver/                  # Dados transformados
│   └── gold/                    # Dados prontos para análise
│
├── logs/                        # Logs de execução
├── plugins/                     # Plugins do Airflow
├── scripts_não_usados/          # Scripts de desenvolvimento
├── .gitignore
├── docker-compose.yaml
└── README.md
└── requirements.txt
```

---

## ⚙️ Tecnologias Utilizadas

| Tecnologia             | Uso                                      |
| ---------------------- | ---------------------------------------- |
| Python 3.12            | Linguagem principal                      |
| Apache Airflow 2.9     | Orquestração do pipeline               |
| Docker                 | Containerização do Airflow             |
| Kaggle API (kagglehub) | Extração dos dados                     |
| Google Cloud Storage   | Armazenamento em nuvem (raw/silver/gold) |
| Google BigQuery        | Banco de dados analítico                |
| Power BI               | Dashboard e visualização               |
| Pandas                 | Manipulação de dados                   |
| Python-dotenv          | Gerenciamento de variáveis de ambiente  |

---

## 🔄 Etapas do Pipeline

As etapas do pipeline são responsáveis por organizar os dados utilizando a **🥉Arquitetura Medallion**, garantindo qualidade, rastreabilidade e organização em camadas progressivas de refinamento.

![arq_medalhao](assets/arquitetura_medalhao.png)

### 1. Extração (`extracao_gcp.py`)

- Conexão com a API do Kaggle via `kagglehub`.
- Download dos arquivos `train.csv` e `test.csv`.
- Concatenação dos datasets em um único DataFrame: `df_total.csv`.
- Upload direto para a camada `raw/` no Google Cloud Storage, onde os dados permanecem brutos como vieram da fonte.

![camada_raw](assets/camada_raw.png)

### 2. Transformação (`transformacao_gcp.py`)

- Leitura do arquivo da camada `raw/` do GCP.
- Seleção das colunas relevantes para análise: Remoção das colunas ID e NAME.
- Normalização dos nomes das colunas (com lowercase).
- Verificando se há dados duplicados.
- Remoção do caracterer '_' de algumas colunas e conversão destas colunas para tipos numéricos. Colunas afetadas: "age","annual_income", "num_of_loan", "num_of_delayed_payment", "changed_credit_limit", "outstanding_debt",    "amount_invested_monthly" e "monthly_balance".
- Substituição de idades inválidas (negativas ou acima de 70 anos) pela moda do cliente (considerando customer_id).
- Substituiçã de valores negativos pela moda do cliente (considerando customer_id). Colunas afetadas: "num_of_loan", "delay_from_due_date", "num_of_delayed_payment" e "changed_credit_limit".
- Substituição de caracteres inválidos (`#F%$D@*&8`, `_______`, `!@9#%8`) por NaN.
- Substituição de valores nulos:
  - Nas colunas: "monthly_inhand_salary", "occupation", "ssn" e "num_credit_inquiries" os valores foram substituidos considerando o grupo específico do cliente (customer_id) usando `ffill/bfill`.
  - Nas colunas: "type_of_loan", "payment_behaviour" e "credit_mix", substituição por 'Not Specified'.
  - Interpolação linear na coluna `credit_history_age`.
  - Mediana por cliente para colunas financeiras (considerando customer_id). Colunas afetadas: "changed_credit_limit", "num_of_delayed_payment", "amount_invested_monthly" e "monthly_balance".
  - Moda por cliente para a coluna`credit_score` (considerando customer_id).
- Salvamento na camada `silver/` do GCP. Os dados foram limpos e tratados.

![camada_silver](assets/camada_silver.png)

### 3. Análise/Gold (`analise_gcp.py`)

- Leitura da camada `silver/` do GCP.
- Criação de novas colunas:
  - `month_num` — número do mês para ordenação.
  - `credit_history_age_month` — histórico de crédito em meses.
  - `renda_por_dividas` — razão dívida/renda anual.
  - `renda_mes_por_parcela` — comprometimento de renda mensal com parcelas.
- Arredondamento de colunas float para 2 casas decimais.
- Separação em dois datasets:
  - `df_personal_data_gold` — dados cadastrais pessoais dos clientes.
  - `df_credit_data_gold` — dados financeiros e de crédito.
- Salvamento na camada `gold/` do GCP. Os dados são enriquecidos e preparados para análise.

![camada_gold](assets/camada_gold.png)

### 4. Carga no BigQuery (`bigquery_gcp.py`)

- Criação do dataset `dg_project_eng_dados` no BigQuery.
- Criação das tabelas a partir dos CSVs da camada gold:
  - `tb_credit_data`
  - `tb_personal_data`
- A cada execução os dados anteriores serão substituição (`WRITE_TRUNCATE`).

![dataset_eng](assets/dataset_dg.png)

![tabelas_criadas](assets/tabelas_criadas.png)

## 🤖 Orquestração com Airflow

A DAG `data_girls_projet_eng_final` orquestra todas as etapas do pipeline:

```python
extract() >> transform() >> analytics() >> load_bq()
```

**Configurações da DAG:**

```python
@dag(
    dag_id='data_girls_projet_eng_final',
    default_args={
        'owner': 'airflow',
        'depends_on_past': False,
        'retries': 2,
        'retry_delay': timedelta(minutes=5)
    },
    description='Pipeline ETL - Credit Score',
    schedule='0 */1 * * * ',  # Executa a cada 1 hora
    start_date=datetime(2026, 7, 11),
    catchup=False,      # Não executa datas passadas
    tags=['data_girls', 'etl', 'bootcamp_eng_dados_2026']
)
```

**Tasks Definidas:**

```python
@task
    def extract():
        extrair_dados()
    
    @task
    def transform():
        transformar_dados() 
    
    @task 
    def analytics():
        preparar_analise()
  
    @task 
    def load_bq():
        load_bigquery()
```

![airflow_dag](assets/airflow_dag.png)

![dag_execucao](assets/dag_execucao.png)

![dag_finalizada](assets/dag_finalizada.png)

---

## ☁️ Infraestrutura GCP

- **Projeto:** `project-18ca72a0-f670-44bd-b39`
- **Bucket:** `data_girls_project_eng`
- **Dataset BigQuery:** `dg_project_eng_dados`
- **Tabelas:** `tb_credit_data`, `tb_personal_data`
- **Região:** US

---

## 📊 Dashboard Power BI - Visualizando os Dados

O dashboard conecta diretamente ao BigQuery e apresenta:

- **Total de clientes cadastrados.**
- **Total mensal investido.**
- **Distribuição dos clientes por Score de Crédito** (Good / Standard / Poor).
- **Distribuição da renda mensal por Score de Crédito.**
- **Empréstimos e pagamentos atrasados por profissão.**
- **Filtro por mês.**

![dashboard](assets/dashboard.png)

![dashboard_filtro](assets/dashboard_filtro.png)

![dashboard_filtros](assets/dashboard_filtros.png)

---

## ❓ Perguntas Norteadoras de Negócio

**1. Como garantir que os dados cadastrais e financeiros dos clientes estejam sempre atualizados e prontos para utilização pelas equipes de negócio?**

Executando automaticamente o pipeline através do Airflow com agendamento de horário/ data, é possível extrair os dados do Kaggle, transformá-los e carregá-los no BigQuery, substituindo os dados anteriores e mantendo as informações sempre atuais.
Neste pipeline a execução foi definida para ocorrer a cada 1 hora (schedule='0 */1 * * * ').

---

**2. Quais validações de qualidade dos dados devem ser realizadas antes que as informações sejam disponibilizadas para análises e modelos de score de crédito?**

- Remoção de possíveis dados duplicados, mantendo apenas a primeira ocorrência ocorrida.
- Correção de valores inválidos e negativos.
- Preenchimento de nulos por grupo de cliente, considerando o customer_id do cliente.
- Conversão e padronização de tipos de dados.
- Normalização dos nomes das colunas.

---

**3. Como estruturar um pipeline que permita atualizações periódicas dos dados sem duplicar registros e preservando sua consistência?**
Além de ter uma etapa de verificação e remoção da dados duplicados na etapa de Transformação dos dados, toda vez que uma carga é feita para o BigQuery os dados já existentes são substituídos completamente pelos novos dados utilizando `WRITE_TRUNCATE`.

---

**4. Como organizar e armazenar os dados para facilitar consultas analíticas e alimentar dashboards ou modelos preditivos de classificação de crédito?**
Os dados seguem a arquitetura Medallion (raw/silver/gold) em sua extração e transformação, seguindo para uma separação em duas tabelas no BigQuery: dados pessoais e dados de crédito, facilitando consultas analíticas e a integração com o Power BI.

---

## 🚀 Como Executar

### Pré-requisitos

- Docker Desktop instalado.
- Ambiente virtual com Anaconda.
- Conta no Kaggle com API Key configurada.
- Conta no GCP com credenciais configuradas.

### Configuração

1️⃣ Clone o repositório:

```bash
git https://github.com/TatyBR/Projeto_final_Re_Start_Data_Girls_Eng_Dados.git
cd Projeto_final_Re_Start_Data_Girls_Eng_Dados
```

---

2️⃣ Obtenha a sua API do Kaggle:

1. Acesse [Kaggle](https://www.kaggle.com/).
2. Crie uma conta gratuita ou use há que tiver.
3. Gere sua API Key, indo em: Your API Key.
4. Baixe o `kaggle.json`: Create Legacy API Key.
5. Salve este arquivo em: `C:\Users\....\.kaggle\kaggle.json` (criar a pasta `.kaggle` se ela não existir).

> **Nota:** O kagglehub procura o arquivo json automaticamente toda vez que há a solicitação de um download.

---

3️⃣ Configure as variáveis de ambiente em `src/config/.env`:

```env
AIRFLOW_UID=50000
PROJECT_ID_GCP="seu-project-id"
BUCKET_NAME_GCP="seu-bucket"
```

---

4️⃣ Adicione as credenciais GCP em `src/config/credentials.json`

---

5️⃣ Inicialize o Airflow:

```bash
docker compose up airflow-init
docker compose up -d
```

---

6️⃣ Acesse o Airflow:

```
http://localhost:8080
usuário: airflow
senha: airflow
```

---

7️⃣ Ative a DAG:

1. Na interface do Airflow, localize a DAG: `data_girls_projet_eng_final`.
2. Clique no botão de Acionar/Trigger para ativá-la.
3. A DAG está configurada para executar a cada 1 hora.

---

## 🔒 Segurança

- Credenciais GCP armazenadas fora do repositório
- Arquivo `.gitignore` configurado para ignorar `src/config/`
- Variáveis sensíveis gerenciadas via `.env`

---

## 👩‍💻 Autora:

🎯 Feito com dedicação e muito aprendizado por **Taíta B. Ramos**.

---

## Licença
Este projeto está sob a licença MIT. Veja o arquivo [LICENSE](LICENSE) para mais detalhes.
