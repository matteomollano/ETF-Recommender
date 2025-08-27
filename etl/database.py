from pymongo import MongoClient
from dotenv import load_dotenv
import os, json

def load_json(filepath: str) -> list[dict]:
    """
    Load a JSON file and return its contents as a list of dictionaries.

    Args:
        filepath (str): The path to the JSON file.

    Returns:
        list[dict]: The data loaded from the JSON file.
    """
    with open(filepath, "r") as file:
        data = json.load(file)
    return data

def get_mongo_client() -> MongoClient:
    """
    Create and return a MongoDB client using the connection string from environment variables.

    Returns:
        MongoClient: A client connected to the MongoDB instance.
    """
    load_dotenv()
    # Provide the mongodb atlas url to connect python to mongodb via pymongo
    connection_string = os.getenv('CONNECTION_STRING')

    # Preate a connection using MongoClient
    client = MongoClient(connection_string)
    
    return client

def add_ETF_Master():
    """
    Insert all ETF master information from the JSON file into the 'ETF_Master' collection
    in the 'ETF_Recommender' MongoDB database.
    
    Returns:
        None
    """
    client = get_mongo_client()
    
    # Database and Collection
    db_name = 'ETF_Recommender'
    collection_name = 'ETF_Master'

    # Access the database and collection
    db = client[db_name]
    master_collection = db[collection_name]

    # insert all ETF master info into master_collection
    etf_master = load_json("json/etf_master.json")
    master_collection.insert_many(etf_master)
    
def add_ETF_Holdings():
    """
    Insert all ETF holdings data from JSON files into the 'ETF_Holdings' collection
    in the 'ETF_Recommender' MongoDB database.
    
    Returns:
        None
    """
    client = get_mongo_client()
    
    # Database and Collection
    db_name = 'ETF_Recommender'
    collection_name = 'ETF_Holdings'
    
    # Access the database and collection
    db = client[db_name]
    holdings_collection = db[collection_name]
    
    # get all holdings data from json files
    ishares_etf_holdings = load_json("../json/ishares_holdings.json")
    invesco_etf_holdings = load_json("../json/invesco_holdings.json")
    ssga_etf_holdings = load_json("../json/ssga_holdings.json")
    
    # insert all etf holdings
    holdings_collection.insert_many(ishares_etf_holdings)
    holdings_collection.insert_many(invesco_etf_holdings)
    holdings_collection.insert_many(ssga_etf_holdings)
    

if __name__ == "__main__":
    # add_ETF_Master()
    # add_ETF_Holdings()
    pass