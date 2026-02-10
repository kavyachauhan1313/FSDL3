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
expiry_date = '2023-12-14'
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
    #atm_strike_ce1 = closest(strike_list, ltp * 1.0025) #ATM + 0.5% for CE
    #atm_strike_pe1 = closest(strike_list, ltp * 0.9975) #ATM + 0.5% for PE
    data = [
            {"strike_price": atm_strike_ce, "type": "CE"},
            #{"strike_price": atm_strike_ce1, "type": "CE"},
            {"strike_price": atm_strike_pe, "type": "PE"}
            #{"strike_price": atm_strike_pe1, "type": "PE"}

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

class LatestValuesArray:
    def __init__(self):
        self.latest_values = []

    def add_value(self, value):
        if len(self.latest_values) >= 12:
            self.latest_values.pop(0)  # Remove the oldest value if the list is full
        self.latest_values.append(value)

    def get_latest_values(self):
        return self.latest_values

    def get_min_value(self):
        if not self.latest_values:
            return None
        return min(self.latest_values)

    def get_max_value(self):
        if not self.latest_values:
            return None
        return max(self.latest_values)
    
    def reset_array(self, reset_value):
        for i in range(len(self.latest_values)):
            self.latest_values[i] = reset_value    
     

def find_sequence_using_str_methods(sentence, sequence):
    if sequence in sentence:
         return 1
    else:
         return 0

def main():
    current_time = get_ist_now()
    print("Sanjay Entering Main")
    #sanjay's key
    #api_key="r8z8r52u6wyp7e9b"
    #kavyas key
    api_key="j89ltvy1uayva911"
    access_token = os.environ["KACCESS_TOKEN"]
    print("access_token", access_token)    
    index = 'NIFTY'
    TREND_THRESHOLD = 10
    kite = KiteConnect(api_key)    
    kite.set_access_token(access_token)
    headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
    latest_values_array = LatestValuesArray()
    index_symbol = os.environ["INDEX_SYMBOL"]
    if index_symbol == 'NIFTY FIN SERVICE':
        print("'index symbol is NIFTY FIN SERVICE'")
        index = 'FINNIFTY'
        TREND_THRESHOLD = 10
    elif index_symbol == 'NIFTY BANK':
        print("'index symbol is NIFTY BANK'")
        index = 'BANKNIFTY'
        TREND_THRESHOLD = 20
    elif index_symbol == 'NIFTY 50':
        print("'index symbol is NIFTY 50'")
        index = 'NIFTY'
        TREND_THRESHOLD = 10
    elif index_symbol == 'NIFTY MID SELECT':
        print("'index symbol is NIFTY MID SELECT'")
        index = 'MIDCPNIFTY'
        TREND_THRESHOLD = 8
        
    PE_SOLD = 0
    CE_SOLD = 0
    PE_SL = 0
    CE_SL = 0
    CE_SELLPRICE = 0
    PE_SELLPRICE = 0
    no_of_trades = 0
    if datetime.time(00, 0) < current_time.time() < datetime.time(23, 55):
        tradingsymbols = find_entry(index, api_key, access_token)
        orders = []
        
        print(tradingsymbols)
        if no_of_trades == 0:
            for i in range(1, 5000):
                
                headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
             
                ltp = get_ltp(f"NSE:{index_symbol}", headers)
                latest_values_array.add_value(ltp)
                #print("LTP is", ltp)
                latest_values = latest_values_array.get_latest_values()
                #print("Latest 10 values:", latest_values)
                min_value = latest_values_array.get_min_value()
                max_value = latest_values_array.get_max_value()
                #print("min_value", min_value, "max_value", max_value)
                
                #check if any existing orders need to be exited
                if CE_SOLD == 1:
                    temp = get_ltp(f"NFO:{CE_tradingsymbol_SOLD}", headers)
                    if temp  > CE_SL:
                        #square off CE SELL order
                        print("stop loss got hit for ", CE_tradingsymbol_SOLD, "SL WAS ", CE_SL, "profit/Loss is", CE_SELLPRICE - temp)
                        CE_SOLD = 0
                        CE_SL = 0
                        CE_LTP = temp
                        
                    elif temp < 0.8*CE_LTP :
                        #print("target profit acheived exiting", CE_tradingsymbol_SOLD, "price", temp, "SL WAS ", CE_SL, "profit of", PE_LTP - temp) 
                        CE_SL = 0.8*CE_LTP
                        CE_LTP = temp
                        print("stop loss is getting trailed for ", CE_tradingsymbol_SOLD, "new SL is", CE_SL )


                if PE_SOLD == 1:
                    temp = get_ltp(f"NFO:{PE_tradingsymbol_SOLD}", headers)
                    if temp  > PE_SL:
                        #square off PE SELL order
                        print("stop loss got hit for ", PE_tradingsymbol_SOLD, "SL WAS ", PE_SL, "profit/loss of", PE_SELLPRICE - temp)
                        PE_SOLD = 0
                        PE_SL = 0
                        PE_LTP = temp
                        
                    elif temp < 0.8*PE_LTP:
                        #trailing SL
                        PE_SL = 0.8 * PE_SL 
                        PE_LTP = temp
                        print("stop loss is getting trailed for ", PE_tradingsymbol_SOLD, "new SL is", PE_SL )
        
                if max_value - min_value > TREND_THRESHOLD :
                    #print (" Trade signal triggered max value", max_value, "min value = ", min_value, "LTP ", ltp, "timestamp", get_ist_now())
                    
                    #Index is moving UP
                    if ltp - min_value  > 5 and PE_SOLD == 0:
                        type = 'PE'
                        tradingsymbols = find_entry(index, api_key, access_token)  
                        for tradingsymbol, inst_type in tradingsymbols.items():
                            strike_type = find_sequence_using_str_methods(tradingsymbol, type)
                            if (strike_type > 0): # strike is PE
                                #sell ATM PE
                                print ("Sell ATM PE")  
                                PE_LTP = get_ltp(f"NFO:{tradingsymbol}", headers)
                                PE_SL = 1.3 * PE_LTP
                                PE_SOLD = 1
                                PE_SELLPRICE = PE_LTP
                                PE_tradingsymbol_SOLD = tradingsymbol
                                print("SOld PE", PE_tradingsymbol_SOLD,  "ltp is ", PE_LTP, "Stop loss is ",  PE_SL, get_ist_now())
                    
                    #Index is falling    
                    if  max_value  - ltp  > 5 and CE_SOLD == 0:
                        tradingsymbols = find_entry(index, api_key, access_token)  
                        type = 'CE'
                        for tradingsymbol, inst_type in tradingsymbols.items():
                            strike_type = find_sequence_using_str_methods(tradingsymbol, type)
                            if (strike_type > 0): # strike is CE
                                #sell ATM CE
                                print ("Sell ATM CE")  
                                CE_LTP = get_ltp(f"NFO:{tradingsymbol}", headers)
                                CE_SL = 1.3 * CE_LTP
                                CE_SOLD = 1
                                CE_SELLPRICE = CE_LTP
                                CE_tradingsymbol_SOLD = tradingsymbol
                                print("Sold CE", CE_tradingsymbol_SOLD, "LTP IS", CE_LTP, "Stop loss is ",  CE_SL, get_ist_now())
                    latest_values_array.reset_array(ltp)
                time.sleep(5)
                    
                
                #To DO   
                #write code to retrigger execution in case of any exception
                #write code to intiate sell 1 OTM if market moves by more than 10 points in a minute 
                #and seller order of strike is more than sell orders of corresponding otm on other side
                 
                
                    
                
                 
                    
   

if __name__ == "__main__":
    main()