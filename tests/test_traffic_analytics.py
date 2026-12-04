import json
import re
from datetime import datetime

from app import app, db, seed_missing_services
from models.interaction import TrafficStat
from services.traffic_service import classify_traffic_source


HUMAN_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36"


def test_csp_includes_yandex_metrika_domains(monkeypatch):
    monkeypatch.setitem(app.config, "TESTING", True)
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    csp = resp.headers.get("Content-Security-Policy", "")
    assert "https://mc.yandex.ru" in csp
    assert "https://mc.yandex.com" in csp
    assert "wss://mc.yandex.ru" in csp
    assert "object-src 'none'" in csp


def test_base_template_exposes_yandex_metrika_config(monkeypatch):
    monkeypatch.setitem(app.config, "TESTING", True)
    client = app.test_client()
    resp = client.get("/")
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    match = re.search(
        r'<script type="application/json" id="analytics-config">\s*(\{.*?\})\s*</script>',
        html,
        flags=re.DOTALL,
    )
    assert match is not None
    cfg = json.loads(match.group(1))
    assert "yandexMetrikaId" in cfg


def test_classify_traffic_source_rules():
    assert classify_traffic_source("https://www.google.com/search?q=trendoai", "", "trendoai.uz") == "google"
    assert classify_traffic_source("https://yandex.uz/search/?text=seo", "", "trendoai.uz") == "yandex"
    assert classify_traffic_source("https://ya.ru/", "", "trendoai.uz") == "yandex"
    assert classify_traffic_source("https://chatgpt.com/", "", "trendoai.uz") == "ai_search"
    assert classify_traffic_source("https://www.perplexity.ai/", "", "trendoai.uz") == "ai_search"
    assert classify_traffic_source("https://gemini.google.com/app", "", "trendoai.uz") == "ai_search"
    assert classify_traffic_source("https://t.me/trendoai", "", "trendoai.uz") == "telegram"
    assert classify_traffic_source("https://l.instagram.com/?u=https://trendoai.uz", "", "trendoai.uz") == "instagram_fb"
    assert classify_traffic_source("", "", "trendoai.uz") == "direct"
    assert classify_traffic_source("https://trendoai.uz/blog", "", "trendoai.uz") is None
    assert classify_traffic_source("http://localhost:5000/", "", "localhost:5000") is None


def test_public_visits_record_google_yandex_and_ignore_bots_and_internal(monkeypatch):
    monkeypatch.setitem(app.config, "TESTING", True)
    with app.app_context():
        db.create_all()
        seed_missing_services()

    today = datetime.now().date()
    test_paths = ["/", "/services/seo-geo-optimizatsiya"]

    def _cleanup():
        with app.app_context():
            TrafficStat.query.filter(
                TrafficStat.day == today,
                TrafficStat.path.in_(test_paths),
            ).delete(synchronize_session=False)
            db.session.commit()

    _cleanup()
    client = app.test_client()
    try:
        # 1. Human visitor from Google to /services/seo-geo-optimizatsiya
        r1 = client.get(
            "/services/seo-geo-optimizatsiya",
            headers={"User-Agent": HUMAN_UA, "Referer": "https://www.google.com/search?q=seo"},
        )
        assert r1.status_code == 200

        # 2. Human visitor from Yandex to /
        r2 = client.get(
            "/",
            headers={"User-Agent": HUMAN_UA, "Referer": "https://yandex.uz/search/?text=trendoai"},
        )
        assert r2.status_code == 200

        # 3. Search crawler should NOT be counted
        r3 = client.get(
            "/services/seo-geo-optimizatsiya",
            headers={
                "User-Agent": "Mozilla/5.0 (compatible; YandexBot/3.0; +http://yandex.com/bots)",
                "Referer": "https://yandex.uz/",
            },
        )
        assert r3.status_code == 200

        # 4. Internal navigation should NOT be counted
        r4 = client.get(
            "/",
            headers={"User-Agent": HUMAN_UA, "Referer": "https://trendoai.uz/services/seo-geo-optimizatsiya"},
        )
        assert r4.status_code == 200

        with app.app_context():
            google_row = TrafficStat.query.filter_by(
                day=today, source="google", path="/services/seo-geo-optimizatsiya"
            ).first()
            yandex_row = TrafficStat.query.filter_by(
                day=today, source="yandex", path="/"
            ).first()
            assert google_row is not None and google_row.visits == 1
            assert yandex_row is not None and yandex_row.visits == 1

        # 5. Admin dashboard displays the recorded traffic stats
        with client.session_transaction() as sess:
            sess["logged_in"] = True
            sess["username"] = "admin"

        dash = client.get("/admin/dashboard")
        assert dash.status_code == 200
        dash_html = dash.get_data(as_text=True)
        assert "Google, Yandex va AI-Qidiruv Trafiki" in dash_html
        assert "/services/seo-geo-optimizatsiya" in dash_html
    finally:
        _cleanup()
