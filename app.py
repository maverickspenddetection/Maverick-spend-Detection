import random
from detector import detect_maverick_spend
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

st.set_page_config(page_title='Maverick Spend Detector', layout='wide')


# دالة توليد البيانات التجريبية تلقائياً
@st.cache_data
def load_sample_data():
  approved_vendors = pd.DataFrame({
      'vendor_name': [
          'Dell Technologies',
          'Office Depot',
          'AWS Cloud',
          'DHL Express',
          'Cisco Systems',
      ],
      'category': [
          'IT',
          'Office Supplies',
          'Cloud',
          'Logistics',
          'Networking',
      ],
      'max_contract_amount':,
  })

  np.random.seed(42)
  random.seed(42)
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
  ]

  invoices = []
  for i in range(1, 201):
    vendor = random.choices(
        all_vendors, weights=[20, 20, 15, 15, 10, 6, 5, 5, 4]
    )[0]
    dept = random.choice(departments)
    has_po = random.choices(['Yes', 'No'], weights=[85, 15])[0]

    if vendor == 'Dell Technologies':
      amount = random.randint(1000, 6500)
    elif vendor == 'Office Depot':
      amount = random.randint(100, 1400)
    elif vendor in [
        'Local Tech Shop',
        'FastPrint Co',
        'Unknown Supplier',
        'Luxury Catering',
    ]:
      amount = random.randint(500, 7000)
    else:
      amount = random.randint(300, 4500)

    if i in:
      amount = random.randint(18000, 25000)

    invoices.append({
        'invoice_id': f'INV-{1000+i}',
        'date': (
            pd.Timestamp('2026-01-01')
            + pd.to_timedelta(random.randint(0, 180), unit='D')
        ).strftime('%Y-%m-%d'),
        'department': dept,
        'vendor_name': vendor,
        'has_po': has_po,
        'amount': amount,
    })

  return pd.DataFrame(invoices), approved_vendors


st.title('🕵️‍♂️ نظام اكتشاف الإنفاق العشوائي (Maverick Spend Detection)')
st.markdown(
    'تحليل الفواتير لاكتشاف المشتريات خارج العقود، الموردين غير المعتمدين،'
    ' والشذوذ المالي باستخدام الذكاء الاصطناعي.'
)

# الشريط الجانبي
st.sidebar.header('📂 مصدر البيانات')
use_sample = st.sidebar.checkbox('استخدام البيانات التجريبية', value=True)

if use_sample:
  invoices_df, vendors_df = load_sample_data()
else:
  inv_file = st.sidebar.file_uploader('ارفع ملف الفواتير (CSV)', type=['csv'])
  ven_file = st.sidebar.file_uploader(
      'ارفع ملف الموردين المعتمدين (CSV)', type=['csv']
  )
  if inv_file and ven_file:
    invoices_df = pd.read_csv(inv_file)
    vendors_df = pd.read_csv(ven_file)
  else:
    st.info('يرجى رفع كلا الملفين من القائمة الجانبية للبدء.')
    st.stop()

# تشغيل خوارزمية الكشف
results_df = detect_maverick_spend(invoices_df, vendors_df)
maverick_df = results_df[results_df['is_maverick'] == True]

# المؤشرات الرئيسية
total_spend = results_df['amount'].sum()
maverick_spend = maverick_df['amount'].sum()
maverick_pct = (maverick_spend / total_spend) * 100 if total_spend > 0 else 0
violation_count = len(maverick_df)

col1, col2, col3, col4 = st.columns(4)
col1.metric('إجمالي الإنفاق', f'${total_spend:,.0f}')
col2.metric('الإنفاق العشوائي (Maverick)', f'${maverick_spend:,.0f}')
col3.metric('نسبة الإنفاق العشوائي', f'{maverick_pct:.1f}%')
col4.metric('عدد الفواتير المخالفة', f'{violation_count} فاتورة')

st.divider()

# الرسوم البيانية
chart_col1, chart_col2 = st.columns(2)

with chart_col1:
  st.subheader('📊 الإنفاق العشوائي حسب القسم')
  dept_spend = maverick_df.groupby('department')['amount'].sum().reset_index()
  fig_dept = px.bar(
      dept_spend,
      x='department',
      y='amount',
      color='department',
      text_auto='.2s',
      labels={'department': 'القسم', 'amount': 'المبلغ ($)'},
  )
  st.plotly_chart(fig_dept, use_container_width=True)

with chart_col2:
  st.subheader('🔍 توزيع أسباب المخالفات')
  reason_counts = maverick_df['violation_reason'].value_counts().reset_index()
  reason_counts.columns = ['reason', 'count']
  fig_reason = px.pie(reason_counts, names='reason', values='count', hole=0.4)
  st.plotly_chart(fig_reason, use_container_width=True)

st.divider()

# جدول الفواتير المخالفة
st.subheader('🚨 تفاصيل الفواتير المخالفة المكتشفة')
st.dataframe(
    maverick_df[[
        'invoice_id',
        'date',
        'department',
        'vendor_name',
        'has_po',
        'amount',
        'violation_reason',
    ]],
    use_container_width=True,
)

# زر تحميل التقرير
csv_data = maverick_df.to_csv(index=False).encode('utf-8-sig')
st.download_button(
    label='📥 تحميل تقرير المخالفات (CSV)',
    data=csv_data,
    file_name='maverick_spend_report.csv',
    mime='text/csv',
)
