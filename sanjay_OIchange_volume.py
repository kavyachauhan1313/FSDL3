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
access_token = "szvQ4Gg95QMCF3HJ3H3c7L7VYcRczjjh"
headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
expiry_date = '2023-08-24'
#index_symbol = 'BANKNIFTY23JANFUT'
#index_symbol = 'FINNIFTY23JANFUT'
#index_symbol = 'NIFTY FIN SERVICE'
#index_symbol = 'NIFTY BANK'
index_symbol = 'NIFTY 50'   
sl_hit_thresold = 2
#qty = 25
qty = 200
stoploss_qty = 100
#instrument_token =  14241026
#startdate=2023-01-20+09:15:00
#enddate=2023-01-20+09:20:00
#interval_cadence=minute
#api_secret = "7b8hydkj8wj9vitk79cvicgdbcj7eswf"
#kite = KiteConnect(api_key="p28fynrxycp2n1y3")
#data = kite.generate_session("request_token_here", secret="your_secret")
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
    df_bnf_only = df_options[(df_options.name.isin(['NIFTY']))]
    df_bnf_only = df_bnf_only[['instrument_token', 'tradingsymbol', 'expiry', 'strike', 'instrument_type', 'name']]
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
    #print(df)
    df1 = df['ohlc'].apply(pd.Series)
    df.drop(['depth', 'ohlc', 'last_quantity', 'lower_circuit_limit', 'upper_circuit_limit'], 1, inplace=True)
    df = pd.concat([df, df1], axis=1)
    print(df)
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
        #payload = f"exchange=NFO&tradingsymbol={tradingsymbol}&transaction_type={txn_type}&order_type={order_type}&quantity={quantity}&price=0&product=MIS&validity=DAY&disclosed_quantity=0&trigger_price={trigger_price}&squareoff=0&stoploss=0&trailing_stoploss=0&variety=regular&user_id=YT3207"
        payload = f"exchange=NFO&tradingsymbol={tradingsymbol}&transaction_type={txn_type}&order_type={order_type}&quantity={quantity}&product=MIS&variety=regular"
        #payload = f"exchange=NSE&tradingsymbol=TCS&transaction_type=BUY&order_type=MARKET&quantity=1&product=CNC&variety=regular"
        print(payload)

        response = requests.request("POST", url, headers=headers, data=payload)
        response = response.json()
        if not response["data"]:
            print("order was not successfull")
            raise Exception()
        print(response, "responsee")
    except Exception as e:
        print(str(e))
        print(response, "responsee")
        #response = {"status": "success", "data": {"order_id": str(random_order_id())}}
        print("exiting  place_order")
        return response

def closest(lst, K):
    return lst[min(range(len(lst)), key = lambda i: abs(lst[i]-K))]

def get_ltp(symbol):
    #print("Entering get_ltp")
    url = f"https://api.kite.trade/quote/ltp?i={symbol}"
    response = requests.request("GET", url, headers=headers, data={}).json()
    #print("checking  get_ltp with infy prixe")
    ltp =  response["data"][symbol]["last_price"]
    #print("Exiting get_ltp with response", response["status"])
    return ltp

def get_atm_strikes(strike_list, symbol):
    """
        Gets the ATM+0.5% strike for CE and ATM-0.5% strike for PE
    """
    #print("Entering get_ATM_Strikes")
    ltp = get_ltp(symbol)
    atm_strike_ce = closest(strike_list, ltp * 1.000) #ATM + 0.5% for CE
    atm_strike_pe = closest(strike_list, ltp * 1.000) #ATM + 0.5% for PE
    atm_strike_ce1 = closest(strike_list, ltp * 0.9975) #ATM + 0.5% for CE
    atm_strike_pe1 = closest(strike_list, ltp * 0.9975) #ATM + 0.5% for PE
    atm_strike_ce2 = closest(strike_list, ltp * 1.0026) #ATM + 0.5% for CE
    atm_strike_pe2 = closest(strike_list, ltp * 1.0026) #ATM + 0.5% for PE

    data = [
            {"strike_price": atm_strike_ce, "type": "CE"},
            {"strike_price": atm_strike_pe, "type": "PE"},
            {"strike_price": atm_strike_ce1, "type": "CE"},
            {"strike_price": atm_strike_pe1, "type": "PE"},
            {"strike_price": atm_strike_ce2, "type": "CE"},
            {"strike_price": atm_strike_pe2, "type": "PE"}
        ]
    #print("Exiting get_ATM_Strikes")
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
    kite = KiteConnect(api_key="p28fynrxycp2n1y3")    
    kite.set_access_token("szvQ4Gg95QMCF3HJ3H3c7L7VYcRczjjh")
    no_of_trades = 0
    previous_volume = [0,0,0,0,0,0]
    previous_oi = [0,0,0,0,0,0]

    if datetime.time(00, 0) < current_time.time() < datetime.time(23, 55):
        tradingsymbols = find_entry()
        orders = []
        
        print(tradingsymbols)
        if no_of_trades == 0:
            for i in range(1, 5000):
                
                count = 0
                volume_flag = 0
                oi_flag = 0
                print("********************************************************************************************************************************************************** ", get_ist_now())
                for tradingsymbol, inst_type in tradingsymbols.items():
                    quote = kite.quote(f"NFO:{tradingsymbol}")
                    df = pd.DataFrame(quote)
                    for label, content in df.iterrows():
                        if label == 'oi':
                            oi = content.iloc[0]
                            oichange = oi - previous_oi[oi_flag]
                            if oichange != 0:
                                print("timestamp:", get_ist_now(), "   OI changed by ",  oichange, f' latestOpen interest is : {content}')
                                previous_oi[oi_flag] = oi
                            oi_flag = oi_flag+1
                                
                        if label == 'volume':
                            volume = content.iloc[0]
                            volumechange = volume - previous_volume[volume_flag]
                            if volumechange >10000:
                               print(" Timestamp:", get_ist_now(), "  volumetraded in this duration: ",volumechange, f'total volume is : {content}')
                            previous_volume[volume_flag] = volume
                            volume_flag= volume_flag+1
                time.sleep(10)
                    
                    
                
                 
                    
   

if __name__ == "__main__":
    main()