import os
import random
import numpy as np
import pandas as pd

os.makedirs('data', exist_ok=True)

# 1. قائمة الموردين المعتمدين وأسعارهم المتفق عليها (Approved Vendors)
approved_vendors = pd.DataFrame({
    'vendor_name': [
        'Dell Technologies',
        'Office Depot',
        'AWS Cloud',
        'DHL Express',
        'Cisco Systems',
    ],
    'category': ['IT', 'Office Supplies', 'Cloud', 'Logistics', 'Networking'],
    'max_contract_amount':,
})
approved_vendors.to_csv('data/approved_vendors.csv', index=False)

# 2. توليد 200 فاتورة (بعضها سليم وبعضها إنفاق عشوائي Maverick Spend)
np.random.seed(42)
departments = ['IT', 'HR', 'Marketing', 'Operations', 'Finance']
all_vendors = [
    'Dell Technologies',
    'Office Depot',
    'AWS Cloud',
    'DHL Express',
    'Cisco Systems',
    'Local Tech Shop',
    'FastPrint Co',
    'Unknown Supplier',
    'Luxury Catering',
]  # آخر 4 غير معتمدين

invoices = []
for i in range(1, 201):
  vendor = random.choices(
      all_vendors, weights=[20, 20, 15, 15, 10, 6, 5, 5, 4]
  )[0]
  dept = random.choice(departments)
  has_po = random.choices(['Yes', 'No'], weights=[85, 15])[0]

  # تحديد مبلغ الفاتورة
  if vendor == 'Dell Technologies':
    amount = random.randint(1000, 6500)  # بعضها يتجاوز العقد 5000
  elif vendor == 'Office Depot':
    amount = random.randint(100, 1400)  # بعضها يتجاوز العقد 1000
  elif vendor in [
      'Local Tech Shop',
      'FastPrint Co',
      'Unknown Supplier',
      'Luxury Catering',
  ]:
    amount = random.randint(500, 7000)
  else:
    amount = random.randint(300, 4500)

  # إضافة فواتير شاذة جداً لاختبار الذكاء الاصطناعي
  if i in:
    amount = random.randint(18000, 25000)

  invoices.append({
      'invoice_id': f'INV-{1000+i}',
      'date': pd.Timestamp('2026-01-01') + pd.to_timedelta(
          random.randint(0, 180), unit='D'
      ),
      'department': dept,
      'vendor_name': vendor,
      'has_po': has_po,
      'amount': amount,
  })

df_invoices = pd.DataFrame(invoices)
df_invoices.to_csv('data/sample_invoices.csv', index=False)
print('تم توليد البيانات بنجاح في مجلد data!')
