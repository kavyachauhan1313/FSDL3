import json
import requests
import pandas as pd
from io import StringIO
from datetime import datetime as dt
from datetime import timedelta
import datetime
import time
#from common import random_order_id

quote = "https://api.kite.trade/quote?i="
instruments = "https://api.kite.trade/instruments"
api_key = "p28fynrxycp2n1y3"
access_token = "exYdOklv7GHvhA1eKluVfjXn1IhC2ckb"
headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
expiry_date = '2023-01-25'
index_symbol = 'BANKNIFTY23JANFUT'
sl_hit_thresold = 2
qty = 25


def find_entry():
    print("Sanjay Entering find Entry")
    inst = requests.get(instruments + '/NFO', headers=headers).text
    print("Sanjay find Entry request instruments")
    df_fno = pd.read_csv(StringIO(inst))
    df_options = df_fno[df_fno.segment == 'NFO-OPT']
    print(" find Entry Reading CSV")
    df_bnf_only = df_options[(df_options.name.isin(['BANKNIFTY']))]
    df_bnf_only = df_bnf_only[['instrument_token', 'tradingsymbol', 'expiry', 'strike', 'instrument_type', 'name']]
    expiry_dates = df_bnf_only.expiry.unique()
    print(" find Entry get_and_process_data")
    df = get_and_process_data(df_bnf_only, expiry_date)
    print(" find Entry get_atm_strikes")
    atm_strikes_with_type = get_atm_strikes(df['strike'], f"NFO:{index_symbol}")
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

def place_order(tradingsymbol, quantity, txn_type, order_type="MARKET", trigger_price=0):
    try:
        url = "https://api.kite.trade/orders/regular"
        print("Entering  place_order")
        payload = f"exchange=NFO&tradingsymbol={tradingsymbol}&transaction_type={txn_type}&order_type={order_type}&quantity={quantity}&price=0&product=MIS&validity=DAY&disclosed_quantity=0&trigger_price={trigger_price}&squareoff=0&stoploss=0&trailing_stoploss=0&variety=regular&user_id=YT3207"
        print(payload)

        response = requests.request("POST", url, headers=headers, data=payload)

        response = response.json()
        if not response["data"]:
            print("order was not successfull")
            raise Exception()
        print(response, "responsee")
    except Exception as e:
        print(str(e))
        #response = {"status": "success", "data": {"order_id": str(random_order_id())}}
        print("exiting  place_order")
        return response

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
    print("Entering get_ATM_Strikes")
    ltp = get_ltp(symbol)
    atm_strike_ce = closest(strike_list, ltp * 1.005) #ATM + 0.5% for CE
    atm_strike_pe = closest(strike_list, ltp * 0.995) #ATM + 0.5% for PE
    data = [
            {"strike_price": atm_strike_ce, "type": "CE"},
            {"strike_price": atm_strike_pe, "type": "PE"}
        ]
    print("Exiting get_ATM_Strikes")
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


def order_status(order_id):
    url = f"https://api.kite.trade/orders/{order_id}"
    payload={}

    response = requests.request("GET", url, headers=headers, data=payload)
    return response.json()['data']['status'] #list of orders



def lambda_handler(event, context):
    current_time = get_ist_now()
    print("Sanjay Entering lambda_handler") 
    no_of_trades = 0
    tradingsymbol23 = f"NSE:INFY"
    ltptest = get_ltp(tradingsymbol23)
    print("Sanjay INfy stock price is", ltptest)
    if datetime.time(9, 19) < current_time.time() < datetime.time(23, 25):
        tradingsymbols = find_entry()
        orders = []
        
        print(tradingsymbols)
        if no_of_trades == 0:
            for tradingsymbol, inst_type in tradingsymbols.items():
                res = place_order(tradingsymbol, qty, "SELL")
                ltp = get_ltp(f"NFO:{tradingsymbol}")
                print(tradingsymbol)
                print("Sanjay  stock price is", ltp)
                sl = ltp * 1.3
                #Place SL-M order
                order_obj = place_order(tradingsymbol, qty, "BUY", order_type='SL-M', trigger_price=sl)
    