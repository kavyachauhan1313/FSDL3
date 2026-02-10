import json
import requests
import pandas as pd
from io import StringIO
from datetime import datetime as dt
from datetime import timedelta
import datetime
import time
from kiteconnect import KiteConnect
#from common import random_order_id

quote = "https://api.kite.trade/quote?i="
instruments = "https://api.kite.trade/instruments"
api_key = "p28fynrxycp2n1y3"
access_token = "YNbUJnHGtV0P8FI74S4Bg9Pdt1X7QCbe"
headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
expiry_date = '2023-09-29'
#index_symbol = 'NIFTY FIN SERVICE'
#index_symbol = 'NIFTY BANK'
#index_symbol = 'NIFTY 50'   
index_symbol = 'NIFTY MID SELECT' 
api_key = "p28fynrxycp2n1y3"

print("Sanjay Entering find fine")
def find_entry():
    print("Sanjay Entering find Entry")
    inst = requests.get(instruments + '/NFO', headers=headers).text
    print("Sanjay find Entry request instruments")
    df_fno = pd.read_csv(StringIO(inst))
    df_options = df_fno[df_fno.segment == 'NFO-OPT']
    print(" find Entry Reading CSV")
    #df_bnf_only = df_options[(df_options.name.isin(['BANKNIFTY']))]
    #df_bnf_only = df_options[(df_options.name.isin(['FINNIFTY']))]
    #df_bnf_only = df_options[(df_options.name.isin(['NIFTY']))]
    df_bnf_only = df_options[(df_options.name.isin(['MIDCPNIFTY']))]
    #df_bnf_only = df_bnf_only[['instrument_token', 'tradingsymbol', 'expiry', 'strike', 'instrument_type', 'name']]
    expiry_dates = df_bnf_only.expiry.unique()
    df = get_and_process_data(df_bnf_only, expiry_date)
    atm_strikes_with_type = get_atm_strikes(df['strike'], f"NSE:{index_symbol}")
    tradingsymbols = get_tradingsymbols(df, atm_strikes_with_type)
    print("Exiting find Entry")
    return tradingsymbols

def get_quotes(symbols):
    print("Entering get_quotes")
    res = requests.get(quote + symbols, headers=headers).json()
    df = pd.DataFrame(res['data'])
    df = df.T
    df1 = df['ohlc'].apply(pd.Series)
    df.drop(['depth', 'ohlc', 'last_quantity', 'lower_circuit_limit', 'upper_circuit_limit'], 1, inplace=True)
    df = pd.concat([df, df1], axis=1)
    return df

def get_and_process_data(df, exp):
    df_given_expiry = df[df.expiry == exp]
    niftyopt = list(map(str, df_given_expiry['instrument_token'].tolist()))
    nfo1 = '&i='.join(niftyopt[0:1000])
    df_with_quotes = get_quotes(nfo1)
    df = pd.merge(df, df_with_quotes, on='instrument_token')
    df.fillna(0)
    return df

def closest(lst, K):
    return lst[min(range(len(lst)), key = lambda i: abs(lst[i]-K))]

def get_ltp(symbol):
    print("Entering get_ltp")
    url = f"https://api.kite.trade/quote/ltp?i={symbol}"
    response = requests.request("GET", url, headers=headers, data={}).json()
    #print("checking  get_ltp with infy prixe")
    ltp =  response["data"][symbol]["last_price"]
    print("Exiting get_ltp with response", response["status"])
    return ltp

def get_atm_strikes(strike_list, symbol):
    """
        Gets the ATM+0.5% strike for CE and ATM-0.5% strike for PE
    """
    ltp = get_ltp(symbol)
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
    kite = KiteConnect(api_key="p28fynrxycp2n1y3")    
    kite.set_access_token("YNbUJnHGtV0P8FI74S4Bg9Pdt1X7QCbe")
    no_of_trades = 0
    if datetime.time(00, 10) < current_time.time() < datetime.time(23, 55):
        tradingsymbols = find_entry()
        orders = []
        
        print(tradingsymbols)
        if no_of_trades == 0:
            for tradingsymbol, inst_type in tradingsymbols.items():
                ltp = get_ltp(f"NFO:{tradingsymbol}")
                print(tradingsymbol)
                print("Sanjay  stock price is", ltp)
 

if __name__ == "__main__":
    main()