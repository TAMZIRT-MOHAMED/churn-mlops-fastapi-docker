import os,sys
from pathlib import Path
from datetime import datetime,timezone
from airflow.sdk import dag,task
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
@dag(dag_id='mlops_entrainement',schedule=None,start_date=datetime(2025,1,1,tzinfo=timezone.utc),catchup=False,max_active_runs=1)
def construire():
    @task
    def verifier():
        from src.settings import ROOT
        from src.train import configurer
        configurer()
        assert (ROOT/'data/prepared/clients.csv').is_file()
        return True
    @task
    def entrainer_modele(config, verification):
        from src.train import entrainer
        return entrainer(**config)
    @task
    def promouvoir_et_exporter(resultats):
        from src.promote import promouvoir_exporter
        return promouvoir_exporter(list(resultats))
    configs=[{'model':'logistic','C':.1},{'model':'logistic','C':1.0},{'model':'forest','n_estimators':200,'max_depth':6},{'model':'forest','n_estimators':300,'max_depth':None}]
    promouvoir_et_exporter(entrainer_modele.partial(verification=verifier()).expand(config=configs))

dag=construire()
