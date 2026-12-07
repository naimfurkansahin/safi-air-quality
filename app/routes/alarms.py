from flask import Blueprint, render_template

alarms_bp = Blueprint("alarms", __name__, url_prefix="/alarms")


@alarms_bp.route("/")
def alarms():
    return render_template("alarms.html", alarms=[], message="Alarm verileri uygulanma aşamasında.")
