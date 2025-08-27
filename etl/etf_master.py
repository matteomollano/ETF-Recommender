import requests, pandas as pd
from utils.user_agent import get_user_agent
from bs4 import BeautifulSoup

def get_etf_master() -> pd.DataFrame:
    """
    Scrapes ETF data from stockanalysis.com, filters for equity ETFs with assets under management (AUM) greater than $2 billion, and returns the result as a pandas DataFrame.

    Returns:
        pd.DataFrame: Filtered DataFrame of equity ETFs with AUM > $2B. Returns an empty DataFrame if the request fails.
    """
    user_agent = get_user_agent()

    url = "https://stockanalysis.com/etf/screener/"
    response = requests.get(url, headers = {'User-Agent': user_agent})

    if response.status_code != 200:
        print(f"Error. Status Code: {response.status_code}")
        return pd.DataFrame() # return empty dataframe to keep return type consistent
    
    soup = BeautifulSoup(response.text, 'html.parser')

    # data is in the script tag, so we can extract from there
    script = soup.find_all('script')[-1].text

    # find the start of the data, and cut off everything before
    idx = script.find('slash:')
    script = script[idx+51:]

    # find the end of the data, and cut off rest
    idx2=script.find('fullWidth')
    script=script[:idx2-1]

    s = 'Symbol'
    n = 'Name'
    assetClass = 'assetClass'
    aum = 'AUM'
    price = 'price'
    change = 'change'
    volume = 'volume'
    holdings = 'holdings'
    null=None

    holdings_dict = eval(script)
    df = pd.DataFrame(holdings_dict)

    # get equity stocks with assets > 2 billion
    df_equity = df[(df.assetClass == 'Equity') & (df.AUM > 2e9)]

    # strip whitespcae from string columns
    df_equity.loc[:, 'Symbol'] = df_equity['Symbol'].str.strip()
    df_equity.loc[:, 'Name'] = df_equity['Name'].str.strip()
    
    return df_equity


if __name__ == "__main__":
    # get latest etf master dataframe
    df_etf_master = get_etf_master()
    # save to a json file
    df_etf_master.to_json("../json/etf_master.json", orient="records", indent=4)