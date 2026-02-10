import pandas as pd
from datetime import datetime, timedelta
# Function to generate start dates excluding weekends
def generate_weekdays(start_date, num_days):
    dates = []
    current_date = start_date
    while len(dates) < num_days:
        if current_date.weekday() < 5:  # Monday to Friday are 0-4
            dates.append(current_date)
        current_date -= timedelta(days=1)
    return dates
def main():
    # Generate start dates excluding weekends
    start_dates = generate_weekdays(datetime.now(), 40)
    start_dates_formatted = [date.strftime("%m-%d-%Y") for date in start_dates]

    # Generate end dates (including weekends)
    end_dates = [(datetime.now() - timedelta(days=i)).strftime("%m-%d-%Y") for i in range(40)]

    # Create data dictionary
    data = {
        "StartDate": start_dates_formatted,
        "EndDate": end_dates
    }

    # Create a DataFrame
    df = pd.DataFrame(data)
    # Save the DataFrame to a CSV file
    df.to_csv('serial_dates.csv')

if __name__ == "__main__":
    main()