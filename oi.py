import json
import requests
import pandas as pd
from io import StringIO
from datetime import datetime as dt
from datetime import timedelta
import datetime
import time
import sys
import os
from kiteconnect import KiteConnect
#from common import random_order_id

quote = "https://api.kite.trade/quote?i="
instruments = "https://api.kite.trade/instruments"
expiry_date = '2023-11-30'
#index_symbol = 'BANKNIFTY23JANFUT'
#index_symbol = 'FINNIFTY23JANFUT'
#index_symbol = 'NIFTY MID SELECT'
#index_symbol = 'NIFTY FIN SERVICE'
#index_symbol = 'NIFTY BANK'
#index_symbol = 'NIFTY 50'   
sl_hit_thresold = 2
#qty = 25
qty = 200
stoploss_qty = 100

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
    atm_strike_ce1 = closest(strike_list, ltp * 1.0025) #ATM + 0.5% for CE
    atm_strike_pe1 = closest(strike_list, ltp * 0.9975) #ATM + 0.5% for PE
    data = [
            {"strike_price": atm_strike_ce, "type": "CE"},
            {"strike_price": atm_strike_ce1, "type": "CE"},
            {"strike_price": atm_strike_pe, "type": "PE"},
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
    return dt.now()


def main():
    current_time = get_ist_now()
    print("Sanjay Entering Main")
    api_key="p28fynrxycp2n1y3"
    access_token = os.environ["VACCESS_TOKEN"]
    print("access_token", access_token)    
    index = 'NIFTY'
    kite = KiteConnect(api_key)    
    kite.set_access_token(access_token)
    headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}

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

    no_of_trades = 0
    previous_volume = [0,0,0,0,0,0,0,0,0,0]
    previous_oi = [0,0,0,0,0,0,0,0,0,0]
    previous_sellqty = [0,0,0,0,0,0,0,0,0,0]
    if datetime.time(00, 0) < current_time.time() < datetime.time(23, 55):
        tradingsymbols = find_entry(index, api_key, access_token)
        orders = []
        
        print(tradingsymbols)
        if no_of_trades == 0:
            for i in range(1, 5000):
                
                count = 0
                volume_flag = 0
                oi_flag = 0
                sellqty_flag = 0
                print("********************************************************************************************************************************************************** ", get_ist_now())
                for tradingsymbol, inst_type in tradingsymbols.items():
                    quote = kite.quote(f"NFO:{tradingsymbol}")
                    df = pd.DataFrame(quote)
                    #print(df)
                    for label, content in df.iterrows():
                               
                        if label == 'volume':
                            volume = content.iloc[0]
                            volumechange = volume - previous_volume[volume_flag]
                            #if volumechange >10000:
                            #   print(" Timestamp:", get_ist_now(), "  volumetraded in this duration: ",volumechange, f'total volume is : {content}')
                            previous_volume[volume_flag] = volume
                            volume_flag= volume_flag+1
                        if label == 'buy_quantity':
                            buy_quantity = content.iloc[0]
                            #print(tradingsymbol, "buy_quantity", buy_quantity)
                        if label == 'sell_quantity':
                            sell_quantity = content.iloc[0]
                            sell_qtyChange = sell_quantity - previous_sellqty[sellqty_flag]
                            print(tradingsymbol, "sell Orders", sell_quantity, sell_qtyChange)
                            previous_sellqty[sellqty_flag] = sell_quantity
                            sellqty_flag = sellqty_flag+1
                for tradingsymbol, inst_type in tradingsymbols.items():
                    quote = kite.quote(f"NFO:{tradingsymbol}")
                    df = pd.DataFrame(quote)
              
                    for label, content in df.iterrows():
                        if label == 'oi':
                            oi = content.iloc[0]
                            oichange = oi - previous_oi[oi_flag]
                            if oichange != 0:
                                #print("OI changed by ",  oichange, f' latestOpen interest is : {content}')
                                print(tradingsymbol, "Open interest is : ", oi)
                                previous_oi[oi_flag] = oi
                            oi_flag = oi_flag+1

                time.sleep(15)
                    
                    
                
                 
                    
   

if __name__ == "__main__":
    main()