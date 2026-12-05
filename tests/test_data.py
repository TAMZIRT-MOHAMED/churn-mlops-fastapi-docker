import pandas as pd
from src.settings import ROOT

def test_identifiants_uniques():
    df=pd.read_csv(ROOT/'data/prepared/clients.csv')
    assert len(df)==7000 and df.client_id.is_unique and set(df.churn.unique())=={0,1}

def test_donnees_negatives():
    df=pd.read_csv(ROOT/'data/prepared/clients.csv')
    assert not df.data_go_mois.lt(0).any()
