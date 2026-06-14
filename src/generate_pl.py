import pandas as pd
import numpy as np
import re
from datetime import datetime

# ── 1. LOAD ──────────────────────────────────────────────────────────────────
import os
BASE = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'data')
sales    = pd.read_csv(f'{BASE}\\sales_raw.csv')
cogs_df  = pd.read_csv(f'{BASE}\\cogs_raw.csv')
opex_df  = pd.read_csv(f'{BASE}\\opex_raw.csv')

# ── 2. HELPERS ────────────────────────────────────────────────────────────────
def parse_date(d):
    d = str(d).strip()
    for fmt in ['%m/%d/%Y', '%Y.%m.%d', '%d-%m-%Y', '%Y-%m-%d']:
        try:
            return datetime.strptime(d, fmt)
        except:
            pass
    return pd.NaT

def clean_money(val):
    """Remove $, spaces, fix European '3.250,00' format, return float."""
    if pd.isna(val) or str(val).strip() in ('', 'N/A'):
        return np.nan
    v = str(val).strip().replace('$', '').replace(' ', '')
    # European: 3.250,00  →  3250.00
    if re.match(r'^\d{1,3}(\.\d{3})+(,\d*)?$', v):
        v = v.replace('.', '').replace(',', '.')
    else:
        v = v.replace(',', '')
    try:
        return float(v)
    except:
        return np.nan

def parse_period(p):
    p = str(p).strip()
    try:
        return pd.Period(datetime.strptime(p, '%b-%y'), 'M')
    except:
        pass
    try:
        return pd.Period(p, 'M')
    except:
        pass
    return pd.NaT

# ── 3. SALES → REVENUE ────────────────────────────────────────────────────────
sales['_date']   = sales['Date'].apply(parse_date)
sales['Period']  = sales['_date'].dt.to_period('M')
sales['_amount'] = sales['Total_Amount'].apply(clean_money)

# drop exact duplicates (TXN029/TXN030)
sales = sales.drop_duplicates(subset='Transaction_ID')

revenue = (sales.groupby('Period', sort=True)['_amount']
                .sum()
                .rename('Revenue'))

# ── 4. COGS ───────────────────────────────────────────────────────────────────
cogs_df['Period']  = cogs_df['Period'].apply(parse_period)
cogs_df['_cogs']   = cogs_df['Total_COGS'].apply(clean_money)

cogs = (cogs_df.groupby('Period', sort=True)['_cogs']
               .sum()
               .rename('COGS'))

# ── 5. OPEX ───────────────────────────────────────────────────────────────────
opex_df['Period']   = opex_df['Period'].apply(parse_period)
opex_df['_cat']     = (opex_df['Expense_Category']
                            .str.strip()
                            .str.title()
                            .replace({'Salary': 'Salaries',
                                      'Marketing': 'Marketing'}))
opex_df['_amount']  = opex_df['Amount'].apply(clean_money)

# Negative marketing entries (Jun-24, Nov-24, Jun-25) look like data anomalies;
# take absolute value so they don't reduce expense totals.
opex_df['_amount'] = opex_df['_amount'].abs()

opex_wide = (opex_df.groupby(['Period', '_cat'])['_amount']
                    .sum()
                    .unstack('_cat')
                    .sort_index())

# ensure standard columns exist
for col in ['Salaries', 'Rent', 'Marketing', 'Utilities', 'Depreciation']:
    if col not in opex_wide.columns:
        opex_wide[col] = np.nan

opex_wide = opex_wide[['Salaries', 'Rent', 'Marketing', 'Utilities', 'Depreciation']]
opex_wide['Total_OpEx'] = opex_wide.sum(axis=1)

# ── 6. COMBINE INTO P&L ───────────────────────────────────────────────────────
pl = (pd.DataFrame({'Revenue': revenue, 'COGS': cogs})
        .join(opex_wide, how='outer')
        .sort_index())

pl['Gross_Profit']       = pl['Revenue'] - pl['COGS']
pl['Gross_Margin_%']     = (pl['Gross_Profit'] / pl['Revenue'] * 100).round(1)
pl['Total_OpEx']         = pl['Total_OpEx'].fillna(0)
pl['Operating_Income']   = pl['Gross_Profit'] - pl['Total_OpEx']
pl['Operating_Margin_%'] = (pl['Operating_Income'] / pl['Revenue'] * 100).round(1)

# ── 7. PRINT CLEAN REPORT ─────────────────────────────────────────────────────
COLS_DISPLAY = ['Revenue','COGS','Gross_Profit','Gross_Margin_%',
                'Salaries','Rent','Marketing','Utilities','Depreciation',
                'Total_OpEx','Operating_Income','Operating_Margin_%']

pd.set_option('display.float_format', '{:,.2f}'.format)
pd.set_option('display.max_columns', 20)
pd.set_option('display.width', 160)

print('\n' + '='*120)
print('  PROFIT & LOSS STATEMENT  (Monthly)')
print('='*120)
print(pl[COLS_DISPLAY].to_string())
print('='*120)

# ── 8. TOTALS ─────────────────────────────────────────────────────────────────
tot = pl[['Revenue','COGS','Gross_Profit','Salaries','Rent',
          'Marketing','Utilities','Depreciation','Total_OpEx','Operating_Income']].sum()
print('\nTOTAL (all periods):')
for k,v in tot.items():
    print(f'  {k:<22} {v:>12,.2f}')
print(f'  {"Overall Gross Margin":<22} {tot["Gross_Profit"]/tot["Revenue"]*100:>11.1f}%')
print(f'  {"Overall Op Margin":<22} {tot["Operating_Income"]/tot["Revenue"]*100:>11.1f}%')
print('='*120)

# ── 9. SAVE CSV ───────────────────────────────────────────────────────────────
out = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output', 'pl_report.csv')
pl[COLS_DISPLAY].reset_index().to_csv(out, index=False)
print(f'\nSaved → {out}')
