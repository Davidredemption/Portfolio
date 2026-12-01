from flask import Flask

from routes.calculators import calculators
from routes.expressions import expressions
from routes.pages import pages
from routes.sorting import sorting
from routes.structures import structures


def register_routes(app: Flask) -> None:
    app.register_blueprint(pages)
    app.register_blueprint(calculators)
    app.register_blueprint(structures)
    app.register_blueprint(expressions)
    app.register_blueprint(sorting)
