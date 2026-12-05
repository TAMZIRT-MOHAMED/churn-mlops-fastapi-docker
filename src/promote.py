import hashlib,json,platform
from importlib.metadata import version
import joblib,mlflow.sklearn
from mlflow import MlflowClient
from src.train import configurer
from src.settings import ROOT

def promouvoir_exporter(resultats):
    configurer()
    if len(resultats)!=4: raise ValueError('Quatre runs sont attendus.')
    best=max(resultats,key=lambda r:r['AUC'])
    if best['AUC'] < .75: raise ValueError('Porte qualité : AUC inférieure à 0,75.')
    client=MlflowClient()
    client.set_registered_model_alias('churn-model','champion',best['version'])
    pipe=mlflow.sklearn.load_model(f"models:/churn-model/{best['version']}")
    folder=ROOT/'model';folder.mkdir(exist_ok=True)
    path=folder/'model.joblib'; joblib.dump(pipe,path,compress=3)
    meta={**best,'alias':'champion','model_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'python':platform.python_version(),'packages':{p:version(p) for p in ['scikit-learn','pandas','numpy','joblib']},'provenance':'Modèle recréé pour TP6 ; distinct des anciens résultats TP5.'}
    (folder/'metadata.json').write_text(json.dumps(meta,indent=2),encoding='utf-8')
    print(json.dumps(meta,indent=2),flush=True)
    return meta
