import pandas as pd
import os
import logging
import kagglehub
from pathlib import Path
from dotenv import load_dotenv
from google.cloud import storage
from io import StringIO

# Configuração do log
logger = logging.getLogger("extracao_gcp")
logger.setLevel(logging.INFO)

if not logger.handlers:
    stream_handler = logging.StreamHandler()
    file_handler = logging.FileHandler("logs/extracao_gcp.log", encoding="utf-8")
    
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    stream_handler.setFormatter(formatter)
    file_handler.setFormatter(formatter)
    
    logger.addHandler(stream_handler)
    logger.addHandler(file_handler)

# Carrega as variáveis de ambiente
env_path = Path(__file__).resolve().parent / 'config' / '.env'
credentials_path = Path(__file__).resolve().parent / 'config' / 'credentials.json'

load_dotenv(env_path)
os.environ["GOOGLE_APPLICATION_CREDENTIALS"] = str(credentials_path)

BUCKET_NAME = os.getenv('BUCKET_NAME_GCP')

def extrair_dados():
    try:
        logger.info("Iniciando extração dos dados do Kaggle...")
        print("Baixando dados do Kaggle...")

        path = kagglehub.dataset_download("parisrohan/credit-score-classification")

        df_train = pd.read_csv(os.path.join(path, "train.csv"), low_memory=False)
        df_test  = pd.read_csv(os.path.join(path, "test.csv"),  low_memory=False)

        df_total = pd.concat([df_train, df_test], ignore_index=True)

        logger.info(f"Total de registros: {df_total.shape[0]} linhas, {df_total.shape[1]} colunas")

        # Envia direto para o GCP sem salvar localmente
        logger.info("Iniciando upload para o GCP...")

        client = storage.Client()
        bucket = client.bucket(BUCKET_NAME)
        blob = bucket.blob(f"raw/df_total.csv")  
        
        # Converte para CSV e envia direto na memória
        csv_data = df_total.to_csv(index=False)
        blob.upload_from_string(csv_data, content_type='text/csv')

        logger.info("✓ Arquivo salvo em raw/df_total.csv no bucket!")
        print("✅ Dados extraídos e salvos no GCP!")

        return df_total

    except Exception as e:
        logger.error(f"Erro na extração: {e}")
        print(f"❌ Erro na extração: {e}")
        raise













        df_total.to_csv("dataset/raw/df_total.csv", index=False)

        logger.info(f"Dataset:  {df_total.shape[0]} linhas, {df_total.shape[1]} colunas")
        logger.info("Extração concluída com sucesso!")

        print("✅ Dados extraídos e salvos na pasta raw.")
        return df_total.copy()

    except Exception as e:
        logger.error(f"Erro na extração: {e}")
        print(f"❌ Erro na extração: {e}")
        raise