import json
import requests
import pandas as pd
from io import StringIO
import sys
import os
from kiteconnect import KiteConnect
#from common import random_order_id

class LatestValuesArray:
    def __init__(self):
        self.latest_values = []

    def add_value(self, value):
        if len(self.latest_values) >= 10:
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

def main():
 
    latest_values_array = LatestValuesArray()

    # Adding values to the array
    for i in range(15):
        latest_values_array.add_value(i)

    # Retrieving the latest 10 values
    latest_values = latest_values_array.get_latest_values()
    print("Latest 10 values:", latest_values)
    min_value = latest_values_array.get_min_value()
    max_value = latest_values_array.get_max_value()
    print("Minimum value:", min_value)
    print("Maximum value:", max_value)
    latest_values_array.reset_array(0)
    print("Latest 10 values:", latest_values)
if __name__ == "__main__":
    main()  