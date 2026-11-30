
#/pages/bpt.py
import dash
from dash import html, dcc, callback, Input, Output
import plotly.express as px
from src.loaders import load_positions, load_positions_filtered
import src
import plotly.graph_objects as go



dash.register_page(__name__, name="BPT", order=3)

FONT_SIZE = 12

# Lista ordenada de todos os clusters únicos disponíveis no DataFrame
clusters_list = src.loaders.load_cluster_list()

layout = html.Div([
    #html.H1("Sky Map", style={"fontFamily": "Helvetica, DejaVu Sans, Arial, sans-serif"}),

    # =====================================================================
    # SECTION: VISÃO GERAL (MÚLTIPLOS CLUSTERS)
    # =====================================================================
    html.Div([
        html.H3("BPT Diagrams", style={"color": "#2a3f5f"}),
        html.Label(
            "Select the Clusters:",
            style={"fontWeight": "bold", "marginBottom": "5px", "display": "block"}
        ),
        dcc.Dropdown(
            id="dropdown-clusters",
            options=[{"label": c, "value": c} for c in clusters_list],
            # Inicia selecionando apenas os 3 primeiros clusters (para não poluir a tela)
            value=clusters_list[1:3],
            multi=True,  # Permite selecionar mais de um cluster
            placeholder="Select one or more clusters...",
            style={"width": "100%", "maxWidth": "600px"}
        ),

        html.Div(
        [
            dcc.Graph(
                id="graph-nii",
                mathjax=True,
                style={"width": "550px", "height": "550px"}
            ),

            dcc.Graph(
                id="graph-sii",
                mathjax=True,
                style={"width": "550px", "height": "550px"}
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
    ], style={"marginBottom": "20px"})
])




@callback(
    Output("graph-nii", "figure"),
    Input("dropdown-clusters", "value"),
)
def update_multi_nii(clusters_selecionados):
    # Caso o usuário limpe todos os filtros, evita erro criando um DataFrame vazio
    df = load_positions()

    if not clusters_selecionados:
        df_filtrado = df.iloc[0:0]
    else:
        df_filtrado = df[df["cluster"].isin(clusters_selecionados)]

    fig = src.utils.plot_bpt_nii_plotly(df_filtrado)
    fig = src.utils.style_figure(fig)

    # src.style.apply_scale_style(fig)
    fig.update_layout(showlegend=False)

    return fig

 
@callback(
    Output("graph-sii", "figure"),
    Input("dropdown-clusters", "value"),
)
def update_multi_sii(clusters_selecionados):
    # Caso o usuário limpe todos os filtros, evita erro criando um DataFrame vazio
    df = load_positions()

    if not clusters_selecionados:
        df_filtrado = df.iloc[0:0]
    else:
        df_filtrado = df[df["cluster"].isin(clusters_selecionados)]

    fig = src.utils.plot_bpt_sii_plotly(df_filtrado)
    fig = src.utils.style_figure(fig)


    # src.style.apply_scale_style(fig)
    fig.update_layout(showlegend=False)

    return fig

 
