import dash
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from sklearn.metrics import confusion_matrix
from dash import html, dcc, Output, Input, State
from Models import Model
from Data import Data

model = Model()
data1= Data()
data1.df= "c:/Users/USER/Videos/Science/datasets/Marketing/marketing_campaign.csv"
df= data1.df

app = dash.Dash(__name__)
app.layout = html.Div([
    html.H1(
        "Marketing Campaign Dashboard",
        style={
            "textAlign": "center",
            "color": "blue",
        }
    ),
    
    html.H2("1. Integer Features Graphs"),
    dcc.Dropdown(
        id="firstDrop",
        options=[{'label': col, 'value': col} for col in df.select_dtypes(['int64', 'float64']).columns],
        value="Recency"
    ),
    dcc.RadioItems(
        id='graph_type',
        options=[
            {'label': 'Histogram', 'value': 'histo'},
            {'label': 'Boxplot', 'value': 'boxplot'}
        ],
        value='histo',
        inline=False
    ),
    dcc.Graph(id="Int_Graph"),

    html.H2("2. Object types Features Graphs"),
    dcc.Dropdown(
        id="secondDrop",
        options=[{'label': col, 'value': col} for col in df.select_dtypes('object').columns],
        value="Marital_Status"
    ),
    dcc.Graph(id="Object_Graph"),
    
    html.H2("3. Feature vs Feature"),
    dcc.Dropdown(
        id="thirdDrop",
        options= [{'label': col, 'value': col} for col in df.drop(columns= "ID")],
        value="Recency"
    ),
    dcc.Dropdown(
        id="fourthDrop",
        options= [{'label': col, 'value': col} for col in df.drop(columns= "ID")],
        value="Response"
    ),
    dcc.Graph(id='featVSfeat'),

    html.H2("4. Retrieving data"),
    dcc.RadioItems(
        id='retrieve_type',
        options=[
            {'label': 'Mongo DB', 'value': 'mongo'},
            {'label': 'Filepath', 'value': 'filepath'}
        ],
        inline=False
    ),
    dcc.Input(id='path_txt', type='text'),
    html.Button("Retrieve Data", id='retrieve_btn', n_clicks=0),
    html.Div(id='retrieve_output'),
    
    html.H2("5. Train the model"),
    dcc.RadioItems(
        id="model_type",
        options=[
            {'label': 'Random Forest', 'value': 'rf'},
            {'label': 'XGBoost Model', 'value': 'xgb'},
            {'label': 'Both models', 'value': 'both'}
        ],
        inline=True
    ),
    html.Button("Train the model(s)", id='train_btn', n_clicks=0),
    html.Div(id='train_output'),
    
    html.H2("6. Confusion Matrix"),
    html.Button("Show Graph", id='show_confusion', n_clicks=0),
    dcc.Graph(id="confusion_graph"),
    
    html.H2("7. Gini/ Gain Feature importance"),
    html.Button("Show Graph", id='show_gini', n_clicks=0),
    dcc.Graph(id='gini_graph'),
    
])


@app.callback(
    Output('Int_Graph', 'figure'),
    Input('firstDrop', 'value'),
    Input('graph_type', 'value')
)
def update_graph(selected_column, graph):
    global df
    if graph == 'histo':
        fig = px.histogram(df, x=selected_column)
    else:
        fig = px.box(df, x=selected_column)
    fig.update_layout(title=f"Distribution of {selected_column}")
    return fig


@app.callback(
    Output('Object_Graph', 'figure'),
    Input('secondDrop', 'value')
)
def update_object_graph(selected_column):
    fig = px.bar(df, x=selected_column, color=selected_column)
    fig.update_layout(title=f"Count of {selected_column}")
    return fig

