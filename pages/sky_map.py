
import dash
from dash import html, dcc, callback, Input, Output
import plotly.express as px
from src.loaders import load_positions, load_positions_filtered
import src
import plotly.graph_objects as go
from astropy.cosmology import FlatLambdaCDM



dash.register_page(__name__, name="Sky Map", order=1)

df = load_positions()

FONT_SIZE = 12

# Lista ordenada de todos os clusters únicos disponíveis no DataFrame
clusters_list = sorted(df["cluster"].dropna().unique())

layout = html.Div([
    # =====================================================================
    # SECTION 1: VISÃO ESPECÍFICA (UM CLUSTER)
    # =====================================================================
    html.Div([
        
        html.Div(
            [
                html.H2(
                    "Sky Map",
                    className = 'page-title'
                ),

                html.P(
                    'Visualize the spatial distribution of galaxies filtered by cluster.',
                    className = 'section-description'
                )
            ], className = 'section-header'
        ),

        html.Div(
            [
                html.H3("Select a single Cluster:",
                        className = 'section-title'),

                dcc.Dropdown(
                    id="dropdown-cluster-specific",
                    options=[{"label": c, "value": c} for c in clusters_list],
                    placeholder="Select one cluster...",
                    value=clusters_list[0],
                    multi=False
                ),                
            ], className = 'section-content'
        ),

        html.Div(
        [
            dcc.Graph(
                id="graph-sky-map-specific",
                mathjax=True,
                style={"width": "650px", "height": "650px"}
            ),

            dcc.Graph(
                id="graph-sky-map-specific-abundance",
                mathjax=True,
                style={"width": "650px", "height": "650px"}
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
    ),

    html.Hr(),
    # =====================================================================
    # SECTION 3: VISÃO GERAL (MÚLTIPLOS CLUSTERS)
    # =====================================================================
    html.Div([
        html.H3("1. General View", style={"color": "#2a3f5f"}),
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

        # Gráfico que será atualizado pelo callback
        dcc.Graph(
            id="graph-sky-map",
            mathjax=True,
            style={"height": "75vh"}, 
        )    
    ], style={"marginBottom": "20px"}),

    # html.Hr(),

])



@callback(
    Output("graph-sky-map", "figure"),
    Input("dropdown-clusters", "value"),
)
def update_multi_cluster_map(clusters_selecionados):
    # Caso o usuário limpe todos os filtros, evita erro criando um DataFrame vazio
    if not clusters_selecionados:
        df_filtrado = df.iloc[0:0]
    else:
        df_filtrado = df[df["cluster"].isin(clusters_selecionados)]

    fig = px.scatter(
        df_filtrado,
        x="ra",
        y="dec",
        color="cluster",
        labels={
            "ra": "RA (deg)",
            "dec": "Dec (deg)",
            "cluster": "Cluster"
        }
    )

    # Inverte o eixo RA (padrão astronômico) e aplica seu estilo sans-serif
    fig.update_xaxes(autorange="reversed")

    fig = src.utils.style_figure(fig)

    return fig



@callback(
    Output("graph-sky-map-specific", "figure"),
    Input("dropdown-cluster-specific", "value")
)
def update_single_cluster_map(selected_cluster):

    if not selected_cluster:
        df2 = load_positions_filtered('clusters_list[0]')
    else:
        df2 = load_positions_filtered(selected_cluster)
        
    fig = px.scatter(
        df2,
        x="ra",
        y="dec",
        color="taylor_mass",
        color_continuous_scale=px.colors.sequential.Darkmint,
        labels={
            "ra": "RA (deg)",
            "dec": "Dec (deg)",
            "taylor_mass": "log Mstel [Msol]"
        }
    )
    # Formata a barra de cores lateral
    fig.update_coloraxes(
        colorbar=dict(
            title=dict(
                text="log Mstel [Msol]",
                font=dict(family="Helvetica, DejaVu Sans, Arial, sans-serif", size=FONT_SIZE),
                side="right"
            ),
            tickfont=dict(family="Helvetica, DejaVu Sans, Arial, sans-serif", size=FONT_SIZE),
            thickness=20,
            len=0.85,
            x=1.02
        )
    )

    print(len(df2))

    cosmo = FlatLambdaCDM(H0=70, Om0=0.3)

    R200 = df2["R200"].iloc[0]
    RA_CL = df2["RA_J2000"].iloc[0]
    DEC_CL = df2["DEC_J2000"].iloc[0]
    Z_CL = df2["z_spec"].iloc[0]

    ra_circle, dec_circle = src.utils.generate_r200_circle(
        ra_center=RA_CL,
        dec_center=DEC_CL,
        r200_mpc=R200,
        z=Z_CL
    )

    ra_circle5, dec_circle5 = src.utils.generate_r200_circle(
        ra_center=RA_CL,
        dec_center=DEC_CL,
        r200_mpc=5*R200,
        z=Z_CL
    )
    # Marcador do centro do cluster
    fig.add_trace(go.Scatter(
        x=[RA_CL],
        y=[DEC_CL],
        mode="markers",
        marker=dict(symbol="x", size=12, color="black", line=dict(width=2)),
        name="Cluster Center"
    ))

    # Círculos de 1 R200 e 5 R200
    radii_configs = [
        (1.0, "1 R200", "solid", "black"),
        (5.0, "5 R200", "dash", "dimgray"),
    ]

    fig.add_trace(go.Scatter(
            x=ra_circle,
            y=dec_circle,
            mode="lines",
            line=dict(color='black', width=2, dash='solid'),
            name='1 * R200'
    ))
    fig.add_trace(go.Scatter(
            x=ra_circle5,
            y=dec_circle5,
            mode="lines",
            line=dict(color='black', width=2, dash='dash'),
            name='5 * R200'
    ))

    # Mantém proporção 1:1 no céu, inverte RA e posiciona a legenda no canto esquerdo
    fig.update_yaxes(scaleanchor="x", scaleratio=1)
    fig.update_xaxes(autorange="reversed")
    fig.update_layout(
        title=f"Cluster: {selected_cluster} | RA = {RA_CL:.4f} | Dec = {DEC_CL:.4f} | z = {Z_CL:.4f} | R200 = {R200:.2f} Mpc | Total galaxies: {len(df2)}",
        legend=dict(
            x=0.02,
            y=0.98,
            bgcolor="rgba(255, 255, 255, 0.85)",
            bordercolor="black",
            borderwidth=1
        )
    )
    fig = src.utils.style_figure(fig)
    # Inverte o eixo RA (padrão astronômico) e aplica seu estilo sans-serif
    # fig.update_xaxes(autorange="reversed")
    # src.style.apply_scale_style(fig)
    return fig




@callback(
    Output("graph-sky-map-specific-abundance", "figure"),
    Input("dropdown-cluster-specific", "value")
)
def update_single_cluster_map_abundance(selected_cluster):

    if not selected_cluster:
        df2 = load_positions_filtered(clusters_list[0])
    else:
        df2 = load_positions_filtered(selected_cluster)
        
    fig = px.scatter(
        df2,
        x="ra",
        y="dec",
        color="marino13_o3n2",
        color_continuous_scale=px.colors.sequential.Magenta,
        labels={
            "ra": "RA (deg)",
            "dec": "Dec (deg)",
            "marino13_o3n2": "12 + log (O/H)"
        }
    )
    # Formata a barra de cores lateral
    fig.update_coloraxes(
        colorbar=dict(
            title=dict(
                text="12 + log (O/H) - Marino+13",
                font=dict(family="Helvetica, DejaVu Sans, Arial, sans-serif", size=FONT_SIZE),
                side="right"
            ),
            tickfont=dict(family="Helvetica, DejaVu Sans, Arial, sans-serif", size=FONT_SIZE),
            thickness=20,
            len=0.85,
            x=1.02
        )
    )

    print(len(df2))

    cosmo = FlatLambdaCDM(H0=70, Om0=0.3)

    R200 = df2["R200"].iloc[0]
    RA_CL = df2["RA_J2000"].iloc[0]
    DEC_CL = df2["DEC_J2000"].iloc[0]
    Z_CL = df2["z_spec"].iloc[0]

    ra_circle, dec_circle = src.utils.generate_r200_circle(
        ra_center=RA_CL,
        dec_center=DEC_CL,
        r200_mpc=R200,
        z=Z_CL
    )

    ra_circle5, dec_circle5 = src.utils.generate_r200_circle(
        ra_center=RA_CL,
        dec_center=DEC_CL,
        r200_mpc=5*R200,
        z=Z_CL
    )
    # Marcador do centro do cluster
    fig.add_trace(go.Scatter(
        x=[RA_CL],
        y=[DEC_CL],
        mode="markers",
        marker=dict(symbol="x", size=12, color="black", line=dict(width=2)),
        name="Cluster Center"
    ))

    # Círculos de 1 R200 e 5 R200
    radii_configs = [
        (1.0, "1 R200", "solid", "black"),
        (5.0, "5 R200", "dash", "dimgray"),
    ]

    fig.add_trace(go.Scatter(
            x=ra_circle,
            y=dec_circle,
            mode="lines",
            line=dict(color='black', width=2, dash='solid'),
            name='1 * R200'
    ))
    fig.add_trace(go.Scatter(
            x=ra_circle5,
            y=dec_circle5,
            mode="lines",
            line=dict(color='black', width=2, dash='dash'),
            name='5 * R200'
    ))

    # Mantém proporção 1:1 no céu, inverte RA e posiciona a legenda no canto esquerdo
    fig.update_yaxes(scaleanchor="x", scaleratio=1)
    fig.update_xaxes(autorange="reversed")
    fig.update_layout(
        title=f"Cluster: {selected_cluster} | RA = {RA_CL:.4f} | Dec = {DEC_CL:.4f} | z = {Z_CL:.4f} | R200 = {R200:.2f} Mpc | Total galaxies: {len(df2)}",
        legend=dict(
            x=0.02,
            y=0.98,
            bgcolor="rgba(255, 255, 255, 0.85)",
            bordercolor="black",
            borderwidth=1
        )
    )

    fig = src.utils.style_figure(fig)

    # Inverte o eixo RA (padrão astronômico) e aplica seu estilo sans-serif
    # fig.update_xaxes(autorange="reversed")
    # src.style.apply_scale_style(fig)
    return fig