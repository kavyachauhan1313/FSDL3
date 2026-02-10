import json
import requests
import pandas as pd
from io import StringIO
from datetime import datetime as dt
from datetime import timedelta
import datetime
import time
import os
import sys
from kiteconnect import KiteConnect
#from common import random_order_id



def main():
    print("Sanjay Entering lambda_handler")
    #Varsha
    api_key="p28fynrxycp2n1y3"
    access_token = os.environ["VACCESS_TOKEN"]
    #access_token = "Z63iTynOZoos0cn1aKvUkVJk2feUFZ7M"
        
    kite = KiteConnect(api_key)    
    kite.set_access_token(access_token)
 
    tradingsymbol = f"NIFTY23N1619950CE"
    qty = 7200
    no_of_slices = 0
    remaining_qty = 0
    index_symbol = os.environ["INDEX_SYMBOL"]
    if index_symbol == 'NIFTY FIN SERVICE':
        freeze_qty = 1600
    elif index_symbol == 'NIFTY BANK':
        freeze_qty = 900
    elif index_symbol == 'NIFTY 50':
        freeze_qty = 1800        
    elif index_symbol == 'NIFTY MID SELECT':
        freeze_qty = 3000
    if qty > freeze_qty:
        no_of_slices = int(qty/freeze_qty)
    remaining_qty = qty - (no_of_slices*freeze_qty)
    print("Sanjay   remaing qnt =", remaining_qty, "no_of_slices",  no_of_slices)
  

#entering new strike 
    count = 0
    while (count < no_of_slices):
        count = count + 1
        kite.place_order(tradingsymbol={tradingsymbol},quantity={freeze_qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
        print( "tradingsymbol", tradingsymbol, "  selling", count, freeze_qty)
    
    if remaining_qty > 0:
        kite.place_order(tradingsymbol={tradingsymbol},quantity={remaining_qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
        print("tradingsymbol", tradingsymbol,"  selling remaing qnt", remaining_qty)                

#entering stop loss orders new strike 

    count = 0
    sl = 30
    price = 40
    while (count < no_of_slices):
        count = count + 1
        kite.place_order(tradingsymbol={tradingsymbol},quantity={freeze_qty},exchange="NFO",order_type="SL",transaction_type="BUY",product="MIS", variety="regular", trigger_price={sl},  price={price})
        print( "tradingsymbol", tradingsymbol, "  selling", count, freeze_qty)
    
    if remaining_qty > 0:
        kite.place_order(tradingsymbol={tradingsymbol},quantity={remaining_qty},exchange="NFO",order_type="SL",transaction_type="BUY",product="MIS", variety="regular", trigger_price={sl},  price={price})
        print("tradingsymbol", tradingsymbol,"  selling remaing qnt", remaining_qty)                

#####################################################################################################################

    #Sanjay
    api_key="r8z8r52u6wyp7e9b"
    access_token = os.environ["SACCESS_TOKEN"]
        
    kite = KiteConnect(api_key)    
    kite.set_access_token(access_token)
 
#entering new strike 
    count = 0
    while (count < no_of_slices):
        count = count + 1
        kite.place_order(tradingsymbol={tradingsymbol},quantity={freeze_qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
        print( "tradingsymbol", tradingsymbol, "  selling", count, freeze_qty)
    
    if remaining_qty > 0:
        kite.place_order(tradingsymbol={tradingsymbol},quantity={remaining_qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
        print("tradingsymbol", tradingsymbol,"  selling remaing qnt", remaining_qty)                

#entering stop loss orders new strike 

    count = 0
    sl = 30
    price = 40
    while (count < no_of_slices):
        count = count + 1
        kite.place_order(tradingsymbol={tradingsymbol},quantity={freeze_qty},exchange="NFO",order_type="SL",transaction_type="BUY",product="MIS", variety="regular", trigger_price={sl},  price={price})
        print( "tradingsymbol", tradingsymbol, "  selling", count, freeze_qty)
    
    if remaining_qty > 0:
        kite.place_order(tradingsymbol={tradingsymbol},quantity={remaining_qty},exchange="NFO",order_type="SL",transaction_type="BUY",product="MIS", variety="regular", trigger_price={sl},  price={price})
        print("tradingsymbol", tradingsymbol,"  selling remaing qnt", remaining_qty)                


if __name__ == "__main__":
    main()