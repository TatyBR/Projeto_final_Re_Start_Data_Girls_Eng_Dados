import pandas as pd
import logging
import numpy as np
import re
import os
from google.cloud import storage
from pathlib import Path
from dotenv import load_dotenv
from io import StringIO

logger = logging.getLogger("analise_gcp")
logger.setLevel(logging.INFO)

if not logger.handlers:
    stream_handler = logging.StreamHandler()
    file_handler = logging.FileHandler("logs/analise_gcp.log", encoding="utf-8")
    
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

def col_month_num(df_total_analise: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Convertendo meses da coluna month para dados numéricos....")
    meses_num = {'January': 1, 'February': 2, 'March': 3, 'April': 4, 'May': 5,'June': 6,
                 'July': 7, 'August': 8, 'September': 9, 'October': 10,'November': 11,'December': 12 
                }
    df_total_analise['month_num'] = df_total_analise['month'].map(meses_num)
    logger.info(f"✓ Meses convertidos!.")
    return df_total_analise

def col_credit_history_age_month(df_total_analise: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Convertendo anos e meses para o total de meses do período....")
    def converter_para_meses(valor):
        if pd.isna(valor):
            return np.nan
        match = re.search(r'(\d+) Years and (\d+) Months', str(valor))
        if match:
            return int(match.group(1)) * 12 + int(match.group(2))
        return np.nan

    df_total_analise["credit_history_age_month"] = df_total_analise["credit_history_age"].apply(converter_para_meses)
    logger.info(f"✓ Meses totais calculados!.")
    return df_total_analise

def col_analise_renda(df_total_analise: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Criando colunas de analise da renda em relação a dívida e as parcelas....")
    df_total_analise["renda_por_dividas"] = (df_total_analise["outstanding_debt"] / df_total_analise["annual_income"]).round(2)
    df_total_analise["renda_mes_por_parcela"] = (df_total_analise["total_emi_per_month"] / df_total_analise["monthly_inhand_salary"]).round(2)
    logger.info(f"✓ Colunas criadas!.")
    return df_total_analise

def arredondando_valores(df_total_analise: pd.DataFrame) -> pd.DataFrame:
    logger.info(f"→ Arredondando dados float para 2 casas decimais....")
    df_total_analise["annual_income"] = df_total_analise["annual_income"].round(2)
    df_total_analise["monthly_balance"] = df_total_analise["monthly_balance"].round(2)
    df_total_analise["monthly_inhand_salary"] = df_total_analise["monthly_inhand_salary"].round(2)
    df_total_analise["credit_utilization_ratio"] = df_total_analise["credit_utilization_ratio"].round(2)
    df_total_analise["total_emi_per_month"] = df_total_analise["total_emi_per_month"].round(2)
    df_total_analise["amount_invested_monthly"] = df_total_analise["amount_invested_monthly"].round(2)
    df_total_analise["changed_credit_limit"] = df_total_analise["changed_credit_limit"].round(2)
    logger.info(f"✓ Dados float corrigidos!.")
    return df_total_analise


def preparar_analise():
    try:
        logger.info("Lendo os arquivos do Bucket.....")
        logger.info("Preparando os dados para análise...")
                
        # -----------------------------------------------
        # LENDO O ARQUIVO DO BUCKET (sem salvar localmente)
        # -----------------------------------------------
        client = storage.Client()
        bucket = client.bucket(BUCKET_NAME)  
        blob = bucket.blob("silver/df_total_silver.csv")
        
        # Lê direto da memória sem salvar localmente
        csv_data = blob.download_as_text()
       
        df_analise = pd.read_csv(StringIO(csv_data), low_memory=False)

        # -----------------------------------------------
        # CRIANDO COLUNA month_num
        # -----------------------------------------------
        df_analise = col_month_num(df_analise)

        # -----------------------------------------------
        # CRIANDO COLUNA credit_history_age_month
        # -----------------------------------------------
        df_analise = col_credit_history_age_month(df_analise)

        # -----------------------------------------------
        # CRIANDO COLUNAS DE ANÁLISE DE RENDA
        # Quanto da renda está comprometida com dívidas e 
        # Quanto da renda mensal vai para parcelas
        # -----------------------------------------------
        df_analise = col_analise_renda(df_analise)

        # -----------------------------------------------
        # ARREDONDANDO VALORES FLOAT
        # -----------------------------------------------
        df_analise = arredondando_valores(df_analise)

        # -----------------------------------------------
        # CRIANDO NOVOS DATASETS: Dados pessoais e dados de crédito
        # -----------------------------------------------

        df_personal_data_gold = df_analise.sort_values("month_num").groupby("customer_id").last().reset_index()[['customer_id', 'age', 'ssn', 'occupation']]

        # Tabela de dados de crédito
        colunas_credito = ['customer_id','month','month_num','annual_income', 'monthly_inhand_salary',
                           'monthly_balance','num_bank_accounts','num_credit_card','num_of_loan',
                           'type_of_loan', 'total_emi_per_month', 'payment_of_min_amount','payment_behaviour',
                           'delay_from_due_date', 'num_of_delayed_payment', 'credit_mix', 'credit_history_age',
                           'credit_history_age_month', 'credit_utilization_ratio','outstanding_debt',
                           'changed_credit_limit', 'num_credit_inquiries', 'interest_rate','amount_invested_monthly',
                           'renda_por_dividas', 'renda_mes_por_parcela','credit_score']

        df_credit_data_gold = df_analise[colunas_credito]

        # -----------------------------------------------
        # PASSO 8 — SALVANDO NA CAMADA SILVER DO BUCKET
        # -----------------------------------------------
        csv_personal_gold = df_personal_data_gold.to_csv(index=False)
        csv_credit_gold = df_credit_data_gold.to_csv(index=False)
        blob_personal = bucket.blob("gold/df_personal_gold.csv")
        blob_personal.upload_from_string(csv_personal_gold, content_type='text/csv')
        logger.info("✓ DataSet com dados pessoais salvo no bucket!")

        blob_credit = bucket.blob("gold/df_credit_gold.csv")
        blob_credit.upload_from_string(csv_credit_gold, content_type='text/csv')
        logger.info("✓ DataSet com dados de crédito salvo no bucket!")
       
        return df_analise

    except Exception as e:
        logger.error(f"Erro na transformação: {e}")
        print(f"❌ Erro na transformação: {e}")
        raise