from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
NUM = ['anciennete_mois','charges_mensuelles','data_go_mois','nb_appels_service_client']
CAT = ['contrat','forfait','region']
FEATURES = NUM + CAT
