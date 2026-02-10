import json
import requests
import pandas as pd
from io import StringIO
from datetime import datetime as dt
from datetime import date as date
from datetime import timedelta
import datetime
import time
import sys
import os
from kiteconnect import KiteConnect
#from common import random_order_id

quote = "https://api.kite.trade/quote?i="
instruments = "https://api.kite.trade/instruments"
#api_key = "r8z8r52u6wyp7e9b"
#access_token = "h1Ih2Mdq2jEC2T71Pe8VSrCYBMXekcNU"
#headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
expiry_date = '2024-08-27'
#expiry_date = date.today()
#index_symbol = 'NIFTY FIN SERVICE'
#index_symbol = 'NIFTY BANK'
#index_symbol = 'NIFTY 50'   
#index_symbol = 'NIFTY MID SELECT' 

print("Sanjay Entering find fine")
def find_entry(index, api_key, access_token):
    print("Sanjay Entering find Entry")
    index_symbol = os.environ["INDEX_SYMBOL"]
    headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
    inst = requests.get(instruments + '/NFO', headers=headers).text
    print("Sanjay find Entry request instruments")
    df_fno = pd.read_csv(StringIO(inst))
    df_options = df_fno[df_fno.segment == 'NFO-OPT']
    print(" find Entry Reading CSV")
    df_bnf_only = df_options[(df_options.name.isin([index]))]
    #df_bnf_only = df_bnf_only[['instrument_token', 'tradingsymbol', 'expiry', 'strike', 'instrument_type', 'name']]
    expiry_dates = df_bnf_only.expiry.unique()
    #expiry_date = date.today()
    #print ("expiry_date", expiry_date)
    df = get_and_process_data(df_bnf_only, expiry_date, headers)
    df.to_csv('strikes.csv')
    atm_strikes_with_type = get_atm_strikes(df['strike'], f"NSE:{index_symbol}", headers)
    tradingsymbols = get_tradingsymbols(df, atm_strikes_with_type)
    print("Exiting find Entry")
    #print(df)
    return tradingsymbols

def get_quotes(symbols, headers):
    print("Entering get_quotes")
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
    print("Entering get_ltp")
    url = f"https://api.kite.trade/quote/ltp?i={symbol}"
    response = requests.request("GET", url, headers=headers, data={}).json()
    #print("checking  get_ltp with infy prixe")
    ltp =  response["data"][symbol]["last_price"]
    print("Exiting get_ltp with response", response["status"])
    return ltp

def get_atm_strikes(strike_list, symbol, headers):
    """
        Gets the ATM+0.5% strike for CE and ATM-0.5% strike for PE
    """
    ltp = get_ltp(symbol, headers)
    print("last price of index is ", ltp)
    atm_strike_ce = closest(strike_list, ltp * 1.000) #ATM + 0.5% for CE
    atm_strike_pe = closest(strike_list, ltp * 1.000) #ATM + 0.5% for PE
    atm_strike_ce1 = closest(strike_list, ltp * 1.0025) #ATM + 0.5% for CE
    atm_strike_pe1 = closest(strike_list, ltp * 0.9975) #ATM + 0.5% for PE
    data = [
            {"strike_price": atm_strike_ce, "type": "CE"},
            {"strike_price": atm_strike_pe, "type": "PE"},
            {"strike_price": atm_strike_ce1, "type": "CE"},
            {"strike_price": atm_strike_pe1, "type": "PE"}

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

def get_ist_now():
    return dt.now() + timedelta(hours=5.5)



def main():
    current_time = get_ist_now()
    print("Sanjay Entering lambda_handler")
    
    if sys.argv[1] == '-k':
        #api_key="r8z8r52u6wyp7e9b"
        #Kavya
        api_key="j89ltvy1uayva911"
        access_token = os.environ["KACCESS_TOKEN"]
    elif sys.argv[1] == '-v':
        #Varsha
        api_key="p28fynrxycp2n1y3"
        access_token = os.environ["VACCESS_TOKEN"]
        #access_token = "Z63iTynOZoos0cn1aKvUkVJk2feUFZ7M"
    else:
        api_key="garbage"
        access_token = "garbagetoken"    
    print("access_token", access_token)
    index = 'NIFTY'
    index_symbol = os.environ["INDEX_SYMBOL"]
    if index_symbol == 'NIFTY FIN SERVICE':
        print("'index symbol is NIFTY FIN SERVICE'")
        index = 'FINNIFTY'
    elif index_symbol == 'NIFTY BANK':
        print("'index symbol is NIFTY BANK'")
        index = 'BANKNIFTY'
    elif index_symbol == 'NIFTY 50':
        print("'index symbol is NIFTY 50'")
        index = 'NIFTY'
    elif index_symbol == 'NIFTY MID SELECT':
        print("'index symbol is NIFTY MID SELECT'")
        index = 'MIDCPNIFTY'
   
    if datetime.time(00, 10) < current_time.time() < datetime.time(23, 55):
        tradingsymbols = find_entry(index, api_key, access_token)
        todaydate = date.today()
        print("current date is ", todaydate)
        
        print(tradingsymbols)
        headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
        for tradingsymbol, inst_type in tradingsymbols.items():
            ltp = get_ltp(f"NFO:{tradingsymbol}", headers)
            print(tradingsymbol)
            print("Sanjay  stock price is", ltp)
 

if __name__ == "__main__":
    main()