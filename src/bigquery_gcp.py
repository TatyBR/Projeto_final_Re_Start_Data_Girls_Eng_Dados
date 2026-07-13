from google.cloud import bigquery
from pathlib import Path
from dotenv import load_dotenv
import os
import logging

logger = logging.getLogger("bigquery")
logger.setLevel(logging.INFO)

if not logger.handlers:
    stream_handler = logging.StreamHandler()
    file_handler = logging.FileHandler("logs/bigquery.log", encoding="utf-8")
    
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    stream_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)

env_path = Path(__file__).resolve().parent / 'config' / '.env'
credentials_path = Path(__file__).resolve().parent / 'config' / 'credentials.json'

load_dotenv(env_path)
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(credentials_path)

PROJECT_ID  = os.getenv('PROJECT_ID_GCP')
BUCKET_NAME = os.getenv('BUCKET_NAME_GCP')

def criar_dataset(client, dataset_id):
    dataset_ref = f"{PROJECT_ID}.{dataset_id}"
    dataset = bigquery.Dataset(dataset_ref)
    dataset.location = "US"

    try:
        client.get_dataset(dataset_ref)
        logger.info(f"✓ Dataset {dataset_id} já existe!")
    except Exception:
        client.create_dataset(dataset)
        logger.info(f"✓ Dataset {dataset_id} criado com sucesso!")

def criar_tabela(client, dataset_id, tabela, arquivo_csv):
    tabela_ref = f"{PROJECT_ID}.{dataset_id}.{tabela}"

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.CSV,       
        skip_leading_rows=1,                           # ✅ pula o cabeçalho
        autodetect=True,                               # ✅ detecta os tipos automaticamente
        write_disposition=bigquery.WriteDisposition.WRITE_TRUNCATE
    )

    uri = f"gs://{BUCKET_NAME}/{arquivo_csv}"          # ✅ aponta para o CSV no bucket

    load_job = client.load_table_from_uri(uri, tabela_ref, job_config=job_config)
    load_job.result()

    logger.info(f"✓ Tabela {tabela} criada com sucesso!")
    print(f"✅ Tabela {tabela} criada!")

def load_bigquery():
    try:
        logger.info("Iniciando carregamento no BigQuery...")
        print("-> Carregando dados no BigQuery...")

        client = bigquery.Client(project=PROJECT_ID)
        dataset_id = "dg_project_eng_dados"

        # PASSO 1 — Criar o dataset
        criar_dataset(client, dataset_id)

        # PASSO 2 — Criar as tabelas a partir dos CSVs na camada gold
        criar_tabela(client, dataset_id, "tb_credit_data",   "gold/df_credit_gold.csv")
        criar_tabela(client, dataset_id, "tb_personal_data", "gold/df_personal_gold.csv")

        logger.info("Carregamento concluído com sucesso!")
        print("✅ Dados carregados no BigQuery!")

    except Exception as e:
        logger.error(f"Erro no carregamento: {e}")
        print(f"❌ Erro no carregamento: {e}")
        raise