@app.callback(
    Output('featVSfeat', 'figure'),
    Input("thirdDrop", "value"),
    Input('fourthDrop', 'value')
)
def update_graph_VS(col1, col2):

    categorical_cols = ['Education', 'Marital_Status']
    binary_cols= ['Response', 'Complain', 'AcceptedCmp1', 'AcceptedCmp2', 'AcceptedCmp3', 'AcceptedCmp4', 'AcceptedCmp5']

    # 2 continuous variables: scatter plot
    if col1 not in categorical_cols and col2 not in categorical_cols:
        fig = px.scatter(
            df,
            x=col1,
            y=col2,
            color="Response" if "Response" not in [col1, col2] else None,
            trendline="ols",
            opacity=0.6
        )

    # Categorical + binary: barplot side-by-side
    elif col1 in categorical_cols and col2 in binary_cols:
        fig = px.histogram(
            df,
            x=col1,
            color=col2,
            barmode="group"
        )

    elif col2 in categorical_cols and col1 in binary_cols:
        fig = px.histogram(
            df,
            x=col2,
            color=col1,
            barmode="group"
        )

    # Categorical + continuous: boxplot
    else:
        if col1 in categorical_cols:
            fig = px.box(df, x=col1, y=col2, points="outliers")
        else:
            fig = px.box(df, x=col2, y=col1, points="outliers")

    fig.update_layout(title=f"{col2} VS {col1}")
    return fig

    
@app.callback(
    Output('retrieve_output', 'children'),
    Input('retrieve_btn', 'n_clicks'),
    State('path_txt', 'value'),
    State('retrieve_type', 'value')
)
def update_data(n_clicks, path, r_type):
    global model
    if n_clicks == 0:
        return dash.no_update

    if r_type == "filepath":
        if not path:
            return "Please provide a valid file path."
        model.data = path
    elif r_type == "mongo":
        model.data = False
    else:
        return "Select a valid data source."

    return "Data retrieved successfully."


@app.callback(
    Output('train_output', 'children'),
    Input('train_btn', 'n_clicks'),
    State('model_type', 'value')
)
def update_model(n_clicks, m_type):
    global model
    if n_clicks == 0:
        return dash.no_update

    if m_type == 'xgb':
        model.xgb= True
    elif m_type == 'rf':
        model.rf= True
    elif m_type == 'both':
        model.xgb= True
        model.rf= True

    return str(model.metrics())

def confusion_matrix_figure(cm, labels):
    fig = go.Figure(
        data=go.Heatmap(
            z=cm,
            x=labels,
            y=labels,
            text=cm,
            texttemplate="%{text}",
            colorscale="Blues",
            showscale=True
        )
    )

    fig.update_layout(
        title="Confusion Matrix",
        xaxis_title="Predicted label",
        yaxis_title="True label",
    )

    return fig
    
@app.callback(
    Output('confusion_graph', 'figure'),
    Input('show_confusion', 'n_clicks'),
    State('model_type', 'value')
)
def update_confusion(n_clicks, m_type):
    
    if n_clicks == 0:
        return dash.no_update
        
    global model
    cm= None
    X_train, X_test, y_train, y_test= model.split_data()
    labels = ["Negative", "Positive"]
    
    if m_type=='xgb':
        y_pred= model.xgb.predict(X_test)
        cm= confusion_matrix(y_test, y_pred)       
    elif m_type=='rf':
        y_pred= model.rf.predict(X_test)
        cm= confusion_matrix(y_test, y_pred)
    else:
        return dash.no_update
        
    return confusion_matrix_figure(cm, labels)

@app.callback(
    Output('gini_graph', 'figure'),
    Input('show_gini', 'n_clicks'),
    State('model_type', 'value')
)
def update_gini(n_clicks, m_type):

    if not n_clicks:
        return dash.no_update
        
    global model

    if m_type == 'xgb':
        feature_names = model.xgb.named_steps['columntransformer'].get_feature_names_out()
        importances = model.xgb.named_steps['xgbclassifier'].feature_importances_
        x_label = "Gain Importance"
    elif m_type == 'rf':
        feature_names = model.rf.named_steps['columntransformer'].get_feature_names_out()
        importances = model.rf.named_steps['randomforestclassifier'].feature_importances_
        x_label = "Gini Importance"
    else:
        return dash.no_update

    clean_feature_names = [
        name.replace('remainder__', '').replace('ohe__', '')
        for name in feature_names
    ]
    
    feat_imp_df = (
        pd.Series(importances, index=clean_feature_names)
        .sort_values()
        .reset_index()
    )
    feat_imp_df.columns = ["Feature", "Importance"]

    fig = px.bar(
        feat_imp_df,
        x="Importance",
        y="Feature",
        orientation="h",
        title="Model Feature Importances"
    )

    fig.update_layout(
        xaxis_title=x_label,
        yaxis_title="Feature",
        height=700
    )

    return fig       


def run_dash():
    app.run(jupyter_mode='external', debug=True, port=8051)
