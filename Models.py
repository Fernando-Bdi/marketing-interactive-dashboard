import pandas as pd
from xgboost import XGBClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import make_pipeline
from category_encoders import OneHotEncoder
from sklearn.model_selection import train_test_split
from Mongo_DB import Mongo_DB
from Data import Data

class Model:

    def __init__(self):
        self._rf= None #Random Forest model
        self._xgb= None #XGBoost classifier model
        self._data= None #For the data

    @property
    def data(self):
        return self._data
    @data.setter
    def data(self, filepath: None):
        Data1= Data()
        if isinstance(filepath, str):
            Data1= Data()
            Data1.df= filepath
            self._data= Data1.df
            
        else:
            try:
                Data1.df_Mongo= "Customers"
            except Exception as e:
                print(f"[Error] Mongo fetch failed: {e}")
            else:  
                self._data= Data1.df_Mongo

    def split_data(self):
        
        col_to_drop= ["Response", "ID", "Year_Birth", "Dt_Customer", "MntWines", 
                  "MntFruits", "MntMeatProducts", "MntFishProducts", "MntSweetProducts", 
                  "MntGoldProds", "NumDealsPurchases", 
                  "NumWebPurchases", "NumCatalogPurchases", "NumStorePurchases"]
        X= self._data.drop(columns= col_to_drop)
        y= self._data["Response"]
    
        X_train, X_test, y_train, y_test= train_test_split(X, y, test_size=0.3, random_state=42)
    
        return X_train, X_test, y_train, y_test
    
    @property
    def rf(self):
        return self._rf
    @rf.setter
    def rf(self, setter= True):
        X_train, X_test, y_train, y_test= self.split_data()

        categorical_cols = ['Education', 'Marital_Status']
        
        # --- Preprocessing ---
        preprocessor = ColumnTransformer(
            [('ohe', OneHotEncoder(handle_unknown='ignore'), categorical_cols)],
            remainder='passthrough'
        )
        
        # --- Model ---
        rf_model = make_pipeline(
            preprocessor,
            RandomForestClassifier(
                n_estimators=200,
                max_depth=20,
                class_weight="balanced",
                random_state=42
            )
        )
        
        rf_model.fit(X_train, y_train)
    
        self._rf= rf_model

    @property
    def xgb(self):
        return self._xgb
    @xgb.setter
    def xgb(self, setter= True):
        X_train, X_test, y_train, y_test= self.split_data()
    
        categorical_cols = ['Education', 'Marital_Status']

        # --- Preprocessing ---
        preprocessor = ColumnTransformer(
            [('ohe', OneHotEncoder(handle_unknown='ignore'), categorical_cols)],
            remainder='passthrough'
        )

        # --- Model ---
        ratio = len(y_train[y_train == 0]) / len(y_train[y_train == 1]) #Ratio of negative response to positive one
        
        xgb_model = make_pipeline(
            preprocessor,
            XGBClassifier(
                n_estimators=400,
                learning_rate=0.03,
                max_depth=3,
                scale_pos_weight=ratio,
                reg_alpha=0.0,
                reg_lambda=1.0,
                random_state=42,
                n_jobs=-1
            )
        )
        
        xgb_model.fit(X_train, y_train)
        
        self._xgb= xgb_model

    def metrics(self):
        X_train, X_test, y_train, y_test= self.split_data()
        xgb_accuracy= self._xgb.score(X_test, y_test) if self._xgb is not None else None
        rf_accuracy= self._rf.score(X_test, y_test) if self._rf is not None else None
        
        if xgb_accuracy is not None and rf_accuracy is not None:
            return f" Random Forest accuracy on data: {rf_accuracy} | XGBoost model accuracy on data: {xgb_accuracy}"
        elif xgb_accuracy is None and rf_accuracy is not None:
            return f" Random Forest accuracy on data: {rf_accuracy}"
        elif xgb_accuracy is not None and rf_accuracy is None:
            return f" XGBoost model accuracy on data: {xgb_accuracy}"
        else:
            return None