import json
import requests
import pandas as pd
from io import StringIO
from datetime import datetime as dt
from datetime import timedelta
import datetime
import time
from kiteconnect import KiteConnect
import csv
#from common import random_order_id

quote = "https://api.kite.trade/quote?i="
instruments = "https://api.kite.trade/instruments"
api_key = "p28fynrxycp2n1y3"
access_token = "NE6on0QYlpDXls53v8Y8GFyUXkx6pPDc"
headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}

def get_ist_now():
    return dt.now()


def main():
    current_time = get_ist_now()
    print("Sanjay Entering Main")
    kite = KiteConnect(api_key="p28fynrxycp2n1y3")    
    kite.set_access_token("NE6on0QYlpDXls53v8Y8GFyUXkx6pPDc")
    startdate= '27-01-2023'
    enddate= '31-01-2023'
    candle_oi = 0
    pe_candle_oi = 0
    OI_Change_percentage = 0
    insturment_token_list = [256265, 13837570,13837826, 13838082, 13838338]
    #interval_cadence= 'minute'
    from_date   = pd.Timestamp(startdate)
    to_date = pd.Timestamp(enddate)
    order_triggerd = [False,False, False, False]
    trade_exited = [True,True, True, True]
    candle_oi = [0,0,0,0]
    stop_loss = [0,0,0,0]
    transaction_price = [0,0,0,0]
    short = [False,False, False, False]
    long = [False,False, False, False]
    print("Entering historical data")
    #data for CE candle - 
    #finnifty 18000CE - 13837570
    #finnifty 18100CE - 13838082
    #data for PE candle - 
    #finnifty 18000PE - 13837826
    #finnifty 18100PE - 13838338
    #Nifty 50 - 256265

    for i in range(0, 1):   
        df = pd.DataFrame(kite.historical_data(insturment_token_list[i], from_date, to_date, 'minute', False, True))
        #df.to_csv('file2.csv')
        #print(df)
        
        print("******************************************************************* analysing insturment_token*****************************************************", insturment_token_list[i])    
        for index, content in df.iterrows():
            candle_high  = df.at[ index,'high']
            candle_low = df.at[ index,'low']
            candle_open = df.at[ index,'open']
            candle_close = df.at[ index,'close']
            candle_volume = df.at[index,'volume']
            timestamp = df.at[index,'date']
            candle_length = candle_open - candle_close
            price_change_percentage  = abs(candle_length)*100/candle_open
              
            print(" candle_high is ", candle_high, "candle_low is ",  candle_low)       
            if candle_oi[i] != df.at[index,'oi']:
                oi_change = df.at[index,'oi'] - candle_oi[i]
                if candle_oi[i] !=0:
                    OI_Change_percentage = abs(oi_change) *100/ candle_oi[i]
                candle_oi[i] = df.at[index,'oi']
            if order_triggerd[i] == True and short[i] == True and candle_high > stop_loss[i]:
                trade_exited[i] = True
                order_triggerd[i] = False
                short[i] = False
                MTM =  transaction_price[i] - stop_loss[i]
                print(" MTM is ", MTM, "points", "stop_loss is", stop_loss[i], "sell price was", transaction_price[i], "timestamp ", timestamp)
            elif order_triggerd[i] == True and long[i] == True and candle_low < stop_loss[i]:
                trade_exited[i] = True
                order_triggerd[i] = False
                long[i] = False
                MTM =  stop_loss[i] - transaction_price[i]
                print(" MTM is ", MTM, "points", "stop_loss is", stop_loss[i], "sell price was", transaction_price[i], "timestamp ", timestamp)
            elif order_triggerd[i] == True and long[i] == True and candle_low > stop_loss[i]:
                stop_loss[i] = candle_low
                
            elif order_triggerd[i] == True and short[i] == True and candle_high < stop_loss[i]:
                stop_loss[i] = candle_high
                
            if trade_exited[i] == True and order_triggerd[i] == False and price_change_percentage > 15  and OI_Change_percentage > 5 and candle_oi[i] > 400000:
                #print("price_chg_ % is ", price_change_percentage, "last price", candle_close, "volume: ", df.at[ index,'volume'], "OI_Change %% is ", OI_Change_percentage,"oi_change is ", oi_change, "latst OI is", candle_oi[i], "timestamp: ", timestamp)
                transaction_price[i] = candle_close
                if candle_close > candle_open:
                    stop_loss[i] = candle_low
                    long[i] = True
                if candle_close < candle_open:
                    stop_loss[i] = candle_high
                    short[i] = True
                order_triggerd[i] = True
                trade_exited[i] = False
       
   

if __name__ == "__main__":
    main()