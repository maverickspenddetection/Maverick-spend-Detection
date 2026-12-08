import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


def detect_maverick_spend(invoices_df, vendors_df):
  df = invoices_df.copy()

  # دمج بيانات الفواتير مع قائمة الموردين المعتمدين
  df = df.merge(vendors_df, on='vendor_name', how='left')

  reasons = []
  is_maverick = []

  # 1. الفحص القائم على القواعد (Rule-Based Detection)
  for _, row in df.iterrows():
    row_reasons = []

    # القاعدة 1: مورد غير معتمد
    if pd.isna(row['max_contract_amount']):
      row_reasons.append('مورد غير معتمد (Unapproved Vendor)')

    # القاعدة 2: شراء بدون أمر شراء (No PO)
    if str(row['has_po']).strip().lower() == 'no':
      row_reasons.append('بدون أمر شراء (No PO)')

    # القاعدة 3: تجاوز السعر المتفق عليه في العقد
    if (
        not pd.isna(row['max_contract_amount'])
        and row['amount'] > row['max_contract_amount']
    ):
      row_reasons.append('تجاوز سقف العقد (Contract Overrun)')

    if row_reasons:
      is_maverick.append(True)
      reasons.append(' | '.join(row_reasons))
    else:
      is_maverick.append(False)
      reasons.append('سليم (Compliant)')

  df['is_maverick_rule'] = is_maverick
  df['violation_reason'] = reasons

  # 2. الفحص بالذكاء الاصطناعي (ML Anomaly Detection)
  # نستخدم Isolation Forest لاكتشاف المبالغ الشاذة إحصائياً داخل كل قسم
  model = IsolationForest(contamination=0.05, random_state=42)
  df['anomaly_score'] = model.fit_predict(df[['amount']])
  df['is_ml_anomaly'] = df['anomaly_score'] == -1

  # تحديث النتيجة النهائية إذا اكتشف الذكاء الاصطناعي شذوذاً لم تكشفه القواعد
  for idx, row in df.iterrows():
    if row['is_ml_anomaly'] and not row['is_maverick_rule']:
      df.at[idx, 'is_maverick_rule'] = True
      df.at[idx, 'violation_reason'] = 'مبلغ شاذ إحصائياً (AI Anomaly)'
    elif row['is_ml_anomaly'] and row['is_maverick_rule']:
      df.at[idx, 'violation_reason'] += ' + شذوذ إحصائي (AI)'

  df.rename(columns={'is_maverick_rule': 'is_maverick'}, inplace=True)
  return df
