import os,sys
from pathlib import Path
from datetime import datetime,timezone
from airflow.sdk import dag,task
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
@dag(dag_id='dataops_preparation',schedule=None,start_date=datetime(2025,1,1,tzinfo=timezone.utc),catchup=False,max_active_runs=1)
def construire():
    @task
    def generer():
        from src.generate_data import generate
        from src.settings import ROOT
        (ROOT/'data/raw').mkdir(parents=True,exist_ok=True)
        generate(7000,42).to_csv(ROOT/'data/raw/clients.csv',index=False)
    @task
    def nettoyer():
        from src.prepare_data import preparer
        preparer()
    generer() >> nettoyer()

dag=construire()
