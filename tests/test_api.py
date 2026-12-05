from fastapi.testclient import TestClient
from src.app import app

CLIENT={'anciennete_mois':1,'contrat':'Mensuel','forfait':'Postpaye','region':'Nord','charges_mensuelles':500,'data_go_mois':10,'nb_appels_service_client':5}

def test_health():
    with TestClient(app) as c:
        r=c.get('/health'); assert r.status_code==200 and r.json()['modele_charge']

def test_predict():
    with TestClient(app) as c:
        r=c.post('/predict',json=CLIENT);assert r.status_code==200
        j=r.json(); assert 0<=j['probabilite']<=1 and j['classe'] in [0,1] and j['version_modele']

def test_client_a_risque():
    with TestClient(app) as c: assert c.post('/predict',json=CLIENT).json()['classe']==1

def test_contrat_inconnu():
    with TestClient(app) as c: assert c.post('/predict',json={**CLIENT,'contrat':'Hebdo'}).status_code==422

def test_bornes_et_champs():
    with TestClient(app) as c:
        assert c.post('/predict',json={**CLIENT,'anciennete_mois':-1}).status_code==422
        assert c.post('/predict',json={**CLIENT,'inconnu':1}).status_code==422

def test_batch():
    with TestClient(app) as c:
        r=c.post('/predict_batch',json=[CLIENT,CLIENT]); assert r.status_code==200 and len(r.json())==2
        assert c.post('/predict_batch',json=[]).status_code==422
