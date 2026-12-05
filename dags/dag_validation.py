import os,sys
from pathlib import Path
from datetime import datetime,timezone
from airflow.sdk import dag,task
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
@dag(dag_id='mlops_validation_api',schedule=None,start_date=datetime(2025,1,1,tzinfo=timezone.utc),catchup=False,max_active_runs=1)
def construire():
    @task
    def verifier_api():
        import urllib.request,json
        with urllib.request.urlopen(os.environ.get('API_URL','http://api:8000')+'/health',timeout=10) as r:
            assert json.load(r)['status']=='ok'
    verifier_api()

dag=construire()
