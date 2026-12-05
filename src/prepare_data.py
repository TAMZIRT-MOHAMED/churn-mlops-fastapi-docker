import pandas as pd
from src.settings import ROOT

def preparer():
    df = pd.read_csv(ROOT/'data/raw/clients.csv').drop_duplicates('client_id').copy()
    df.loc[df.data_go_mois < 0, 'data_go_mois'] = float('nan')
    assert df.client_id.is_unique and set(df.churn.unique()) == {0,1}
    out = ROOT/'data/prepared/clients.csv'
    out.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out,index=False)
    print(f'Préparation : {len(df)} clients. Imputation apprise ensuite sur le train uniquement.')
    return str(out)
if __name__ == '__main__': preparer()
