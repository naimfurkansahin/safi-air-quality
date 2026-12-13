from flask import Blueprint, render_template

measurements_bp = Blueprint("measurements", __name__, url_prefix="/measurements")


def measurements():
    return render_template("measurements.html", measurements=[], message="Ölçüm verileri uygulanma aşamasında.")


measurements_bp.add_url_rule("/", endpoint="measurements", view_func=measurements)
measurements_bp.add_url_rule("/", endpoint="index", view_func=measurements)
