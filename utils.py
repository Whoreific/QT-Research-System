import lzma # compressing data 
import dill as pickle # saving and loading python objects
import pandas as pd

def load_pickle(path):
    with lzma.open(path,"rb") as fp:
        file = pickle.load(fp)
    return file

def save_pickle(path,obj):
    with lzma.open(path,"wb") as fp:
        pickle.dump(obj,fp)

# Implementation of alpha unit start

class Alpha():

    def __init__(self, insts, dfs, start, end):
        self.insts = insts 
        self.dfs = dfs 
        self.start = start 
        self.end = end 

    def init_portfolio_settings(self, trade_range):
        portfolio_df = pd.DataFrame(index = trade_range)\
            .reset_index()\
            .rename(columns={"index" : "datetime" })
        portfolio_df.loc[:,"capital"] = 10000
        print(portfolio_df)

    def compute_meta_info(self,trade_range) :
        for inst in self.insts :
            df = pd.DataFrame(index = trade_range)
            print(df)
            print(inst)
            print(self.dfs[inst])
            #input("see")
            #for insts in self.insts :



    def run_simulation(self):
        print("Running Backtest")
        date_range = pd.date_range(start = self.start, end = self.end, freq = "D")
        self.compute_meta_info(trade_range = date_range)
        portfolio_df = self.init_portfolio_settings(trade_range = date_range)

        for i in portfolio_df.index :

            date = portfolio_df.loc[i,"datetime"]
            if i != 0 :
                #compute pnl
                pass

            alpha_Score = {}
            #compute alpha signals 

            #compute positions and other information



        

