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
access_token = "DYB37O5xijwT40PnaAnGj4cgpxB4kXbX"
headers = {"X-Kite-Version" : "3", "Authorization" : f"token {api_key}:{access_token}"}

def get_ist_now():
    return dt.now()


def main():
    current_time = get_ist_now()
    print("Sanjay Entering Main")
    kite = KiteConnect(api_key="p28fynrxycp2n1y3")    
    kite.set_access_token("DYB37O5xijwT40PnaAnGj4cgpxB4kXbX")
    no_time_stop_hit = 0
    no_time_profit_hit = 0
    lost_point = 0
    win_point = 0
    profit_loss = 0
    no_SL_target_hit = 0
    datesframe = pd.read_csv('dates.csv')
    for index, content in datesframe.iterrows():
        startdate  = datesframe.at[ index,'startdate']
        enddate = datesframe.at[ index,'enddate']
        previousdate = datesframe.at[ index,'previousdate']
        #startdate= '05-10-2024'
        #enddate= '05-11-2024'
        sell_price = 0
        buy_price = 0
        prev_day_close = 0
        prev_day_high = 0
        prev_day_low = 0
        candle_high = 0
        candle_low = 0
        candle_open = 0
        candle_close = 0
        insturment_token_list = [256265]
        #interval_cadence= 'minute'
        from_date   = pd.Timestamp(startdate)
        to_date = pd.Timestamp(enddate)
        previous_date = pd.Timestamp(previousdate)
        #from_date   = startdate
        #to_date = enddate
        today_date = 0
        order_triggerd_short = False
        order_triggerd_long = False
        order_triggerd = False
        #print("Entering historical data")
        #data for CE candle - 
        #finnifty 18000CE - 13837570
        #finnifty 18100CE - 13838082
        #data for PE candle - 
        #finnifty 18000PE - 13837826
        #finnifty 18100PE - 13838338
        #Nifty 50 - 256265

            #print("******************* getting previous data *******************")    
        df_previousday = pd.DataFrame(kite.historical_data(insturment_token_list[0], previous_date, previous_date, 'day', False, True))
       # df_previousday.to_csv('file3.csv')
       # df_prev = pd.read_csv('file3.csv')
        #df_prev_30mins = df_prev_30mins[df_prev_30mins.select_dtypes(object).apply(lambda row: row.str.contains('15:15'), axis=1).any(axis=1)]
        #print(df_prev_30mins)
        for index, content in df_previousday.iterrows():
            prev_day_close = df_previousday.at[ index,'close']
            prev_day_high = df_previousday.at[ index,'high']
            prev_day_low = df_previousday.at[ index,'low']
            prev_date = df_previousday.at[index,'date']
        #print("******************* getting 30 mins data *******************")             
        df = pd.DataFrame(kite.historical_data(insturment_token_list[0], from_date, to_date, '30minute', False, True))
        df.to_csv('file2.csv')
        #print(df)
        df_30mins = pd.read_csv('file2.csv')   
        df_30mins = df_30mins[df_30mins.select_dtypes(object).apply(lambda row: row.str.contains('09:15'), axis=1).any(axis=1)]
        #print(df_30mins)

#3 minutes data
        df_3mins = pd.DataFrame(kite.historical_data(insturment_token_list[0], from_date, to_date, '3minute', False, True))
        #remove all enteries upto 9:59 AM
        df_3mins = df_3mins.loc[~df_3mins.apply(lambda row : any('09:' in str(cell) for cell in row) ,axis=1)]
        #print(df_3mins)
        for index, content in df_30mins.iterrows():
            candle_high  = df_30mins.at[ index,'high']
            candle_low = df_30mins.at[ index,'low']
            candle_open = df_30mins.at[ index,'open']
            candle_close = df_30mins.at[ index,'close']
            today_date = df_30mins.at[index,'date']

        #print("candle_high", candle_high, "prev_day_high", prev_day_high,"candle_low",candle_low, "prev_day_low", prev_day_low)   
        for index, content in df_3mins.iterrows():
            candle_high_3min  = df_3mins.at[ index,'high']
            candle_low_3min = df_3mins.at[ index,'low']
            candle_close = df_3mins.at[ index,'close']
            timestamp = df_3mins.at[index,'date']
            if candle_high_3min > candle_high +10 and order_triggerd_long == False and order_triggerd == False:
                print(timestamp, "long is initiated", "entryprice",candle_high_3min, "entry point",candle_high)
                order_triggerd_long = True
                order_triggerd = True
                buy_price  =  candle_high_3min
            elif candle_low_3min < candle_low- 10 and order_triggerd_short == False and order_triggerd == False:
            
                print(timestamp, "short initiated", "entryprice", candle_low_3min,"entry point", candle_low)
                order_triggerd_short = True
                order_triggerd = True
                sell_price = candle_low_3min
        
            if order_triggerd_long == True and candle_low_3min < buy_price - 50:
                print("stoploss hit for long inititated")
                no_time_stop_hit  = no_time_stop_hit +1 
                lost_point = lost_point + buy_price - candle_low_3min
                order_triggerd = False
                order_triggerd_long = False
                break
            if order_triggerd_long == True and candle_high_3min > buy_price + 50:
                print("profit target achieved for long inititated ")
                no_time_profit_hit  = no_time_profit_hit +1 
                win_point = win_point +  candle_high_3min - buy_price
                order_triggerd = False
                order_triggerd_long = False
                break
            if order_triggerd_short == True and candle_high_3min > sell_price + 50:
                
                no_time_stop_hit  = no_time_stop_hit +1 
                lost_point = lost_point + candle_high_3min - sell_price
                order_triggerd = False
                order_triggerd_short = False
                print("stoploss hit for short inititated", lost_point)
                break
            if order_triggerd_short == True and candle_low_3min < sell_price - 50:
                no_time_profit_hit  = no_time_profit_hit +1
                win_point = win_point +  sell_price - candle_low_3min
                order_triggerd = False
                order_triggerd_short = False
                print("profit target achieved for short inititated ", win_point)
                break
        if order_triggerd == True and order_triggerd_short == True:
            profit_loss = profit_loss + sell_price - candle_close
            no_SL_target_hit = no_SL_target_hit +1

        if order_triggerd == True and order_triggerd_long == True:
            profit_loss = profit_loss + candle_close - buy_price
            no_SL_target_hit = no_SL_target_hit +1

    print("number of times profit hit", no_time_profit_hit)
    print("number of times stoploss hit", no_time_stop_hit)
    print("lost_point", lost_point)
    print("win_point", win_point)
    print("profitloss_point", profit_loss, "number of time nothing hit", no_SL_target_hit)


if __name__ == "__main__":
    main()