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

def main():
        #Varsha
#        api_key="p28fynrxycp2n1y3"
#        access_token = os.environ["VACCESS_TOKEN"]
 
#kavya
    api_key="j89ltvy1uayva911"
    access_token = os.environ["KACCESS_TOKEN"]
    print("access_token", access_token)
 
    kite = KiteConnect(api_key)    
    kite.set_access_token(access_token)
    headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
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

#retieving all orders
    orders = kite.orders()
    #print(orders)
    orders_df = pd.DataFrame(orders)
    #TRIGGER PENDING, EXECUTED, OPEN, CANCELLED, AMO REQ RECIEVED
    open_orders = orders_df[(orders_df['status'] == "TRIGGER PENDING")]
    #print(open_orders)
    for ind in open_orders.index:
      #print(open_orders['order_id'][ind])
      kite.cancel_order(order_id=open_orders['order_id'][ind], variety="regular")
 
# Retrieving Positions
    positions = kite.positions()
    #print(positions)
    positions_df = pd.DataFrame(positions)
    for ind in positions_df.index:
        if positions_df['net'][ind]['quantity'] < 0:
            print(" Buy and exit open positions", abs(positions_df['net'][ind]['quantity']), positions_df['net'][ind]['tradingsymbol'])
            qty = abs(positions_df['net'][ind]['quantity'])
            no_of_slices = 0
            remaining_qty = 0
            if qty > freeze_qty:
                no_of_slices = int(qty/freeze_qty)
            remaining_qty = qty - (no_of_slices*freeze_qty)
            count = 0
            while (count < no_of_slices):
                count = count + 1
                #buy positions_df['net'][ind]['tradingsymbol']
                kite.place_order(tradingsymbol=positions_df['net'][ind]['tradingsymbol'],quantity=freeze_qty,exchange="NFO",order_type="MARKET",transaction_type="BUY",product="MIS", variety="regular")
                print("remaining qty",freeze_qty, positions_df['net'][ind]['tradingsymbol'] )
            if remaining_qty > 0:
                print("remaining qty",remaining_qty, positions_df['net'][ind]['tradingsymbol'] )
                kite.place_order(tradingsymbol=positions_df['net'][ind]['tradingsymbol'],quantity=remaining_qty,exchange="NFO",order_type="MARKET",transaction_type="BUY",product="MIS", variety="regular")
        if positions_df['net'][ind]['quantity'] > 0:
            print("sell and exit positions", positions_df['net'][ind]['quantity'], positions_df['net'][ind]['tradingsymbol'])
            #sell positions_df['net'][ind]['tradingsymbol']
            qty = abs(positions_df['net'][ind]['quantity'])
            no_of_slices = 0
            remaining_qty = 0
            if qty > freeze_qty:
                no_of_slices = int(qty/freeze_qty)
            remaining_qty = qty - (no_of_slices*freeze_qty)
            count = 0
            while (count < no_of_slices):
                count = count + 1
                kite.place_order(tradingsymbol=positions_df['net'][ind]['tradingsymbol'],quantity=freeze_qty,exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
                print("remaining qty",freeze_qty, positions_df['net'][ind]['tradingsymbol'] )
            if remaining_qty > 0:
                kite.place_order(tradingsymbol=positions_df['net'][ind]['tradingsymbol'],quantity=remaining_qty,exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
                print("remaining qty",remaining_qty, positions_df['net'][ind]['tradingsymbol'] )

    #Varsha
    api_key="p28fynrxycp2n1y3"
    access_token = os.environ["VACCESS_TOKEN"]
    print("Varsha's access_token", access_token)
 
    kite = KiteConnect(api_key)    
    kite.set_access_token(access_token)
    headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}
    no_of_slices = 0
    remaining_qty = 0          

#retieving all orders
    orders = kite.orders()
    #print(orders)
    orders_df = pd.DataFrame(orders)
    #TRIGGER PENDING, EXECUTED, OPEN, CANCELLED, AMO REQ RECIEVED
    open_orders = orders_df[(orders_df['status'] == "TRIGGER PENDING")]
    #print(open_orders)
    for ind in open_orders.index:
        #print(open_orders['order_id'][ind])
        kite.cancel_order(order_id=open_orders['order_id'][ind], variety="regular")
 
    # Retrieving Positions
    positions = kite.positions()
    #print(positions)
    positions_df = pd.DataFrame(positions)
    for ind in positions_df.index:
        if positions_df['net'][ind]['quantity'] < 0:
            print(" Buy and exit open positions", abs(positions_df['net'][ind]['quantity']), positions_df['net'][ind]['tradingsymbol'])
            qty = abs(positions_df['net'][ind]['quantity'])
            no_of_slices = 0
            remaining_qty = 0
            if qty > freeze_qty:
                no_of_slices = int(qty/freeze_qty)
            remaining_qty = qty - (no_of_slices*freeze_qty)
            count = 0
            while (count < no_of_slices):
                count = count + 1
                #buy positions_df['net'][ind]['tradingsymbol']
                kite.place_order(tradingsymbol=positions_df['net'][ind]['tradingsymbol'],quantity=freeze_qty,exchange="NFO",order_type="MARKET",transaction_type="BUY",product="MIS", variety="regular")
                print("remaining qty",freeze_qty, positions_df['net'][ind]['tradingsymbol'] )
            if remaining_qty > 0:
                print("remaining qty",remaining_qty, positions_df['net'][ind]['tradingsymbol'] )
                kite.place_order(tradingsymbol=positions_df['net'][ind]['tradingsymbol'],quantity=remaining_qty,exchange="NFO",order_type="MARKET",transaction_type="BUY",product="MIS", variety="regular")
        if positions_df['net'][ind]['quantity'] > 0:
            print("sell and exit positions", positions_df['net'][ind]['quantity'], positions_df['net'][ind]['tradingsymbol'])
            #sell positions_df['net'][ind]['tradingsymbol']
            qty = abs(positions_df['net'][ind]['quantity'])
            no_of_slices = 0
            remaining_qty = 0
            if qty > freeze_qty:
                no_of_slices = int(qty/freeze_qty)
            remaining_qty = qty - (no_of_slices*freeze_qty)
            count = 0
            while (count < no_of_slices):
                count = count + 1
                kite.place_order(tradingsymbol=positions_df['net'][ind]['tradingsymbol'],quantity=freeze_qty,exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
                print("remaining qty",freeze_qty, positions_df['net'][ind]['tradingsymbol'] )
            if remaining_qty > 0:
                kite.place_order(tradingsymbol=positions_df['net'][ind]['tradingsymbol'],quantity=remaining_qty,exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")
                print("remaining qty",remaining_qty, positions_df['net'][ind]['tradingsymbol'] )
if __name__ == "__main__":
    main()