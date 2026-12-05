import hashlib
import mlflow
import mlflow.sklearn
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_auc_score, f1_score, accuracy_score
from mlflow.models import infer_signature
from src.settings import ROOT, NUM, CAT, FEATURES

def configurer():
    mlflow.set_tracking_uri('sqlite:///' + (ROOT/'mlflow.db').as_posix())
    if mlflow.get_experiment_by_name('churn-telecom') is None:
        mlflow.create_experiment('churn-telecom',artifact_location=(ROOT/'mlartifacts').as_uri())
    mlflow.set_experiment('churn-telecom')

def entrainer(model='logistic',C=1.0,n_estimators=200,max_depth=None):
    configurer()
    path=ROOT/'data/prepared/clients.csv'
    df=pd.read_csv(path)
    X,y=df[FEATURES],df.churn
    a,b,c,d=train_test_split(X,y,test_size=.2,random_state=42,stratify=y)
    pre=ColumnTransformer([
        ('num',Pipeline([('imputer',SimpleImputer(strategy='median')),('scale',StandardScaler())]),NUM),
        ('cat',OneHotEncoder(handle_unknown='ignore'),CAT)])
    clf=LogisticRegression(C=C,max_iter=2000,random_state=42) if model=='logistic' else RandomForestClassifier(n_estimators=n_estimators,max_depth=max_depth,random_state=42,n_jobs=1)
    pipe=Pipeline([('pretraitement',pre),('modele',clf)])
    with mlflow.start_run(run_name=f'{model}-C{C}-n{n_estimators}-depth{max_depth}') as run:
        mlflow.log_params({'model':model,'C':C,'n_estimators':n_estimators,'max_depth':str(max_depth),'seed':42,'test_size':.2})
        mlflow.set_tags({'dataset_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'protocol':'stratified80-20-seed42-v1'})
        pipe.fit(a,c)
        proba=pipe.predict_proba(b)[:,list(pipe.classes_).index(1)]
        metrics={'AUC':float(roc_auc_score(d,proba)),'F1':float(f1_score(d,proba>=.5)),'Accuracy':float(accuracy_score(d,proba>=.5))}
        mlflow.log_metrics(metrics)
        example=a.head(5).copy().fillna(a[NUM].median().to_dict())
        info=mlflow.sklearn.log_model(pipe,name='pipeline',signature=infer_signature(example,pipe.predict(example)),input_example=example)
        version=mlflow.register_model(info.model_uri,'churn-model')
        result={'run_id':run.info.run_id,'version':str(version.version),**metrics}
        print(result,flush=True)
        return result
if __name__=='__main__': entrainer()
