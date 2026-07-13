from airflow.decorators import dag, task
from datetime import datetime, timedelta
from pathlib import Path
from dotenv import load_dotenv
import sys
import os

# Adiciona a pasta do projeto no path para importar os módulos
# sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
sys.path.insert(0,'/opt/airflow/src')

from extracao_gcp import extrair_dados
from transformacao_gcp import transformar_dados
from analise_gcp import preparar_analise
from bigquery_gcp import load_bigquery

env_path = Path(__file__).resolve().parent.parent / 'config' / '.env'
load_dotenv(env_path)

# Configurações padrão da DAG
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


def pipeline_credit_score():
    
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
         
    extract() >> transform() >> analytics() >> load_bq()

pipeline_credit_score()