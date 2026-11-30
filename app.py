

import dash
from dash import Dash, html, dcc
from src.layout import create_layout
import dash_bootstrap_components as dbc

app = Dash(
    __name__,
    use_pages=True,
    suppress_callback_exceptions=True,
    external_stylesheets=[dbc.themes.BOOTSTRAP]
)

app.title = "SCALE Galaxy Dashboard"

app.layout = create_layout()

server = app.server


if __name__ == "__main__":
    app.run(debug=True)