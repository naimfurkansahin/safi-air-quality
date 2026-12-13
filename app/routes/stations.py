from flask import Blueprint, render_template

stations_bp = Blueprint("stations", __name__, url_prefix="/stations")


def stations():
    return render_template("stations.html", stations=[], message="İstasyon verileri uygulanma aşamasında.")


stations_bp.add_url_rule("/", endpoint="stations", view_func=stations)
stations_bp.add_url_rule("/", endpoint="index", view_func=stations)
