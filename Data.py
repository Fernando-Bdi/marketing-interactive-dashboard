import pandas as pd
from Mongo_DB import Mongo_DB

class Data:

    def __init__(self):
        self._df= None
        self._df_Mongo= None

    @property
    def df(self):
        return self._df

    @df.setter
    def df(self, filepath: str):
        assert isinstance(filepath, str), "The filepath must be a string"
        self._df= self.wrangle(filepath)

    @property
    def df_Mongo(self):
        return self._df_Mongo
    
    @df_Mongo.setter
    def df_Mongo(self, collection):
        assert isinstance(collection, str), "Collection name must be given and of type string"
        My_Database= Mongo_DB()
        My_Database.db = "Marketing_DB"
        My_Database.collection= collection
        self._df_Mongo= self.wrangle_mongo(My_Database.to_dataframe(None, None))

    def wrangle_mongo(self, df):
        #Filling the Na values with the mean
        df["Income"]= df["Income"].fillna(df["Income"].mean().round())
        
        #Converting date based columns to datetime type
        df["Dt_Customer"]= pd.to_datetime(df["Dt_Customer"], format="%d-%m-%Y", errors= "coerce")
    
        #Creating new columns based on datetime columns
        df["Age"] = 2025 - df["Year_Birth"]
        df["Customer_For"] = (pd.Timestamp.today() - df["Dt_Customer"]).dt.days
    
        df["Total_Spending"] = (
            df["MntWines"] +
            df["MntFruits"] +
            df["MntMeatProducts"] +
            df["MntFishProducts"] +
            df["MntSweetProducts"] +
            df["MntGoldProds"]
        )
        df["Total_Purchases"] = (
            df["NumDealsPurchases"] +
            df["NumWebPurchases"] +
            df["NumCatalogPurchases"] +
            df["NumStorePurchases"]
        )
    
        df["children"]= df["Kidhome"]+df["Teenhome"]
        #Dropping columns
        df= df.drop(columns= ["Z_CostContact", "Z_Revenue", "Kidhome", "Teenhome", "_id"])
    
        return df
    
    def wrangle(self, filepath):
        df= pd.read_csv(filepath)
        
        columns= df.columns.str.split(r"\t", expand=False)
        new_cols= []
        for i in columns:
            for j in i:
                new_cols.append(j)
    
        df= df.iloc[:,0].str.split(r"\t", expand=True)
        df.columns= new_cols
    
        #Converting nnumber based columns to int64 type that can accept NaN
        cols_to_convert = [
         'ID','Income', 'Year_Birth', 'Kidhome','Teenhome','Recency','MntWines','MntFruits',
         'MntMeatProducts','MntFishProducts','MntSweetProducts','MntGoldProds',
         'NumDealsPurchases','NumWebPurchases','NumCatalogPurchases','NumStorePurchases',
         'NumWebVisitsMonth','AcceptedCmp3','AcceptedCmp4','AcceptedCmp5','AcceptedCmp1',
         'AcceptedCmp2','Complain','Z_CostContact','Z_Revenue','Response'
        ]
        
        # Secured conversion
        for col in cols_to_convert:
            df[col] = pd.to_numeric(df[col], errors="coerce")  # force conversion to float and gives NaN when there's no answer
            df[col] = df[col].astype("Int64")  # Integer type and accepts Nan
        
        #Filling the Na values with the mean
        df["Income"]= df["Income"].fillna(df["Income"].mean().round())
        
        #Converting date based columns to datetime type
        df["Dt_Customer"]= pd.to_datetime(df["Dt_Customer"], format="%d-%m-%Y", errors= "coerce")
    
        #Creating new columns based on datetime columns
        df["Age"] = 2025 - df["Year_Birth"]
        df["Customer_For"] = (pd.Timestamp.today() - df["Dt_Customer"]).dt.days
    
        df["Total_Spending"] = (
            df["MntWines"] +
            df["MntFruits"] +
            df["MntMeatProducts"] +
            df["MntFishProducts"] +
            df["MntSweetProducts"] +
            df["MntGoldProds"]
        )
        df["Total_Purchases"] = (
            df["NumDealsPurchases"] +
            df["NumWebPurchases"] +
            df["NumCatalogPurchases"] +
            df["NumStorePurchases"]
        )
    
        df["children"]= df["Kidhome"]+df["Teenhome"]
        #Dropping columns
        df= df.drop(columns= ["Z_CostContact", "Z_Revenue", "Kidhome", "Teenhome"])
    
        return df