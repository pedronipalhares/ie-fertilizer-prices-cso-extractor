"""Irish market fertilizer prices (CSO AJM09), monthly EUR per metric tonne.

Primary JSON-stat API; elemental N/P/K grades follow CSO methodology.
Missing source cells remain absent, never zero-filled. This is a national
merchant/co-operative average; no delivery, VAT or freight basis is asserted.
"""
from import_utils import save_dataset

import itertools
import math
import re

import pandas as pd
import requests

URL='https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/AJM09/JSON-stat/2.0/en'
OUTPUT='IE_FERTILIZER_PRICES_CSO.csv'
METHODOLOGY='https://www.cso.ie/en/methods/agriculture/agriculturalpriceindices/inputpricesourcesbase2020/'


def categories(dimension):
    index=dimension['category']['index']
    return sorted(index,key=index.get) if isinstance(index,dict) else list(index)


def parse(payload):
    ids=payload['id'];sizes=payload['size']
    if set(ids)!={'STATISTIC','TLIST(M1)','C02069V02500'}:
        raise ValueError('Unexpected CSO dimensions')
    dims=payload['dimension']
    keys=[categories(dims[name]) for name in ids]
    if [len(k) for k in keys]!=sizes:
        raise ValueError('Dimension size mismatch')
    unit=dims['STATISTIC']['category']['unit']['AJM09C01']['label']
    if unit!='Euro per Tonne':
        raise ValueError(f'Unexpected source unit: {unit}')
    values=payload['value']
    if isinstance(values,list) and len(values)!=math.prod(sizes):
        raise ValueError('Value array size mismatch')
    labels=dims['C02069V02500']['category']['label']
    straight={
        'Calcium Ammonium Nitrate (27.5% N)':(27.5,0,0),
        'Urea (46% N)':(46,0,0),
        'Granular Superphosphate (16% P)':(0,16,0),
        'Muriate of Potash (50% K)':(0,0,50),
    }
    records=[]
    for offset,combo in enumerate(itertools.product(*keys)):
        point=dict(zip(ids,combo))
        if point['STATISTIC']!='AJM09C01':
            continue
        raw=values.get(str(offset)) if isinstance(values,dict) else values[offset]
        if raw is None:
            continue
        price=float(raw)
        if not math.isfinite(price) or price<=0:
            raise ValueError('Nonpositive or nonfinite fertilizer price')
        label=labels[point['C02069V02500']]
        nutrients=straight.get(label,(None,None,None))
        compound=re.fullmatch(r'Compound (\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?)',label)
        if compound:
            nutrients=tuple(map(float,compound.groups()))
        month=point['TLIST(M1)']
        if not re.fullmatch(r'20\d{2}(?:0[1-9]|1[0-2])',month):
            raise ValueError('Invalid CSO month')
        records.append(dict(Date=pd.to_datetime(month,format='%Y%m'),Product_Code=point['C02069V02500'],Product=label,
                            Unit='EUR/t',Value=price,N_pct=nutrients[0],P_pct=nutrients[1],K_pct=nutrients[2],
                            Nutrient_Basis='elemental N-P-K',Geography='Ireland',Price_Basis='CSO national merchant average; delivery/VAT unspecified',
                            Source_URL=URL,Source_Updated=payload.get('updated','')))
    data=pd.DataFrame(records)
    if data.empty or data.duplicated(['Date','Product_Code']).any():
        raise ValueError('Empty or duplicate CSO observations')
    for label in straight:
        if data[data.Product==label].Date.nunique()<12:
            raise ValueError(f'Insufficient ingredient/market history: {label}')
    latest=data.Date.max()
    today=pd.Timestamp.today().normalize()
    if latest>today or (today-latest).days>180:
        raise ValueError('Future or stale CSO prices')
    return data.sort_values(['Date','Product_Code']).reset_index(drop=True)


def run():
    response=requests.get(URL,timeout=60)
    response.raise_for_status()
    return parse(response.json())


if __name__=='__main__':
    result=run()
    save_dataset(result,OUTPUT)
    print(f'{OUTPUT}: {len(result)} prices, {result.Date.min().date()}–{result.Date.max().date()}')
