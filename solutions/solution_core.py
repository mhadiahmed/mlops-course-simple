"""Reference solution: data validation, features, training, evaluation, drift."""
import hashlib, json
import numpy as np, pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

LABEL="churned"; ID_COLUMN="customer_id"; CATEGORICAL=["contract_type"]
REQUIRED=["customer_id","tenure_months","monthly_charges","support_tickets",
"late_payments","usage_hours","contract_type","churned"]

def validate_dataframe(df):
    missing=[c for c in REQUIRED if c not in df.columns]
    if missing: raise ValueError(f"Missing columns: {missing}")
    if df["customer_id"].duplicated().any(): raise ValueError("Duplicate customer_id")
    numeric=["tenure_months","monthly_charges","support_tickets","late_payments","usage_hours"]
    if df[numeric].isna().any().any(): raise ValueError("Null numeric values")
    if (df[numeric]<0).any().any(): raise ValueError("Negative numeric values")
    if not set(df["contract_type"].unique()) <= {"month_to_month","one_year","two_year"}:
        raise ValueError("Unknown contract_type")
    if not set(df[LABEL].unique()) <= {0,1}: raise ValueError("churned must be 0/1")
    return True

def make_splits(df, seed=42):
    feats=[c for c in df.columns if c not in (LABEL,ID_COLUMN)]
    X,y=df[feats],df[LABEL]
    Xtr,Xtmp,ytr,ytmp=train_test_split(X,y,test_size=0.40,stratify=y,random_state=seed)
    Xv,Xte,yv,yte=train_test_split(Xtmp,ytmp,test_size=0.50,stratify=ytmp,random_state=seed)
    return Xtr,Xv,Xte,ytr,yv,yte

def build_model(numeric):
    pre=ColumnTransformer([("num",StandardScaler(),numeric),
        ("cat",OneHotEncoder(handle_unknown="ignore"),CATEGORICAL)])
    return Pipeline([("preprocess",pre),("classifier",LogisticRegression(max_iter=1000))])

def evaluate(y_true, probabilities, threshold=0.5):
    pred=(np.asarray(probabilities)>=threshold).astype(int)
    return {"accuracy":accuracy_score(y_true,pred),
      "precision":precision_score(y_true,pred,zero_division=0),
      "recall":recall_score(y_true,pred,zero_division=0),
      "f1":f1_score(y_true,pred,zero_division=0),
      "roc_auc":roc_auc_score(y_true,probabilities)}

def population_stability_index(expected, actual, bins=10):
    expected=np.asarray(expected,dtype=float); actual=np.asarray(actual,dtype=float)
    edges=np.quantile(expected,np.linspace(0,1,bins+1)); edges[0]=-np.inf; edges[-1]=np.inf
    edges=np.unique(edges)
    e=np.histogram(expected,bins=edges)[0]/len(expected)
    a=np.histogram(actual,bins=edges)[0]/len(actual)
    e=np.clip(e,1e-4,None); a=np.clip(a,1e-4,None)
    return float(np.sum((a-e)*np.log(a/e)))

def train_and_evaluate(csv_path):
    df=pd.read_csv(csv_path); validate_dataframe(df)
    Xtr,Xv,Xte,ytr,yv,yte=make_splits(df)
    numeric=[c for c in Xtr.columns if c not in CATEGORICAL]
    model=build_model(numeric); model.fit(Xtr,ytr)
    metrics=evaluate(yv, model.predict_proba(Xv)[:,1])
    digest=hashlib.sha256(open(csv_path,"rb").read()).hexdigest()
    return model, metrics, {"rows":len(df),"churn_rate":float(df[LABEL].mean()),"data_sha256":digest}

if __name__=="__main__":
    import sys
    model,metrics,meta=train_and_evaluate(sys.argv[1] if len(sys.argv)>1 else "../project/data/churn.csv")
    print(json.dumps({"metrics":metrics,"meta":meta},indent=2))
