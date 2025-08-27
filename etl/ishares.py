import requests, pandas as pd, time, json
from bs4 import BeautifulSoup
from etf_master import get_etf_master
from utils.chromedriver import get_chromedriver

def get_ishare_etf_links() -> dict:
    """
    Retrieves a dictionary mapping ETF tickers (from the ETF master list) to their corresponding iShares ETF detail page URLs.

    Returns:
        dict: A dictionary where keys are ETF tickers and values are the relative URLs to their iShares detail pages.
              Example: {'AAXJ': '/us/products/239601/ishares-msci-all-country-asia-ex-japan-etf'}
    """
    # get list of ETF master tickers, need to find holdings information for them from iShares
    df_etf_master = get_etf_master()
    etf_tickers_list = list(df_etf_master['Symbol'])

    ishares_link = "https://www.ishares.com/us/products/etf-investments#/?productView=etf&pageNumber=1&sortColumn=totalNetAssets&sortDirection=desc&dataView=keyFacts&showAll=true"
    response = requests.get(ishares_link)
    soup = BeautifulSoup(response.text, 'html.parser')

    tds = soup.find_all(class_='links')

    ticker_to_href = {}
    for i in range(0, len(tds), 2):
        anchor_tag = tds[i].contents[0]
        href = anchor_tag.get('href')
        ticker = anchor_tag.text

        if ticker in etf_tickers_list:
            ticker_to_href[ticker] = href

    ticker_to_href = dict(sorted(ticker_to_href.items()))
    return ticker_to_href


def store_ishares_holdings():
    """
    Scrapes and processes holdings data for all iShares ETFs found in the ETF master list.
    
    The function saves the holdings data as a JSON file named 'ishares_holdings.json'.

    Returns:
        None
    """
    ticker_to_href = get_ishare_etf_links()
    driver = get_chromedriver()

    ishares_etf_holdings = []

    for etf_symbol, link in ticker_to_href.items():
        print(f"etf_symbol: {etf_symbol}")
        ishares_holding_link = f'https://www.ishares.com{link}'

        # get the webpage using the selenium driver
        # this will get the html source code INCLUDING the dynamically generated JavaScript components
        # this is WHY we need selenium (since the table of data that we need is a JavaScript component)
        driver.get(ishares_holding_link)
        time.sleep(2)

        soup = BeautifulSoup(driver.page_source,'html.parser')
        anchor_tags = soup.find_all(class_="icon-xls-export")

        # find the correct anchor tag, since there are multiple that have the class name "icon-xls-export"
        for a in anchor_tags:
            if a.text == 'Detailed Holdings and Analytics':
                anchor_tag = a
                break

        href = anchor_tag.get('href')
        holdings_data_link = f'https://www.ishares.com{href}'
        # print(holdings_data_link)

        df = pd.read_csv(holdings_data_link, skiprows=9)

        # get rid of null rows at the bottom of df
        df = df.dropna()

        # fix since one of the etf symbols (HEFA) has the header row repeated (so it is one of the rows in the df)
        df = df[df['Ticker'] != 'Ticker']

        # strip additional whitespace from string columns
        df['Ticker'] = df['Ticker'].str.strip()
        df['Name'] = df['Name'].str.strip()
        
        # dynamically detect the format based on dataframe columns
        cols = df.columns

        # the webpages for some etf symbols have a slightly different dataframe structure
        # so we need to modify the code for these cases
        if {'Market Weight'}.issubset(cols):
            # get the Ticker, Name, MarketValue, MarketWeight, and Shares
            df_to_store = df.loc[ :, ['Ticker', 'Name', 'Market Value', 'Market Weight', 'Quantity']]
            
            # rename columns
            df_to_store = df_to_store.rename(columns={'Market Value': 'MarketValue'})
            df_to_store = df_to_store.rename(columns={'Market Weight': 'Weight'})
            df_to_store = df_to_store.rename(columns={'Quantity': 'Shares'})

            # replace '-' with '0' in MarketWeight column
            df_to_store['Weight'] = df_to_store['Weight'].replace('-', '0')

            # convert columns to float
            df_to_store['MarketValue'] = df_to_store['MarketValue'].str.replace(",", "").astype(float)
            df_to_store['Shares'] = df_to_store['Shares'].str.replace(",", "").astype(float)

            # convert the columns to float
            df_to_store['Weight'] = df_to_store['Weight'].astype(float)

        else: # default format with Weight (%) column
            # get the Ticker, Name, MarketValue, Weight, and Shares
            df_to_store = df.loc[ :, ['Ticker', 'Name', 'Market Value', 'Weight (%)', 'Quantity']]

            # rename the columns
            df_to_store = df_to_store.rename(columns={'Market Value': 'MarketValue'})
            df_to_store = df_to_store.rename(columns={'Weight (%)': 'Weight'})
            df_to_store = df_to_store.rename(columns={'Quantity': 'Shares'})

            # convert columns to float
            df_to_store['MarketValue'] = df_to_store['MarketValue'].str.replace(",", "").astype(float)
            df_to_store['Weight'] = df_to_store['Weight'].astype(float)
            df_to_store['Shares'] = df_to_store['Shares'].str.replace(",", "").astype(float)

        # get the list of holdings for each etf_symbol
        holdings_list = df_to_store.to_dict('records')

        data = {
            'ETF': etf_symbol,
            'Holdings': holdings_list
        }

        # add the data for this etf_symbol to the ishare etf holdings list
        ishares_etf_holdings.append(data)

    # print("\n----------------------------------------------------------\n")
    
    # save the ishares holdings to a json file
    with open("../json/ishares_holdings.json", "w") as file:
        json.dump(ishares_etf_holdings, file, indent=4)
  
  
if __name__ == "__main__":
    store_ishares_holdings()