"""Klasifikasi pembatalan reservasi (target = is_canceled) untuk KPI F4 dan F5.
Fitur hanya yang diketahui saat reservasi dibuat (tanpa reservation_status / assigned_room_type / status date)."""
import json, sys
import pandas as pd
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import OrdinalEncoder, StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.compose import ColumnTransformer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, roc_auc_score, confusion_matrix
sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from common import ROOT
from dwdb import engine, FEATURE_SQL

CAT = ['hotel', 'country', 'market_segment', 'distribution_channel', 'deposit_type', 'customer_type', 'reserved_room_type', 'meal']
NUM = ['lead_time', 'month_num', 'arrival_date_week_number', 'total_nights', 'adults', 'children', 'babies', 'adr',
       'is_repeated_guest', 'previous_cancellations', 'previous_bookings_not_canceled', 'booking_changes',
       'days_in_waiting_list', 'required_car_parking_spaces', 'total_of_special_requests']

eng = engine()
d = pd.read_sql(FEATURE_SQL, eng).sort_values('booking_id').reset_index(drop=True)
X, y = d[CAT + NUM], d.is_canceled
Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
enc = ColumnTransformer([('c', OrdinalEncoder(handle_unknown='use_encoded_value', unknown_value=-1), CAT)], remainder='passthrough')
models = {
    'LogisticRegression': make_pipeline(ColumnTransformer([('c', __import__('sklearn.preprocessing', fromlist=['OneHotEncoder']).OneHotEncoder(handle_unknown='ignore'), CAT),
                                                           ('n', StandardScaler(), NUM)]), LogisticRegression(max_iter=1000)),
    'HistGradientBoosting': make_pipeline(enc, HistGradientBoostingClassifier(categorical_features=list(range(len(CAT))), max_iter=300, learning_rate=0.08, random_state=42)),
}
res = {}
for n, m in models.items():
    m.fit(Xtr, ytr); p = m.predict_proba(Xte)[:, 1]; yh = (p >= 0.5).astype(int)
    res[n] = dict(accuracy=accuracy_score(yte, yh), precision=precision_score(yte, yh), recall=recall_score(yte, yh),
                  f1=f1_score(yte, yh), roc_auc=roc_auc_score(yte, p), confusion=confusion_matrix(yte, yh).tolist())
best = max(res, key=lambda k: res[k]['roc_auc'])
m = models[best]
imp = None
if best == 'HistGradientBoosting':
    from sklearn.inspection import permutation_importance
    r = permutation_importance(m, Xte, yte, n_repeats=3, random_state=42, scoring='roc_auc', n_jobs=-1)
    imp = dict(sorted(zip(CAT + NUM, r.importances_mean.round(4)), key=lambda t: -t[1])[:10])
prob = m.predict_proba(X)[:, 1]
out = pd.DataFrame({'booking_id': d.booking_id, 'cancel_prob': prob.round(5), 'predicted_cancel': (prob >= 0.5).astype(int),
                    'is_test_set': d.index.isin(Xte.index).astype(int), 'model_name': best})
out.to_csv(ROOT / 'data' / 'cancel_prediction.csv', index=False)
with eng.begin() as cx:
    cx.exec_driver_sql('DELETE FROM fact_cancel_prediction')
out.to_sql('fact_cancel_prediction', eng, if_exists='append', index=False, chunksize=5000)
(ROOT / 'data' / 'model_metrics.json').write_text(json.dumps(dict(best=best, results=res, importance=imp), indent=2, default=float))
print(json.dumps(dict(best=best, results={k: {a: (round(b, 4) if not isinstance(b, list) else b) for a, b in v.items()} for k, v in res.items()}, importance=imp), indent=1, default=float))
