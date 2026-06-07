import pandas as pd
import json

def convert_excel(excel_path, output_file='weights.json'):
    try:

        #skip rows=4 used so pandas doesnt get confused and finds the titles
        df = pd.read_excel(excel_path, skiprows=4)
        # make columns readable and refinded
        df.columns = df.columns.str.strip()

        #Validation that columns and tickers match
        if 'Ticker' not in df.columns or 'Weight' not in df.columns:
            print("Error: Could not find 'Ticker' or 'Weight' columns. Check the excel file to make sure you skipped the right amount of rows")
            print(f"Columns found: {df.columns.tolist()}")
            return
        
        #Drop/discard any rows that are not relevant/dont have ticker
        df = df.dropna(subset=['Ticker'])
        # Convert the weights to decimals because they data
        # has it in percentcage.
        # we will do data formatting afterwards
        if df['Weight'].max() > 1:
            df['Weight'] = df['Weight'] / 100
        # Creating a mapping variable for ticker -> weight
        weights = dict(zip(df['Ticker'], df['Weight']))
        #save to the json file for easy matching
        with open(output_file, 'w') as f:
            json.dump(weights, f, indent=4)
        print(f"Successfuly loaded data! {output_file} updated with {len(weights)} tickers from ETF.")
    except Exception as e:
     print(f"An error occurred: {e}")
if __name__ == "__main__":
    #when calling the function use what the excel file is named
    convert_excel('xfor3.xlsx')



