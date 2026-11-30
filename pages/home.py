
import dash
import plotly.graph_objects as go
from dash import html, dcc, callback, Input, Output, State
from src import loaders, utils
import plotly.express as px

dash.register_page(__name__, path='/',  name="Home", order=0)

def create_stat(label, stat_id, description):

    return html.Div(
        [
            html.Div(label, className="stat-label"),
            html.Div(id = stat_id, className="stat-value"),
            html.Div(description, className="stat-description")
        ],
        className="stat-card"
    )

def create_module(icon, title, description, href):

    return html.A(
        [
            html.Div(icon, className="module-icon"),

            html.H3(
                title,
                className="module-title"
            ),

            html.P(
                description,
                className="module-description"
            ),

            html.Div(
                "Explore module →",
                className="module-link"
            )
        ],
        href=href,
        className="module-card"
    )



layout = html.Div(
    [
        html.Div(
            [

            html.Div(
                "SCALE PROJECT / DATA EXPLORER",
                className="breadcrumb"
            ),

            html.H1(
                "Galaxy Database",
                className="page-title"
            ),

            html.P(
                "Interactive platform for spectroscopic "
                "exploration of galaxies in clusters.",
                className="page-subtitle"
            ),

            ],
            className="page-header"
        ),  

        html.Hr(),

        # Statistics
        html.Div(
            [
                create_stat('Galaxy Clusters', 'n-clusters', 'Total number of clusters'),
                create_stat('Galaxies', 'n-galaxies', 'Total number of galaxies'),
                create_stat('Surveys', 'n-surveys', 'Total number of spectroscopic surveys'),
                create_stat('Starforming Galaxies', 'n-sf', 'Total number of starfoming galaxies'),
                create_stat('Active Galaxies', 'n-AGN', 'Total number of AGNs')
            ],
            className="stats-grid"
            
        )  ,

        # Module
        html.Div(
            [
            html.H2(
                'Explore the database', 
                className="section-title"
            ),

            html.P(
                'Select an analysis module to explore the properties of the galaxy sample', 
                className="section-description"
            ),

            html.Div(
                [
                    create_module(
                        "◎", 
                        "Sky Map", 
                        "Visualize the spatial distribution of galaxies filtered by cluster.", 
                        "/sky-map"
                        ),
                    create_module(
                        "⌁", 
                        "Spectral Explorer", 
                        "Inspect observed spectra and compare stellar population and gas emission models", 
                        "/spectra"
                        ),
                    create_module(
                        "◈", 
                        "BPT Diagrams", 
                        "Investigate the ionization mechanisms and emission-line properties of galaxies.", 
                        "/bpt"
                        ),
                    create_module(
                        "◉", 
                        "Chemical Abundance", 
                        "Explore gas-phase metallicity and its dependence on galaxy properties and environment.", 
                        "/abundance"
                        )
                ], className = 'modules-grid'
            )
        ]),

        # Footer
        html.Footer(
            "SCALE GALAXY DASHBOARD · SCIENTIFIC DATA EXPLORER",
            className="page-footer"
        )

    ]
)

@callback(
    Output("n-clusters", "children"),
    Output("n-galaxies", "children"),
    Output("n-surveys", "children"),
    Output("n-sf", "children"),
    Output("n-AGN", "children"),
)
def update_stats():
    df = loaders.load_positions()

    n_clusters = len(df["cluster"].unique())
    n_galaxies = len(df)
    n_surveys = len(df["survey"].unique())
    n_sf = len(df[df["sf_both"] == True])
    n_agn = len(df[df["sf_both"] == False])
    return n_clusters, n_galaxies, n_surveys, n_sf, n_agn

