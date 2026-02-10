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
access_token = "jEy7ueHUO3fqdXpHvpoUaj01qbTOC5B4"
headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
expiry_date = '2023-02-09'
#index_symbol = 'BANKNIFTY23JANFUT'
#index_symbol = 'FINNIFTY23JANFUT'
#index_symbol = 'NIFTY FIN SERVICE'
#index_symbol = 'NIFTY BANK'
index_symbol = 'NIFTY 50'   
qty = 50
NUM_ENTERIES = 1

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
    atm_strike_ce = closest(strike_list, ltp * 1.010) #ATM + 0.5% for CE
    atm_strike_pe = closest(strike_list, ltp * 0.990) #ATM + 0.5% for PE
    atm_strike_ce1 = closest(strike_list, ltp * 0.9975) #ATM + 0.5% for CE
    atm_strike_pe1 = closest(strike_list, ltp * 0.9975) #ATM + 0.5% for PE
    atm_strike_ce2 = closest(strike_list, ltp * 1.0026) #ATM + 0.5% for CE
    atm_strike_pe2 = closest(strike_list, ltp * 1.0026) #ATM + 0.5% for PE

    data = [
            {"strike_price": atm_strike_ce, "type": "CE"},
            {"strike_price": atm_strike_pe, "type": "PE"}
            #{"strike_price": atm_strike_ce1, "type": "CE"},
            #{"strike_price": atm_strike_pe1, "type": "PE"},
            #{"strike_price": atm_strike_ce2, "type": "CE"},
            #{"strike_price": atm_strike_pe2, "type": "PE"}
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
    kite.set_access_token("jEy7ueHUO3fqdXpHvpoUaj01qbTOC5B4")
    no_of_trades = 0
    j = 0
    previous_ce_ltp = 1
    previous_pe_ltp = 1
    pe_legs_sold = 0
    ce_legs_sold = 0
    #ce_SL_orderID = [0,0,0,0]
    #pe_SL_orderID = [0,0,0,0]
    pe_order_modified_count = 0
    ce_order_modified_count = 0

    if datetime.time(00, 0) < current_time.time() < datetime.time(23, 55):
        tradingsymbols = find_entry()
        orders = []
        
        print(tradingsymbols)
        for tradingsymbol, inst_type in tradingsymbols.items():
            if j == 0:
                tradingsymbol_ce = tradingsymbol
                print(tradingsymbol_ce)
            else:    
                tradingsymbol_pe = tradingsymbol
            j= j+1
        if no_of_trades == 0:
            previous_ce_ltp = get_ltp(f"NFO:{tradingsymbol_ce}")
            previous_pe_ltp = get_ltp(f"NFO:{tradingsymbol_pe}")
            print("ltp of ", tradingsymbol_ce, previous_ce_ltp )
            print("ltp of ", tradingsymbol_pe, previous_pe_ltp )
            for i in range(1, 5000):
                
                print("********************************************************************************************************************************************************** ", get_ist_now())
                ce_ltp = get_ltp(f"NFO:{tradingsymbol_ce}")
                #print("ltp of ", tradingsymbol_ce, ce_ltp )
                if ce_ltp < previous_ce_ltp - 1 and ce_ltp > 5 and ce_ltp < 250 and ce_legs_sold < NUM_ENTERIES:
                    #kite.place_order(tradingsymbol={tradingsymbol_ce},quantity={qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="NRML", variety="regular")
                    print("done Selling one lot of ", tradingsymbol_ce)
                    sl = ce_ltp + 20 
                    price = sl+5
                    ce_SL_orderID = kite.place_order(tradingsymbol={tradingsymbol_ce},quantity={qty},exchange="NFO",order_type="SL",transaction_type="BUY",product="NRML", variety="regular", trigger_price={sl},  price={price})
                    print("Order id of SL order of CE is ", ce_SL_orderID )
                    previous_ce_ltp = ce_ltp
                    ce_legs_sold = ce_legs_sold + 1
                    
                    
                pe_ltp = get_ltp(f"NFO:{tradingsymbol_pe}")
                if pe_ltp < previous_pe_ltp - 1 and pe_ltp > 5 and pe_ltp < 250 and pe_legs_sold < NUM_ENTERIES:
                    #kite.place_order(tradingsymbol={tradingsymbol_pe},quantity={qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="NRML", variety="regular")
                    sl = pe_ltp + 20
                    price = sl+5
                    print("Selling  one lot of ", tradingsymbol_pe)
                    
                    pe_SL_orderID= kite.place_order(tradingsymbol={tradingsymbol_pe},quantity={qty},exchange="NFO",order_type="SL",transaction_type="BUY",product="NRML", variety="regular", trigger_price={sl},  price={price})
                    print("Order id of SL order of PE is ", pe_SL_orderID )
                    pe_legs_sold = pe_legs_sold + 1
                    previous_pe_ltp = pe_ltp
           
           #logic for modifying orders 
                if pe_legs_sold >= NUM_ENTERIES and pe_order_modified_count < 24:
                    print(" entering PE orders are modification")
                    pe_ltp = get_ltp(f"NFO:{tradingsymbol_pe}")
                    #calling modify order to modify Stop loss orders, set stop loss to LTP +2 points
                    
                    #for index_modifyorder in range(0, NUM_ENTERIES):
                    print("Order id of SL order of PE is ", pe_SL_orderID)
                    orderhistory = kite.order_history(order_id=pe_SL_orderID)
                    print("orderhistory is ******************************")
                    print(f"{orderhistory['status']}")
                    kite.modify_order(variety="regular", order_id=pe_SL_orderID , price={pe_ltp+25},  trigger_price={pe_ltp+15})      
                    print(" PE orders are modified")
                    pe_order_modified_count = pe_order_modified_count +1
                    time.sleep(10)
                    
                if ce_legs_sold >= NUM_ENTERIES and ce_order_modified_count < 24:
                    print(" entering CE orders are modification")
                    ce_ltp = get_ltp(f"NFO:{tradingsymbol_ce}")
                    #calling modify order to modify Stop loss orders, set stop loss to LTP +2 points
                    
                    #for index_modifyorder in range(0, NUM_ENTERIES):
                    print("Order id of SL order of CE is ", ce_SL_orderID )
                    orderhistory = kite.order_history(order_id=ce_SL_orderID)
                    print("orderhistory of PE  is ******************************")
                    print(f"{orderhistory['status']}")
                    
                    kite.modify_order(variety="regular", order_id=ce_SL_orderID ,price={ce_ltp+25},  trigger_price={ce_ltp+15})      
                    print(" ce orders are modified")
                    ce_order_modified_count = ce_order_modified_count +1
                    time.sleep(10)
                time.sleep(2)
                    
                    
                
                 
                    
   

if __name__ == "__main__":
    main()