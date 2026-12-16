"""Embrapa-inspired stage ensemble, NOT the published fitted model.
Explicit reference data, no network, no local training until requested.
"""
import numpy as np
STAGES=("PL","PR","SK","ST")
def fit_reference(X,y,groups,features,*,seed):
    from sklearn.model_selection import GroupShuffleSplit
    from sklearn.ensemble import RandomForestClassifier
    from xgboost import XGBClassifier
    X=np.asarray(X,dtype=float); y=np.asarray(y); groups=np.asarray(groups)
    if X.ndim!=2 or len(X)!=len(y) or len(X)!=len(groups) or X.shape[1]!=len(features) or len(set(features))!=len(features) or not np.isfinite(X).all():raise ValueError("Invalid reference feature matrix")
    if set(y)!=set(STAGES):raise ValueError("Reference must contain all four stages")
    encoded=np.array([STAGES.index(v) for v in y])
    models=[]; splits=[]
    for fraction in (.4,.5,.6,.7):
        train,test=next(GroupShuffleSplit(n_splits=1,train_size=fraction,random_state=seed).split(X,y,groups))
        if set(encoded[train])!=set(range(4)) or set(encoded[test])!=set(range(4)):raise ValueError("Reference split lacks stages")
        for model in (RandomForestClassifier(random_state=seed),XGBClassifier(random_state=seed,eval_metric="mlogloss")):
            model.fit(X[train],encoded[train]); models.append(model)
            splits.append({"fraction":fraction,"train_groups":sorted(set(map(str,groups[train]))),"test_groups":sorted(set(map(str,groups[test]))),"holdout_accuracy":float(model.score(X[test],encoded[test]))})
    return {"models":models,"features":list(features),"splits":splits,"locally_validated":False,"method":"Embrapa-inspired stage ensemble adaptation"}
def predict(bundle,X,features):
    X=np.asarray(X,dtype=float)
    if list(features)!=bundle["features"] or X.ndim!=2 or X.shape[1]!=len(features) or not np.isfinite(X).all():raise ValueError("Feature mismatch")
    prob=np.mean([m.predict_proba(X) for m in bundle["models"]],axis=0)
    return [{"stage":STAGES[int(np.argmax(p))],"scores":dict(zip(STAGES,map(float,p))),"locally_validated":False} for p in prob]
