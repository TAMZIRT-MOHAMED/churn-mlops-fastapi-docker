import json
from src.settings import ROOT
from src.generate_data import generate
from src.prepare_data import preparer
from src.train import entrainer
from src.promote import promouvoir_exporter

def main():
    (ROOT/'data/raw').mkdir(parents=True,exist_ok=True)
    generate(7000,42).to_csv(ROOT/'data/raw/clients.csv',index=False)
    preparer()
    configs=[{'model':'logistic','C':.1},{'model':'logistic','C':1.0},{'model':'forest','n_estimators':200,'max_depth':6},{'model':'forest','n_estimators':300,'max_depth':None}]
    results=[entrainer(**cfg) for cfg in configs]
    promouvoir_exporter(results)
    (ROOT/'resultats').mkdir(exist_ok=True)
    (ROOT/'resultats/comparaison.json').write_text(json.dumps(results,indent=2),encoding='utf-8')
if __name__=='__main__': main()
