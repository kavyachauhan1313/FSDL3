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


def main():
    print("Sanjay Entering lambda_handler")
    kite = KiteConnect(api_key="p28fynrxycp2n1y3")    
    kite.set_access_token("Z63iTynOZoos0cn1aKvUkVJk2feUFZ7M")
 
    tradingsymbol = f"NIFTY23O0519500PE"
    tradingsymbolroll = f"NIFTY23O0519550PE"

    qty = 7200
    no_of_slices = 0
    remaining_qty = 0
    freeze_qty = 1800
    if qty > freeze_qty:
        no_of_slices = int(qty/freeze_qty)
    remaining_qty = qty - (no_of_slices*freeze_qty)
    print("Sanjay   remaing qnt =", remaining_qty, "no_of_slices",  no_of_slices)
    
 #exiting current strike
    count = 0
    while (count < no_of_slices):
        count = count + 1
        kite.place_order(tradingsymbol={tradingsymbol},quantity={freeze_qty},exchange="NFO",order_type="MARKET",transaction_type="BUY",product="MIS", variety="regular")
        print( "tradingsymbol", tradingsymbol, "  buying", count, freeze_qty)
    
    if remaining_qty > 0:
        kite.place_order(tradingsymbol={tradingsymbol},quantity={remaining_qty},exchange="NFO",order_type="MARKET",transaction_type="BUY",product="MIS", variety="regular")
        print("tradingsymbol", tradingsymbol,"  buying remaing qnt", remaining_qty)                

#entering new strike 
    count = 0
    while (count < no_of_slices):
        count = count + 1
        kite.place_order(tradingsymbol={tradingsymbolroll},quantity={freeze_qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
        print( "tradingsymbol", tradingsymbolroll, "  selling", count, freeze_qty)
    
    if remaining_qty > 0:
        kite.place_order(tradingsymbol={tradingsymbolroll},quantity={remaining_qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
        print("tradingsymbol", tradingsymbolroll,"  selling remaing qnt", remaining_qty)                
                
 

if __name__ == "__main__":
    main()