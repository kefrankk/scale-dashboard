
from dash import html, dcc, page_container, Dash, callback, Input, Output


def create_sidebar():

    menu_items = [
        ("⌂", "Home", "/"),
        ("◎", "Sky Map", "/sky-map"),
        ("⌁", "Spectral Explorer", "/spectra"),
        ("◈", "BPT", "/bpt"),
        ("◉", "Abundance", "/abundance"),
        ("Σ", "Statistics", "/stats")
    ]

    return html.Aside(
        [

            # Brand
            html.Div(
                [
                    html.Div("✳", className="brand-icon"),

                    html.Div(
                        [
                            html.Div(
                                "SCALE",
                                className="brand-name"
                            ),
                            html.Div(
                                "GALAXY DATABASE",
                                className="brand-subtitle"
                            )
                        ]
                    )
                ],
                className="sidebar-brand"
            ),

            html.Div(
                "NAVIGATION",
                className="sidebar-section-label"
            ),

            # Navigation links
            html.Nav(
                [
                    dcc.Link(
                        [
                            html.Span(
                                icon,
                                className="nav-icon"
                            ),
                            html.Span(label)
                        ],
                        href=href,
                        id=f"nav-{label.lower().replace(' ', '-')}",
                        className="nav-link"
                    )
                    for icon, label, href in menu_items
                ]
            ),

            # Footer
            html.Div(
                [
                    html.Div("SCALE PROJECT"),
                    html.Div("SCIENTIFIC DATA EXPLORER")
                ],
                className="sidebar-footer"
            )

        ],
        className="sidebar"
    )


def create_layout():

    return html.Div(
        [
            dcc.Location(id="url", refresh=False),

            create_sidebar(),

            html.Main(
                page_container,
                className="main-content"
            )
        ],
        className="app-container"
    )


# Highlight active navigation item
@callback(
    [
        Output(
            f"nav-{name}",
            "className"
        )
        for name in [
            "home",
            "sky-map",
            "spectral-explorer",
            "bpt",
            "abundance"
        ]
    ],
    Input("url", "pathname")
)
def update_active_navigation(pathname):

    paths = [
        "/",
        "/sky-map",
        "/spectral-explorer",
        "/bpt",
        "/abundance"
    ]

    return [
        "nav-link active" if pathname == path
        else "nav-link"
        for path in paths
    ]
