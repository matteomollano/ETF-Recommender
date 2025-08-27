from utils.recommender_utils import get_all_etf_symbols, get_top_10_by_jaccard, get_top_10_by_cosine, top_10_graph

def main():
    print("Welcome to ETF Recommender!")
    all_etf_symbols = get_all_etf_symbols()
    print("Supported ETFs:")
    print(", ". join(all_etf_symbols) + "\n")

    target_etf = input("What ETF would you like to find similar options for? ").upper()
    while target_etf not in all_etf_symbols:
        target_etf = input("Invalid ETF ticker. Please try again with a supported ETF symbol: ").upper()
    print("\nCalculating similarity scores...")
    print("It may take a moment")
        
    top_10_jaccard = get_top_10_by_jaccard(target_etf_symbol=target_etf)
    top_10_cosine = get_top_10_by_cosine(target_etf_symbol=target_etf)
    
    print("\nTop 10 most similar by Jaccard:")
    print(top_10_jaccard)
    
    print("\nTop 10 most similar by Cosine:")
    print(top_10_cosine)
    
    top_10_graph(top_10_jaccard, target_etf_symbol=target_etf)
    top_10_graph(top_10_cosine, target_etf_symbol=target_etf)

if __name__ == "__main__":
    main()