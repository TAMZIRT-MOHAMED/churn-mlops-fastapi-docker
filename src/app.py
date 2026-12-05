from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal
import hashlib,json,os
import joblib,numpy as np,pandas as pd
from fastapi import FastAPI, Body
from pydantic import BaseModel,ConfigDict,Field
from src.settings import ROOT,FEATURES

class Client(BaseModel):
    model_config=ConfigDict(extra='forbid',allow_inf_nan=False)
    anciennete_mois:int=Field(ge=0,le=1200)
    contrat:Literal['Mensuel','Annuel','Biennal']
    forfait:Literal['Prepaye','Postpaye','Pro']
    region:Literal['Nord','Centre','Sud','Oriental']
    charges_mensuelles:float=Field(ge=0,le=5000)
    data_go_mois:float=Field(ge=0,le=100000)
    nb_appels_service_client:int=Field(ge=0,le=1000)

class Prediction(BaseModel):
    probabilite:float=Field(ge=0,le=1)
    classe:Literal[0,1]
    version_modele:str

@asynccontextmanager
async def lifespan(app):
    folder=Path(os.environ.get('MODEL_DIR',ROOT/'model'))
    meta=json.loads((folder/'metadata.json').read_text(encoding='utf-8'))
    if hashlib.sha256((folder/'model.joblib').read_bytes()).hexdigest()!=meta['model_sha256']:
        raise RuntimeError('Modèle et metadata.json incohérents. Relancer la préparation.')
    app.state.model=joblib.load(folder/'model.joblib')
    app.state.meta=meta
    yield
    app.state.model=None

app=FastAPI(title='API Churn TP6',version='1.0',lifespan=lifespan)

@app.get('/health')
def health():
    return {'status':'ok','modele_charge':app.state.model is not None,'version_modele':app.state.meta['version']}

def calculer(clients):
    X=pd.DataFrame([c.model_dump() for c in clients])[FEATURES]
    m=app.state.model
    ps=m.predict_proba(X)[:,list(m.classes_).index(1)]
    return [Prediction(probabilite=float(p),classe=int(p>=.5),version_modele=app.state.meta['version']) for p in ps]

@app.post('/predict',response_model=Prediction)
def predict(client:Client): return calculer([client])[0]

@app.post('/predict_batch',response_model=list[Prediction])
def predict_batch(clients:list[Client]=Body(min_length=1,max_length=1000)):
    return calculer(clients)
