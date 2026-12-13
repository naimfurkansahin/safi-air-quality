from flask import Blueprint, render_template

alarms_bp = Blueprint("alarms", __name__, url_prefix="/alarms")


def alarms():
    return render_template("alarms.html", alarms=[], message="Alarm verileri uygulanma aşamasında.")


alarms_bp.add_url_rule("/", endpoint="alarms", view_func=alarms)
alarms_bp.add_url_rule("/", endpoint="index", view_func=alarms)
