from utils.user_agent import get_user_agent
from etf_master import get_etf_master
import pandas as pd
import requests, json

def check_invesco_page(tic: str) -> bool:
    """
    Check if an Invesco ETF page exists for a given ticker symbol.

    Args:
        tic (str): The ETF ticker symbol.

    Returns:
        bool: True if the Invesco ETF page exists (HTTP 200), False otherwise.
    """
    url = f'https://www.invesco.com/us/financial-products/etfs/product-detail?audienceType=Investor&ticker={tic}'
    user_agent = get_user_agent()
    try:
        response = requests.get(url, headers={'User-Agent': user_agent}, timeout=2)
        if response.status_code == 200:
            return True
        elif response.status_code >= 400:
            return False
    except requests.exceptions.RequestException:
        return False

def get_invesco_tickers() -> list:
    """
    Retrieve a list of ETF ticker symbols that are present on Invesco's website.

    Returns:
        list: A list of ticker symbols (str) available on Invesco.
    """
    # get full list of ETF master tickers
    df_etf_master = get_etf_master()
    etf_ticker_symbols = list(df_etf_master['Symbol'])
    
    # filter for tickers that are present on invesco's website
    ticker_status = {symbol: check_invesco_page(symbol) for symbol in etf_ticker_symbols}
    invesco_tickers = [symbol for symbol, status in ticker_status.items() if status]
    
    # invesco_tickers = ['QQQ', 'RSP', 'QQQM', 'SPHQ', 'SPMO', 'XLG', 'SPLV', 'PRF', 'PBUS', 'RWL', 'PPA', 'XMHQ', 'OMFL', 'KBWB', 'XMMO', 'RSPT', 'SPHD', 'SPGP', 'KLMN', 'PRFZ', 'PHO', 'PXF']
    
    return invesco_tickers
    
def store_invesco_holdings():
    """
    Download, filter, and store holdings data for all Invesco ETFs found in the ETF master list.

    The function saves the holdings data as a JSON file named 'invesco_holdings.json'.
    
    Returns:
        None
    """
    # get the invesco tickers from the ETF master
    invesco_tickers = get_invesco_tickers()

    # create a list to store all invesco holdings
    invesco_etf_holdings = []

    for ticker in invesco_tickers:
        url = f'https://www.invesco.com/us/financial-products/etfs/holdings/main/holdings/0?audienceType=Investor&action=download&ticker={ticker}'
        df = pd.read_csv(url)

        # filter for common stock only
        filter = df['Class of Shares'] == 'Common Stock'
        df = df[filter]

        # get rid of the commas in the numeric fields, and convert to float types
        df['Shares/Par Value'] = df['Shares/Par Value'].str.replace(',', '').astype(float)
        df['MarketValue'] = df['MarketValue'].str.replace(',', '').astype(float)
        df['Weight'] = df['Weight'].astype(float)

        df_to_store = df.copy()
        
        # rename columns
        df_to_store = df_to_store.rename(columns={'Holding Ticker': 'Ticker'})
        df_to_store = df_to_store.rename(columns={'Shares/Par Value': 'Shares'})
        
        # df_to_store = df_to_store.iloc[ :, [2, 3, 4, 5, 6]]
        df_to_store = df_to_store.loc[ :, ['Ticker', 'Name', 'MarketValue', 'Weight', 'Shares']]

        # get rid of additional whitespace in string columns
        df_to_store['Ticker'] = df_to_store['Ticker'].str.strip()
        df_to_store['Name'] = df_to_store['Name'].str.strip()

        holdings_list = df_to_store.to_dict('records')

        data = {
            'ETF': ticker,
            'Holdings': holdings_list
        }

        print(f"Adding data for etf ticker: {ticker}")
        
        invesco_etf_holdings.append(data)

    # save the invesco holdings to a json file
    with open("../json/invesco_holdings.json", "w") as file:
        json.dump(invesco_etf_holdings, file, indent=4)
        

if __name__ == "__main__":
    store_invesco_holdings()