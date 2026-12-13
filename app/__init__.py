from flask import Flask

from .config import Config


def create_app(config=None):
    app = Flask(__name__)
    app.config.from_object(Config)

    if config:
        app.config.update(config)

    from .routes.dashboard import dashboard_bp
    app.register_blueprint(dashboard_bp)

    from .routes.stations import stations_bp
    from .routes.measurements import measurements_bp
    from .routes.alarms import alarms_bp
    app.register_blueprint(stations_bp)
    app.register_blueprint(measurements_bp)
    app.register_blueprint(alarms_bp)

    from .routes.api import api_bp
    app.register_blueprint(api_bp)

    return app
