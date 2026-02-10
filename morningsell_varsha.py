import json
import requests
import pandas as pd
from io import StringIO
import sys
import os
from kiteconnect import KiteConnect
#from common import random_order_id

quote = "https://api.kite.trade/quote?i="
instruments = "https://api.kite.trade/instruments"

expiry_date = '2023-11-28'
#index_symbol = 'NIFTY FIN SERVICE'
#index_symbol = 'NIFTY BANK'
#index_symbol = 'NIFTY 50'
#index_symbol = 'NIFTY MID SELECT'   

CEtradingsymbol = f"FINNIFTY23O2319650CE"
PEtradingsymbol = f"FINNIFTY23O2319650PE"



def find_entry(index, api_key, access_token):
    #print("Entering find Entry")
    index_symbol = os.environ["INDEX_SYMBOL"]
    headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
    inst = requests.get(instruments + '/NFO', headers=headers).text
    df_fno = pd.read_csv(StringIO(inst))
    df_options = df_fno[df_fno.segment == 'NFO-OPT']
    df_bnf_only = df_options[(df_options.name.isin([index]))]
    #df_bnf_only = df_bnf_only[['instrument_token', 'tradingsymbol', 'expiry', 'strike', 'instrument_type', 'name']]
    expiry_dates = df_bnf_only.expiry.unique()
    #expiry_date = date.today()
    #print ("expiry_date", expiry_date)
    df = get_and_process_data(df_bnf_only, expiry_date, headers)
    atm_strikes_with_type = get_atm_strikes(df['strike'], f"NSE:{index_symbol}", headers)
    tradingsymbols = get_tradingsymbols(df, atm_strikes_with_type)
    #print("Exiting find Entry")
    #print(df)
    return tradingsymbols

def get_quotes(symbols, headers):
    #print("Entering get_quotes")
    res = requests.get(quote + symbols, headers=headers).json()
    df = pd.DataFrame(res['data'])
    df = df.T
    df1 = df['ohlc'].apply(pd.Series)
    df.drop(['depth', 'ohlc', 'last_quantity', 'lower_circuit_limit', 'upper_circuit_limit'], 1, inplace=True)
    df = pd.concat([df, df1], axis=1)
    return df

def get_and_process_data(df, exp, headers):
    df_given_expiry = df[df.expiry == exp]
    niftyopt = list(map(str, df_given_expiry['instrument_token'].tolist()))
    nfo1 = '&i='.join(niftyopt[0:1000])
    df_with_quotes = get_quotes(nfo1, headers)
    df = pd.merge(df, df_with_quotes, on='instrument_token')
    df.fillna(0)
    return df

def closest(lst, K):
    return lst[min(range(len(lst)), key = lambda i: abs(lst[i]-K))]

def get_ltp(symbol, headers):
    #print("Entering get_ltp")
    url = f"https://api.kite.trade/quote/ltp?i={symbol}"
    response = requests.request("GET", url, headers=headers, data={}).json()
    #print("checking  get_ltp with infy prixe")
    ltp =  response["data"][symbol]["last_price"]
    #print("Exiting get_ltp with response", response["status"])
    return ltp

def get_atm_strikes(strike_list, symbol, headers):
    """
        Gets the ATM+0.5% strike for CE and ATM-0.5% strike for PE
    """
    ltp = get_ltp(symbol, headers)
    atm_strike_ce = closest(strike_list, ltp * 1.000) #ATM + 0.5% for CE
    atm_strike_pe = closest(strike_list, ltp * 1.000) #ATM + 0.5% for PE

    data = [
            {"strike_price": atm_strike_ce, "type": "CE"},
            {"strike_price": atm_strike_pe, "type": "PE"}

        ]
    return data

def get_tradingsymbols(df, strikes_with_type):
    """
        Gets tradingsymbol from strikes and types given i.e ce/pe
    """
    tradingsymbols = {}
    for leg in strikes_with_type:
        strike_price = leg['strike_price']
        inst_type = leg['type']
        tsymb_sr = df[(df['strike'] == strike_price) & (df['instrument_type'] == inst_type)]
        tradingsymbols[tsymb_sr['tradingsymbol'].values[0]] = inst_type
    return tradingsymbols


def main():
    api_key="p28fynrxycp2n1y3"
    access_token = os.environ["VACCESS_TOKEN"]

    #print(api_key)
    index_symbol = os.environ["INDEX_SYMBOL"]
    kite = KiteConnect(api_key)    
    kite.set_access_token(access_token)
    headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
    if index_symbol == 'NIFTY FIN SERVICE':
        #print("'index symbol is NIFTY FIN SERVICE'")
        index = 'FINNIFTY'
        qty = 1600
        Sl_min = 20
        sl_mingap = 10
        sl1_factor = 1.3
        sl2_factor = 1.6
    elif index_symbol == 'NIFTY BANK':
        #print("'index symbol is NIFTY BANK'")
        index = 'BANKNIFTY'
        qty = 900
        Sl_min = 20
        sl_mingap = 20
        sl1_factor = 1.3
        sl2_factor = 1.6
    elif index_symbol == 'NIFTY 50':
        #print("'index symbol is NIFTY 50'")
        index = 'NIFTY'
        qty = 1800
        Sl_min = 20
        sl_mingap = 10
        sl1_factor = 1.3
        sl2_factor = 1.6
    elif index_symbol == 'NIFTY MID SELECT':
        #print("'index symbol is NIFTY MID SELECT'")
        index = 'MIDCPNIFTY'
        qty = 3000
        Sl_min = 10
        sl_mingap = 5
        sl1_factor = 1.5
        sl2_factor = 1.7
    else:
        index = 'NIFTY'
        qty = 1800
        Sl_min = 20
        sl_mingap = 10
        sl1_factor = 1.3
        sl2_factor = 1.6

    stoploss_qty = int(qty/2)
    #print("qty", qty)
 #placing Sell orders for straddle
    tradingsymbols = find_entry(index, api_key, access_token)
    for tradingsymbol, inst_type in tradingsymbols.items():
        kite.place_order(tradingsymbol={tradingsymbol},quantity={qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
        #calculating Stop loss and placing stop loss for CE
        ltp = get_ltp(f"NFO:{tradingsymbol}", headers)
        #print("tradingsymbol_1", tradingsymbol, "Sanjay  stock price is", ltp)
        sl = ltp * sl1_factor
        if sl < ltp + Sl_min:
            sl = ltp + Sl_min
        sl = int(sl+0.5)    
        price = sl+5
        #print("tradingsymbol_SL", tradingsymbol, "SL1 and trigger prices is", sl, price, "qty", qty, "stoplossqty = ", stoploss_qty)
        
        kite.place_order(tradingsymbol={tradingsymbol},quantity={stoploss_qty},exchange="NFO",order_type="SL",transaction_type="BUY",product="MIS", variety="regular", trigger_price={sl},  price={price})

        sl1 = ltp * sl2_factor
        sl1 = int(sl1+0.5)   
        if sl1 < sl+sl_mingap:
            sl1 = sl+sl_mingap
        price = sl1+5
        #print("SL2 and trigger prices  is", sl1, price)
        
        kite.place_order(tradingsymbol={tradingsymbol},quantity={stoploss_qty},exchange="NFO",order_type="SL",transaction_type="BUY",product="MIS", variety="regular", trigger_price={sl1},  price={price})
        #print("tradingsymbol_SL", tradingsymbol, "price is", ltp, "SL1", sl, "SL2",sl1, "qty", qty, "stoplossqty = ", stoploss_qty, )




if __name__ == "__main__":
    main()  