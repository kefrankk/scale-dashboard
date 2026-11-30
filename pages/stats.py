

import dash
import numpy as np
from dash import html, dcc, callback, Input, Output
import plotly.express as px
from src.loaders import load_positions, load_positions_filtered
import src
import plotly.graph_objects as go
from astropy.cosmology import FlatLambdaCDM


dash.register_page(__name__, name="Statistics", order=5)

df = load_positions()

FONT_SIZE = 12

# Lista ordenada de todos os clusters únicos disponíveis no DataFrame
clusters_list = src.loaders.load_cluster_list()


layout = html.Div([

    html.Div([
        
        html.Div(
            [
                html.H2(
                    "Statistics",
                    className = 'page-title'
                ),

                html.P(
                    'Visualize the statistics from the database.',
                    className = 'section-description'
                )
            ], className = 'section-header'
        ),

        html.Div(
            [
                html.H3("Select a single cluster or all clusters.",
                        className = 'section-title'),

                dcc.RadioItems(
                    id='cluster-mode',
                    options=[
                        {'label': 'All Clusters', 'value': 'all'},
                        {'label': 'Single Cluster', 'value': 'single'}
                    ],
                    value='all',
                    labelStyle={'display': 'inline-block'}
                ),

                html.Div(
                    dcc.Dropdown(
                        id="dropdown-cluster",
                        options=[{"label": c, "value": c} for c in clusters_list],
                        placeholder="Select one cluster...",
                        value=clusters_list[0],
                        multi=False
                    ),   
                    id='dropdown-cluster-div',
                    style={'display': 'none'}                    
                ),

            ], className = 'section-content'
        ),

        html.Div(
        [
            dcc.Graph(
                id="graph-mstel-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-Lha-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-sfr-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-z-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-niiha-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-oiiihb-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-siiha-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-abundance-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-abundance-marino-n2-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),

            dcc.Graph(
                id="graph-abundance-curti-o3n2-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),            

            dcc.Graph(
                id="graph-abundance-curti-n2-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),       

            dcc.Graph(
                id="graph-abundance-pp-o3n2-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),               

            dcc.Graph(
                id="graph-abundance-pp-n2-hist",
                mathjax=True,
                style={"width": "480px", "height": "480px"}
            ),          
        ],
        style={
            "display": "flex",
            "gap": "20px",
            "flexWrap": "wrap",
            "alignItems": "flex-start",
            "marginTop": "20px"
        }
        )
    ]
    )

])

@callback(
    Output('dropdown-cluster-div', 'style'),
    Input('cluster-mode', 'value')
)
def show_dropdown(mode):
     
    if mode == "single":
        return {
            "display": "block",
            "width": "600px",
            "marginTop": "10px"
        }
 
    return {"display": "none"}


@callback(
    Output('graph-mstel-hist', 'figure'),
    Output('graph-z-hist', 'figure'),
    Output('graph-sfr-hist', 'figure'),
    Output('graph-Lha-hist', 'figure'),
    Output('graph-niiha-hist', 'figure'),
    Output('graph-oiiihb-hist', 'figure'),
    Output('graph-siiha-hist', 'figure'),
    Output('graph-abundance-hist', 'figure'),
    Output('graph-abundance-marino-n2-hist', 'figure'),
    Output('graph-abundance-curti-o3n2-hist', 'figure'),
    Output('graph-abundance-curti-n2-hist', 'figure'),
    Output('graph-abundance-pp-o3n2-hist', 'figure'),
    Output('graph-abundance-pp-n2-hist', 'figure'),
    Input('cluster-mode', 'value'),
    Input('dropdown-cluster', 'value')
)
def update_histograms(mode, selected_cluster):

    if mode == "single":
        df2 = load_positions_filtered(selected_cluster)
    else:
        df2 = load_positions()

    fig1 = px.histogram(df2, x="taylor_mass", nbins=100)
    fig2 = px.histogram(df2, x="ha_luminosity_log", nbins=30)
    fig3 = px.histogram(df2, x="redshift", nbins=50)
    fig4 = px.histogram(df2, x="N2", nbins=30)
    fig5 = px.histogram(df2, x="oiiihb", nbins=30)    
    fig6 = px.histogram(df2, x="siiha", nbins=30)    
    fig7 = px.histogram(df2, x="marino13_o3n2", nbins=30)
    fig8 = px.histogram(df2, x="sfr", nbins=30)
    fig9 = px.histogram(df2, x="marino13_n2", nbins=30)
    fig10 = px.histogram(df2, x="curti20_o3n2", nbins=50)
    fig11 = px.histogram(df2, x="curti20_n2", nbins=30)
    fig12 = px.histogram(df2, x="pp04", nbins=50)
    fig13 = px.histogram(df2, x="pp04_n2", nbins=30)


    fig1.update_xaxes(range=[6.5, 12.0], title="log M⋆ [M☉]")
    fig2.update_xaxes(range=[36, 42], title="log L(Hα) [erg/s]")
    fig3.update_xaxes(title="Redshift")
    fig4.update_xaxes(range=[-1, 1.5], title="[N II]/Hα")
    fig5.update_xaxes(range=[-1, 6], title="[O III]/Hβ")
    fig6.update_xaxes(range=[-1, 1.5], title="[S II]/Hα")
    fig7.update_xaxes(range=[6.5, 9.5], title="12 + log (O/H) - Marino+13 - O3N2")
    fig8.update_xaxes(range=[0, 0.6], title="SFR [M⋆/yr]")
    fig9.update_xaxes(range=[6.5, 9.5], title="12 + log (O/H) - Marino+13 - N2")
    fig10.update_xaxes(range=[6.5, 9.5], title="12 + log (O/H) - Curti+20 - O3N2")
    fig11.update_xaxes(range=[6.5, 9.5], title="12 + log (O/H) - Curti+20 - N2")
    fig12.update_xaxes(range=[6.5, 9.5], title="12 + log (O/H) - Pettini & Pagel 2004 - O3N2")
    fig13.update_xaxes(range=[6.5, 9.5], title="12 + log (O/H) - Pettini & Pagel 2004 - N2")

    fig1.update_traces(marker_color="lightgray")
    fig2.update_traces(marker_color="lightgray")
    fig3.update_traces(marker_color="lightgray")
    fig4.update_traces(marker_color="lightgray")
    fig5.update_traces(marker_color="lightgray")
    fig6.update_traces(marker_color="lightgray")
    fig7.update_traces(marker_color="lightgray")
    fig8.update_traces(marker_color="lightgray")
    fig9.update_traces(marker_color="lightgray")
    fig10.update_traces(marker_color="lightgray")
    fig11.update_traces(marker_color="lightgray")
    fig12.update_traces(marker_color="lightgray")
    fig13.update_traces(marker_color="lightgray")

    fig1 = src.utils.style_figure(fig1)
    fig2 = src.utils.style_figure(fig2)
    fig3 = src.utils.style_figure(fig3)
    fig4 = src.utils.style_figure(fig4)
    fig5 = src.utils.style_figure(fig5)
    fig6 = src.utils.style_figure(fig6)
    fig7 = src.utils.style_figure(fig7)
    fig8 = src.utils.style_figure(fig8)
    fig9 = src.utils.style_figure(fig9)
    fig10 = src.utils.style_figure(fig10)
    fig11 = src.utils.style_figure(fig11)
    fig12 = src.utils.style_figure(fig12)
    fig13 = src.utils.style_figure(fig13)

    return  fig1, fig3, fig8, fig2, fig4, fig5, fig6, fig7, fig9, fig10, fig11, fig12, fig13