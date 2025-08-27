from etf_master import get_etf_master
import os, pandas as pd, json

def store_ssga_holdings():
    """
    Extracts and processes SSGA ETF holdings from Excel files in the 'ssga' directory, 
    filters them based on the ETF master tickers, cleans and standardizes the data, 
    and saves the results to a JSON file ('ssga_holdings.json').
    
    Returns:
        None
    """
    df_etf_master = get_etf_master()
    etf_master_tickers = list(df_etf_master['Symbol'])
    
    ssga_etf_holdings = []

    for filename in os.listdir('ssga'):
        # extract the etf_symbol from the filename
        etf_symbol = filename.split('-')[-1].split('.')[0].upper()

        if etf_symbol in etf_master_tickers:
            df = pd.read_excel(f'ssga/{filename}', skiprows=4)
            df = df.dropna()
            df = df[df['Ticker'] != '-']

            if 'Market Value' in df.columns:
                df_to_store = df.loc[ :, ['Ticker', 'Name', 'Market Value', 'Weight', 'Shares Held']]
                df_to_store = df.to_store.rename(columns={'Market Value': 'MarketValue'})
            else:
                df_to_store = df.loc[ :, ['Ticker', 'Name', 'Weight', 'Shares Held']]

            df_to_store = df_to_store.rename(columns={'Shares Held': 'Shares'})
            df_to_store['Ticker'] = df_to_store['Ticker'].str.strip()
            df_to_store['Name'] = df_to_store['Name'].str.strip()

            holdings_list = df_to_store.to_dict('records')

            data = {
                'ETF': etf_symbol,
                'Holdings': holdings_list
            }
            ssga_etf_holdings.append(data)
        # else:
        #     print(f"{etf_symbol} not in etf master")
    
    # save ssga holdings data to json file
    with open("../json/ssga_holdings.json", "w") as file:
        json.dump(ssga_etf_holdings, file, indent=4)
        

if __name__ == "__main__":
   store_ssga_holdings()