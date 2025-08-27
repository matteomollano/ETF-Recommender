from etl.database import get_mongo_client
import pandas as pd
import scipy
import matplotlib.pyplot as plt
import seaborn as sns

def get_holdings_collection():
    """
    Connects to the MongoDB client and returns the ETF_Holdings collection.

    Returns:
        pymongo.collection.Collection: The ETF holdings collection from the 'ETF_Recommender' database.
    """
    client = get_mongo_client()
    
    # Database and Collection
    db_name = 'ETF_Recommender'
    collection_name = 'ETF_Holdings'
    
    # Access the database and collection
    db = client[db_name]
    holdings_collection = db[collection_name]
    
    return holdings_collection

def get_all_etf_symbols() -> list[str]:
    """
    Retrieves a list of all ETF symbols stored in the ETF_Holdings collection.

    Returns:
        list: A list of ETF ticker symbols (str).
    """
    holdings_collection = get_holdings_collection()
    all_etf_symbols = list(holdings_collection.find({}, {"ETF": 1, "_id": 0}))
    all_etf_symbols = [record['ETF'] for record in all_etf_symbols]
    return all_etf_symbols

def get_etf_df(etf_symbol: str) -> pd.DataFrame:
    """
    Retrieves the holdings DataFrame for a given ETF symbol.

    Args:
        etf_symbol (str): The ticker symbol of the ETF.

    Returns:
        pandas.DataFrame: DataFrame containing 'Ticker' and 'Weight' columns for the ETF's holdings.
    """
    holdings_collection = get_holdings_collection()
    
    document = list(holdings_collection.find({'ETF': etf_symbol}))[0]
    df = pd.DataFrame(document['Holdings'])
    
    # get Ticker and Weight for similarity comparison
    df = df.loc[ :, ['Ticker', 'Weight']]
    return df

def jaccard(set1: set, set2: set) -> float:
    """
    Calculates the Jaccard similarity between two sets of ETF tickers.

    Args:
        set1 (set): First set.
        set2 (set): Second set.

    Returns:
        float: Jaccard similarity coefficient between set1 and set2.
    """
    return len(set1.intersection(set2)) / len(set1.union(set2))

def get_top_10_by_jaccard(target_etf_symbol: str) -> pd.DataFrame:
    """
    Finds the top 10 ETFs most similar to the target ETF based on Jaccard similarity of holdings.

    Args:
        target_etf_symbol (str): The ticker symbol of the target ETF.

    Returns:
        pandas.DataFrame: DataFrame with columns ['ETF Symbol', 'Jaccard Similarity'] for the top 10 similar ETFs.
    """
    # get list of all ETF tickers in the database
    all_etf_symbols = get_all_etf_symbols()

    target_etf_df = get_etf_df(target_etf_symbol)
    target_etf_tickers = set(target_etf_df['Ticker'])

    # remove the target ETF symbol to avoid comparing it to itself
    all_etf_symbols.remove(target_etf_symbol)

    # create a dictionary of 'ETF Symbol' to 'Jaccard Similarity' pairs
    similarity_scores = {}
    for etf_symbol in all_etf_symbols:
        compare_etf_df = get_etf_df(etf_symbol)
        compare_etf_tickers = set(compare_etf_df['Ticker'])
        jaccard_similarity = jaccard(target_etf_tickers, compare_etf_tickers)
        similarity_scores[etf_symbol] = jaccard_similarity

    similarity_scores_df = pd.DataFrame(list(similarity_scores.items()), columns=['ETF Symbol', 'Jaccard Similarity'])
    similarity_scores_df = similarity_scores_df.sort_values(by='Jaccard Similarity', ascending=False).head(10)
    return similarity_scores_df

def cosine_similarity(etf1_df: pd.DataFrame, etf2_df: pd.DataFrame) -> float:
    """
    Calculates the cosine similarity between the holdings of two ETFs.

    Args:
        etf1_df (pandas.DataFrame): DataFrame of the first ETF's holdings with 'Ticker' and 'Weight' columns.
        etf2_df (pandas.DataFrame): DataFrame of the second ETF's holdings with 'Ticker' and 'Weight' columns.

    Returns:
        float: Cosine similarity between the two ETFs' holdings.
    """
    df = pd.merge(etf1_df, etf2_df, on='Ticker', how='outer', suffixes=('_etf1', '_etf2')).fillna(0)
    etf1_weights = df['Weight_etf1']
    etf2_weights = df['Weight_etf2']
    return 1.0 - scipy.spatial.distance.cosine(etf1_weights, etf2_weights)

def get_top_10_by_cosine(target_etf_symbol: str) -> pd.DataFrame:
    """
    Finds the top 10 ETFs most similar to the target ETF based on cosine similarity of holdings weights.

    Args:
        target_etf_symbol (str): The ticker symbol of the target ETF.

    Returns:
        pandas.DataFrame: DataFrame with columns ['ETF Symbol', 'Cosine Similarity'] for the top 10 similar ETFs.
    """
    # get list of all ETF tickers in the database
    all_etf_symbols = get_all_etf_symbols()

    # remove the target ETF symbol to avoid comparing it to itself
    all_etf_symbols.remove(target_etf_symbol)

    target_etf_df = get_etf_df(target_etf_symbol)

    # create a dictionary of 'ETF Symbol' to 'Cosine Similarity' pairs
    similarity_scores = {}
    for etf_symbol in all_etf_symbols:
      compare_etf_df = get_etf_df(etf_symbol)
      similarity = cosine_similarity(target_etf_df, compare_etf_df)
      similarity_scores[etf_symbol] = similarity

    similarity_scores_df = pd.DataFrame(list(similarity_scores.items()), columns=['ETF Symbol', 'Cosine Similarity'])
    similarity_scores_df = similarity_scores_df.sort_values(by='Cosine Similarity', ascending=False).head(10)
    return similarity_scores_df

def top_10_graph(df: pd.DataFrame, target_etf_symbol: str):
    """
    Plots a bar chart for the top 10 similarity scores of ETFs.

    Args:
        df (pandas.DataFrame): DataFrame containing the top 10 ETFs and their similarity scores. The first column should be ETF symbols, and the second column should be the similarity metric.
        target_etf_symbol (str): The ticker symbol of the target ETF (used in the plot title).

    Returns:
        None: Displays the plot.
    """
    plt.figure(figsize=(10, 6))

    col1, col2 = df.columns
    colors = sns.color_palette("pastel", len(df))
    plt.bar(df[col1], df[col2], color=colors)

    plt.title(f'{col2} for {target_etf_symbol}')
    plt.xlabel(col1)
    plt.ylabel(col2)

    plt.show()