from flask import Blueprint, render_template

stations_bp = Blueprint("stations", __name__, url_prefix="/stations")


@stations_bp.route("/")
def stations():
    return render_template("stations.html", stations=[], message="İstasyon verileri uygulanma aşamasında.")
