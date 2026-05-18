import pandas as pd
import numpy as np
import re

def country_getter(x):
  if isinstance(x, float):
    return np.nan
  else:
    return x.split(',')[-1]

def region_getter(x):
  if isinstance(x, float):
    return np.nan
  parts = x.split(',')
  if len(parts) > 1:
    return parts[-2]
  else:
    return np.nan

def agtron_divider(x, i):
  if isinstance(x, float):
    return np.nan
  parts = x.split('/')
  if len(parts) < 2:
    return np.nan
  if parts[i] == '' or parts[i] == 'NA' or not parts[i].isnumeric():
    return np.nan
  return float(parts[i].strip())


currencies = {'Kč': 0.05, 'CAD': 0.73, 'HKD': 0.13,'HK':0.13, 'NTD':0.03, 'RMB': 0.15, 'RM':0.25, 'NT': 0.03, '¥': 0.006291, '£': 1.34, 'AUD': 0.72, 'TWD': 0.03, 'KHD':0.13,
              'GPB': 1.34, 'THB':0.03, 'E': 1.16, 'EUR': 1.16}
weights = {'ounce bottle': 28.34952, 'ounces':28.34952, 'onces': 28.34952,
           'oz.': 28.34952, 'oz':28.34952, 'pound':453.59237, 'kilogram':1000,'grams':1, 'kg.':1000, 'kg':1000,'g.':1 , 'g':1}
def price_per_kg(x):
  conversion_curr = 1
  conversion_weight = 28.34952
  try:
    if x is np.nan:
      return np.nan
    pre_x = x.replace(',', '.').strip()
    pre_x = re.sub(r'\(.*\)|-|fluid|price:','',pre_x)
    #conversion
    for key in currencies:
      if key in pre_x:
        pre_x = pre_x.replace(key, '').strip()
        conversion_curr = currencies[key]
        break
    for key in weights:
      if key in pre_x:
        pre_x = pre_x.replace(key, '').strip()
        conversion_weight = weights[key]
        break
    #price
    pre_x = pre_x.lower()
    price, weight = pre_x.split('/')
    weight = weight.strip()
    weight = 1 if weight == '' else weight
    price = price.replace('$', '').strip()
    return round(float(price) * conversion_curr * 1000 / (float(weight) * conversion_weight), 2)
  except:
    return np.nan

months = {'January': 1, 'February': 2, 'March': 3, 'April': 4, 'May': 5, 'June': 6, 'July': 7, 'August': 8, 'September': 9, 'October': 10, 'November': 11, 'December': 12}

parts = [pd.read_csv(f'raw_data/df{i}.csv') for i in range(1, 451)]
df = pd.concat(parts)
df.drop('Unnamed: 0', axis=1, inplace=True)
df.reset_index(inplace=True, drop= True)
df['Roaster Country'] = df['Roaster Location'].apply(country_getter)
df['Coffee Origin Country'] = df['Coffee Origin'].apply(country_getter)
df['Coffee Origin Region'] = df['Coffee Origin'].apply(region_getter)
df['Agtron'].replace('NA', np.nan)
df['Agtron outside'] = df['Agtron'].apply(agtron_divider, **{'i':0})
df['Agtron inside'] = df['Agtron'].apply(agtron_divider, **{'i':1})
df['Price per kg'] = df['Est. Price'].apply(price_per_kg)
df['Review year'] = df['Review Date'].apply(lambda x: int(x.split(' ')[1]))
df['Review month'] = df['Review Date'].apply(lambda x: months[x.split(' ')[0]])



coffe_countries_pre_df = {"Index": [], "Country": []}
for i, line in enumerate(df['Coffee Origin Country']):
  if line is np.nan:
    continue
  parts = re.split(';| and ', line)
  for part in parts:
    coffe_countries_pre_df['Index'].append(int(i))
    cleaned = re.sub(r'[\(\),\.\?%1234567890:;/\\\-+=\'"’‘]', '', part).strip().lower()
    cleaned = re.sub(r'southern|northern|east|west|central','', cleaned).strip()
    coffe_countries_pre_df['Country'].append(cleaned)
coffe_countries_df = pd.DataFrame(coffe_countries_pre_df)
#df.drop('Coffee Origin Country', axis=1, inplace=True)

coffe_countries_df.to_csv('clean_data/coffe_countries_df.csv')
df.to_csv('clean_data/df.csv')