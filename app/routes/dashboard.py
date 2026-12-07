from flask import Blueprint, render_template

from app.db import get_db_status

dashboard_bp = Blueprint("dashboard", __name__)


@dashboard_bp.route("/")
def dashboard():
    return render_template(
        "dashboard.html",
        db_status=get_db_status(),
        data_source="Veri kaynağı henüz bağlanmadı",
    )
