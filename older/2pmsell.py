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
 
    tradingsymbol = f"NIFTY23O0519550PE"
    qty = 1800
    kite.place_order(tradingsymbol={tradingsymbol},quantity={qty},exchange="NFO",order_type="MARKET",transaction_type="SELL",product="MIS", variety="regular")

             
 

if __name__ == "__main__":
    main()