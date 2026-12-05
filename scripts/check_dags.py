from pathlib import Path
from airflow.models import DagBag
folder=Path(__file__).resolve().parents[1]/'dags'
bag=DagBag(dag_folder=str(folder),include_examples=False)
assert not bag.import_errors,bag.import_errors
expected={'dataops_preparation','mlops_entrainement','mlops_validation_api'}
assert set(bag.dags)==expected,sorted(bag.dags)
print('Les trois DAGs se chargent sans erreur :',sorted(bag.dags))
