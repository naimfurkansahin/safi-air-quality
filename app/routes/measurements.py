from flask import Blueprint, render_template

measurements_bp = Blueprint("measurements", __name__, url_prefix="/measurements")


@measurements_bp.route("/")
def measurements():
    return render_template("measurements.html", measurements=[], message="Ölçüm verileri uygulanma aşamasında.")
