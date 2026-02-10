import pandas as pd
from datetime import datetime, timedelta
def main():

    # Create sample data
    data = {
        "StartDate": [(datetime.now() - timedelta(days=i+1)).strftime("%m-%d-%Y") for i in range(800)],
        "EndDate": [(datetime.now() - timedelta(days=i)).strftime("%m-%d-%Y") for i in range(800)]
    }

    # Create a DataFrame
    df = pd.DataFrame(data)

    # Save the DataFrame to a CSV file
    df.to_csv('serial_dates.csv')

if __name__ == "__main__":
    main()