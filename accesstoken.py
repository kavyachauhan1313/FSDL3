import json
import requests
import pandas as pd
from io import StringIO
from datetime import datetime as dt
from datetime import timedelta
import datetime
import time
from kiteconnect import KiteConnect
from kiteconnect import KiteConnect
import sys
def main():
    #print("Sanjay Entering Main")
    n = len(sys.argv)
    print("Total arguments passed:", n)
    print("\nName of Python script:", sys.argv[0])
    if sys.argv[1] == '-k':
        #kavya's accesstoken
        api_key="j89ltvy1uayva911"
        api_secret = "hnit0cvyrwtfsfk4harrua4czw4ux31t"
     
        
        request_token = sys.argv[2]
    elif sys.argv[1] == '-s':
        #Sanjay
        api_key="r8z8r52u6wyp7e9b"
        api_secret = "oj6xfnc8y9l469iisqk444zz9jklpt5h"
     
        
        request_token = sys.argv[2]
    elif sys.argv[1] == '-v':
        #Varsha
        api_key="p28fynrxycp2n1y3"
        api_secret = "7b8hydkj8wj9vitk79cvicgdbcj7eswf"
        request_token = sys.argv[2]
    else:
        api_key="garbage"
    
    print(api_key)
    kite = KiteConnect(api_key=api_key)
# first argument is request token, second arguments is api_secret
    print (kite.generate_session(request_token, api_secret))


if __name__ == "__main__":
    main()  