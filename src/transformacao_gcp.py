import pandas as pd
import logging
import numpy as np
import re
import os
from google.cloud import storage
from pathlib import Path
from dotenv import load_dotenv
from io import StringIO

logger = logging.getLogger("transformacao_gcp")
logger.setLevel(logging.INFO)

if not logger.handlers:
    stream_handler = logging.StreamHandler()
    file_handler = logging.FileHandler("logs/transformacao_gcp.log", encoding="utf-8")
    
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    stream_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)

env_path = Path(__file__).resolve().parent / 'config' / '.env'
credentials_path = Path(__file__).resolve().parent / 'config' / 'credentials.json'

load_dotenv(env_path)
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(credentials_path)

BUCKET_NAME = os.getenv('BUCKET_NAME_GCP')

def selecao_colunas(df_total: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Selecionando colunas para análise.")
    selecao_colunas = ['Customer_ID', 'Month', 'Age', 'SSN', 'Occupation',
            'Annual_Income', 'Monthly_Inhand_Salary', 'Num_Bank_Accounts',
            'Num_Credit_Card', 'Interest_Rate', 'Num_of_Loan', 'Type_of_Loan',
            'Delay_from_due_date', 'Num_of_Delayed_Payment', 'Changed_Credit_Limit',
            'Num_Credit_Inquiries', 'Credit_Mix', 'Outstanding_Debt',
            'Credit_Utilization_Ratio', 'Credit_History_Age',
            'Payment_of_Min_Amount', 'Total_EMI_per_month',
            'Amount_invested_monthly', 'Payment_Behaviour', 'Monthly_Balance',
            'Credit_Score']
    
    df_total = df_total[selecao_colunas]
    logger.info(f"✓ Colunas ID e NAME removidas dos datasets.")
    return df_total

def normaliza_colunas(df_total: pd.DataFrame) -> pd.DataFrame: 
    logger.info(f"→ Alterando cabeçalho das colunas para minúsculo.") 
    df_total.columns = [col.lower() for col in df_total.columns]
    logger.info(f"✓ Cabeçalhos alterados com sucesso!")
    return df_total

def verificando_duplicados(df_total: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Verificando se há dados duplicados...")
    duplicados = df_total.duplicated().sum()
    if duplicados == 0:
        print("-> -> -> ✓ Não há dados duplicados no dataset.")
    else:
        print(f"-> -> -> ✓ Há dados duplicados no dataset.")
        print("-> -> -> ✓ Removendo dados duplicados...")
        df_total.drop_duplicates(inplace=True, keep="first")
    
    logger.info(f"✓ Análise de dados duplicados finalizada.")
    return df_total

def converte_numerico_trata(df_total: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Excluindo o caractere '_' ...")
    logger.info(f"→ Convertendo colunas para tipo numérico...")
    colunas_numericas = [
    "age","annual_income", "num_of_loan", "num_of_delayed_payment",
    "changed_credit_limit", "outstanding_debt",
    "amount_invested_monthly", "monthly_balance"]
    for coluna in colunas_numericas:
        df_total[coluna] = df_total[coluna].str.strip("_").str.strip()
        df_total[coluna] = pd.to_numeric(df_total[coluna], errors="coerce")
    logger.info(f"✓ Colunas convertidas para tipo numérico e tratadas com sucesso!")
    return df_total

def corrigir_idade(df_total: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Corrigindo idades inválidas...")

    def idade_correta(grupo):
        idades_validas = grupo[(grupo >= 0) & (grupo <= 70)]
        if len(idades_validas) == 0:
            return grupo  
        idade_correta = idades_validas.mode()[0]
        return grupo.apply(lambda x: idade_correta if x < 0 or x > 70 else x)

    df_total["age"] = df_total.groupby("customer_id")["age"].transform(idade_correta)
    
    logger.info(f"✓ Idades corrigidas com sucesso!")
    return df_total

def corrigir_negativos(df_total: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Corrigindo valores negativos...")

    def remover_negativos(grupo):
        valores_validos = grupo[grupo >= 0]
        if len(valores_validos) == 0:
            return grupo
        moda = valores_validos.mode()[0]
        return grupo.apply(lambda x: moda if x < 0 else x)

    df_total["num_of_loan"] = df_total.groupby("customer_id")["num_of_loan"].transform(remover_negativos)
    df_total["delay_from_due_date"] = df_total.groupby("customer_id")["delay_from_due_date"].transform(remover_negativos)
    df_total["num_of_delayed_payment"] = df_total.groupby("customer_id")["num_of_delayed_payment"].transform(remover_negativos)
    df_total["changed_credit_limit"] = df_total.groupby("customer_id")["changed_credit_limit"].transform(remover_negativos)
    
      
    logger.info(f"✓ Valores corrigidos com sucesso!")
    return df_total

def substituir_invalidos(df_total: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Excluindo #F%$D@*&8, !@9#%8, _______, ...")
    logger.info(f"→ Substituindo caracteres inválidos por NaN.")

    df_total["ssn"] = df_total["ssn"].replace(r'[^0-9\-]', float('nan'), regex=True)
    df_total["occupation"] = df_total["occupation"].replace('_______', float('nan'), regex=True)
    df_total["payment_behaviour"] = df_total["payment_behaviour"].replace('!@9#%8', float('nan'), regex=True)
    df_total["credit_mix"] = df_total["credit_mix"].replace('_', float('nan'), regex=True)
    
    logger.info(f"✓ Dados substituídos com sucesso!")
    return df_total

def substituindo_nulos(df_total: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Substituindo valores nulos...")
    
    # Preenche o NaN com base no customer_id de cada grupo de clientes:
    df_total["monthly_inhand_salary"] = df_total.groupby("customer_id") ["monthly_inhand_salary"].transform(lambda x: x.ffill().bfill())
    df_total["occupation"] = df_total.groupby("customer_id")["occupation"].transform(lambda x: x.ffill().bfill())
    df_total["ssn"] = df_total.groupby("customer_id")["ssn"].transform(lambda x: x.ffill().bfill())

    # Substituindo os Nan por "Not Specified":
    df_total["type_of_loan"] = df_total["type_of_loan"].fillna('Not Specified')
    df_total["payment_behaviour"] = df_total["payment_behaviour"].fillna('Not Specified')
    df_total["credit_mix"] = df_total['credit_mix'].fillna('Not Specified')

    # Prenchendo os valores Nan, coluna credit_history_age, com base no customer_id :
    def converter_para_meses(valor):
        if pd.isna(valor):
            return np.nan
        match = re.search(r'(\d+) Years and (\d+) Months', str(valor))
        if match:
            return int(match.group(1)) * 12 + int(match.group(2))
        return np.nan

    def converter_para_texto(meses):
        if pd.isna(meses):
            return np.nan
        anos = int(meses) // 12
        m = int(meses) % 12
        return f"{anos} Years and {m} Months"

    df_total["credit_history_meses"] = df_total["credit_history_age"].apply(converter_para_meses)
    df_total["credit_history_meses"] = df_total.groupby("customer_id")["credit_history_meses"].transform(lambda x: x.interpolate(method="linear").bfill())
    df_total["credit_history_age"] = df_total["credit_history_meses"].apply(converter_para_texto)
    df_total = df_total.drop(columns=["credit_history_meses"])
    
    # Preenchendo valores NaN, coluna num_credit_inquiries, com o valor anterior ou posterior de acordo com customer_id de cada grupo de clientes:
    df_total["num_credit_inquiries"] = df_total.groupby("customer_id")["num_credit_inquiries"].transform(lambda x: x.ffill().bfill())

    # Preenchendo valores NaN, com a mediana do mesmo grupo de clientes:
    df_total["changed_credit_limit"] = df_total.groupby("customer_id")["changed_credit_limit"].transform(lambda x: x.fillna(x.median()))
    df_total["num_of_delayed_payment"] = df_total.groupby("customer_id")["num_of_delayed_payment"].transform(lambda x: x.fillna(x.median()))
    df_total["amount_invested_monthly"] = df_total.groupby("customer_id")["amount_invested_monthly"].transform(lambda x: x.fillna(x.median()))
    df_total["monthly_balance"] = df_total.groupby("customer_id")["monthly_balance"].transform(lambda x: x.fillna(x.median()))

    # Preenchendo valores NaN, coluna credit_score, com a moda do mesmo grupo de clientes:
    df_total["credit_score"] = df_total.groupby("customer_id")["credit_score"].transform(lambda x: x.fillna(x.mode()[0] if not x.mode().empty else np.nan))

    logger.info(f"✓ Valores nulos substituídos com sucesso!")
    return df_total


def transformar_dados( ):
    try:
        logger.info("Iniciando transformação dos dados...")
        print("-> -> -> Transformando dados...")
      
        # -----------------------------------------------
        # LENDO O ARQUIVO DO BUCKET (sem salvar localmente)
        # -----------------------------------------------
        client = storage.Client()
        bucket = client.bucket(BUCKET_NAME)  
        blob = bucket.blob("raw/df_total.csv")
        
        # Lê direto da memória sem salvar localmente
        csv_data = blob.download_as_text()
        df_total_trans = pd.read_csv(StringIO(csv_data), low_memory=False)

        # -----------------------------------------------
        # PASSO 1 — SELECIONANDO COLUNAS PARA ANÁLISE
        # -----------------------------------------------
        df_total_trans = selecao_colunas(df_total_trans)

        # -----------------------------------------------
        # PASSO 2  — NORMALIZANDO AS COLUNAS DO DATASET
        # -----------------------------------------------
        df_total_trans = normaliza_colunas(df_total_trans)

        # -----------------------------------------------
        # PASSO 3  — VERIFICANDO SE HÁ DADOS DUPLICADOS
        # -----------------------------------------------
        df_total_trans = verificando_duplicados(df_total_trans)

        # -----------------------------------------------
        # PASSO 4 — CORRIGIR TIPOS DE DADOS E REMOVENDO DADOS INCONSISTENTES DESSAS COLUNAS
        # Alterando algumas colunas str para o tipo numérico, para facilitar a análise.
        # Algumas dessas colunas possuem informações o caracter "_" que precisa ser removido.
        # -----------------------------------------------
        df_total_trans = converte_numerico_trata(df_total_trans)

        # -----------------------------------------------
        # PASSO 5 — CORRIGINDO ALGUMAS IDADES
        # O Dataset possui algumas idades inconsistentes, como números negativos e valores bem acima de 100 anos.
        # Esses valores seram substituídos pela MODA considerando o id do cliente.
        # -----------------------------------------------
        df_total_trans = corrigir_idade(df_total_trans)

        # -----------------------------------------------
        # PASSO 6 — CORRIGINDO VALORES NEGATIVOS
        # O Dataset possui algumas valores negativos na coluna qtde_emprestimos
        # Esses valores seram substituídos pela MODA considerando o id do cliente.
        # -----------------------------------------------
        df_total_trans = corrigir_negativos(df_total_trans)

        # -----------------------------------------------
        # PASSO 6 — CORRIGINDO VALORES INVÁLIDOS 
        # Substituindo caracteres inválidos como #F%$D@*&8, _______, 
        # -----------------------------------------------
        df_total_trans = substituir_invalidos(df_total_trans)

        # -----------------------------------------------
        # PASSO 7 — TRATANDO VALORES NULOS
        # -----------------------------------------------
        df_total_trans = substituindo_nulos(df_total_trans)

        # -----------------------------------------------
        # PASSO 8 — SALVANDO NA CAMADA SILVER DO BUCKET
        # -----------------------------------------------
        csv_silver = df_total_trans.to_csv(index=False)
        blob_silver = bucket.blob("silver/df_total_silver.csv")
        blob_silver.upload_from_string(csv_silver, content_type='text/csv')
       
        logger.info("Transformações concluídas com sucesso!")
        logger.info(f"Dataset: {df_total_trans.shape[0]} linhas, {df_total_trans.shape[1]} colunas")
        print("✅ Dados transformados e salvos em silver/ no bucket!")

        return df_total_trans

    except Exception as e:
        logger.error(f"Erro na transformação: {e}")
        print(f"❌ Erro na transformação: {e}")
        raise