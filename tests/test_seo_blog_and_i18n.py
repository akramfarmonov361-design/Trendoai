import json
import os
from app import app, db, seed_missing_services
from config import CRON_SECRET
from services import ai_service


def test_parse_json_response_handles_triple_backtick_fences():
    raw_fenced = '```json\n{"title": "Test", "content": "Salom", "keywords": "ai"}\n```'
    parsed = ai_service._parse_json_response(raw_fenced)
    assert parsed is not None
    assert parsed["title"] == "Test"

    plain_fenced = '```\n{"title": "Test2", "content": "Matn"}\n```'
    parsed2 = ai_service._parse_json_response(plain_fenced)
    assert parsed2 is not None
    assert parsed2["title"] == "Test2"


def test_generate_post_for_seo_falls_back_from_grounding_and_links_service(monkeypatch):
    calls = []

    def fake_generate_text(prompt, system_instruction=None, history=None, use_grounding=False, parse_json=False):
        calls.append(use_grounding)
        if use_grounding:
            return None
        return {
            "text": '```json\n{"title": "SEO va GEO qo\'llanma", "keywords": "seo, geo", "content": "# SEO va GEO\\n\\nBatafsil ma\'lumot."}\n```',
            "response": None,
            "grounded": False,
        }

    monkeypatch.setattr(ai_service, "generate_text", fake_generate_text)
    result = ai_service.generate_post_for_seo("SEO va GEO optimizatsiya")
    assert calls == [True, False]
    assert result is not None
    assert "/services/seo-geo-optimizatsiya" in result["content"]
    assert "https://trendoai.uz/order" in result["content"]


def test_cron_generate_sync_returns_error_detail_on_failure(monkeypatch):
    monkeypatch.setitem(app.config, "TESTING", True)
    import scheduler

    monkeypatch.setattr(scheduler, "generate_and_publish_post", lambda topic=None, category=None: False)
    ai_service._set_last_ai_error("429 RESOURCE_EXHAUSTED test detail")

    client = app.test_client()
    resp = client.post(
        "/api/cron/generate?sync=1",
        headers={"X-Cron-Secret": CRON_SECRET},
    )
    assert resp.status_code == 500
    payload = resp.get_json()
    assert payload["success"] is False
    assert "429 RESOURCE_EXHAUSTED test detail" in payload["detail"]


def test_translations_json_valid_and_ru_en_modern_services_render(monkeypatch):
    for lang in ("uz", "ru", "en"):
        path = os.path.join("translations_data", f"{lang}.json")
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        assert "ms_seo_geo_title" in data
        assert "ms_tma_title" in data

    monkeypatch.setitem(app.config, "TESTING", True)
    with app.app_context():
        db.create_all()
        seed_missing_services()

    client = app.test_client()
    resp_ru = client.get("/?lang=ru")
    assert resp_ru.status_code == 200
    html_ru = resp_ru.get_data(as_text=True)
    assert "Услуги ИИ, SEO и Автоматизации" in html_ru
    assert "SEO и GEO (ИИ-поиск) Оптимизация" in html_ru

    resp_en = client.get("/?lang=en")
    assert resp_en.status_code == 200
    html_en = resp_en.get_data(as_text=True)
    assert "AI, SEO &amp; Automation Services" in html_en or "AI, SEO & Automation Services" in html_en
    assert "SEO &amp; GEO (AI Search) Optimization" in html_en or "SEO & GEO (AI Search) Optimization" in html_en

    resp_detail_ru = client.get("/services/seo-geo-optimizatsiya?lang=ru")
    assert resp_detail_ru.status_code == 200
    assert "SEO и GEO (ИИ-поиск) Оптимизация" in resp_detail_ru.get_data(as_text=True)


def test_dynamic_gemini_api_key_discovery(monkeypatch):
    import config
    from services import voice_service

    monkeypatch.setenv("GEMINI_API_KEY", "key_1")
    monkeypatch.setenv("GEMINI_API_KEY2", "key_2")
    monkeypatch.setenv("GEMINI_API_KEY4", "key_4")
    monkeypatch.setenv("GEMINI_API_KEY10", "key_10")
    monkeypatch.setenv("GEMINI_API_KEYS", "key_list_a, key_2, key_list_b")

    keys = config.get_all_gemini_api_keys()
    assert keys == ["key_1", "key_2", "key_4", "key_10", "key_list_a", "key_list_b"]

    ai_keys = ai_service._candidate_api_keys()
    for expected in ("key_4", "key_10", "key_list_a", "key_list_b"):
        assert expected in ai_keys

    voice_keys = voice_service.get_gemini_api_key_candidates()
    for expected in ("key_4", "key_10", "key_list_a", "key_list_b"):
        assert expected in voice_keys


def test_infer_category_for_topic_and_resolve_service():
    import config
    import scheduler

    assert scheduler.infer_category_for_topic("API Xavfsizligi: JWT, OAuth2 va Rate Limiting") == "Texnik Yo'riqnomalar"
    assert scheduler.infer_category_for_topic("Telegram Mini App vs Oddiy Telegram Bot") == "Telegram Botlar"
    assert scheduler.infer_category_for_topic("Google va Yandex TOP-10 ga chiqish: 90 kunlik SEO reja") == "Web Saytlar"
    assert scheduler.infer_category_for_topic("Restoran va Kafelar uchun Telegram Menyu Bot ROI") == "Case Studies"
    assert scheduler.infer_category_for_topic("AmoCRM vs Bitrix24: CRM integratsiya") == "Avtomatlashtirish"

    for t_sample in scheduler.TOPICS:
        assert scheduler.infer_category_for_topic(t_sample) in config.CATEGORIES

    assert len(scheduler.TOPICS) >= 30
    dev_jargon = ("jwt", "pgvector", "celery", "ollama", "astro", "fastapi", "docker")
    topics_joined = " ".join(scheduler.TOPICS).lower()
    for term in dev_jargon:
        assert term not in topics_joined, f"Unexpected dev jargon '{term}' in business-focused TOPICS"

    assert ai_service.resolve_service_for_topic("SEO va GEO optimizatsiya")["slug"] == "seo-geo-optimizatsiya"
    assert ai_service.resolve_service_for_topic("Telegram Mini App yaratish")["slug"] == "telegram-mini-app"
    assert ai_service.resolve_service_for_topic("Instagram Direct bot")["slug"] == "instagram-ai-bot"
    assert ai_service.resolve_service_for_topic("Meta CAPI va Target reklama")["slug"] == "target-reklama"
    assert ai_service.resolve_service_for_topic("n8n AI agentlar")["slug"] == "ai-agentlar"


def test_blog_post_renders_contextual_service_cta_and_hides_prompt_for_guests(monkeypatch):
    from models.post import Post

    monkeypatch.setitem(app.config, "TESTING", True)
    slug = "test-contextual-service-cta-post"

    def _cleanup():
        with app.app_context():
            Post.query.filter_by(slug=slug).delete()
            db.session.commit()

    _cleanup()
    with app.app_context():
        db.create_all()
        db.session.add(
            Post(
                title="SEO va GEO orqali Google TOPga chiqish",
                slug=slug,
                topic="Google va Yandex TOP-10 ga chiqish: SEO reja",
                category="Web Saytlar",
                content="# SEO va GEO orqali Google TOPga chiqish\n\n## Birinchi bo'lim\nMatn.",
                image_prompt="Internal secret prompt for generator",
                is_published=True,
            )
        )
        db.session.commit()

    client = app.test_client()
    try:
        resp_guest = client.get(f"/blog/{slug}")
        assert resp_guest.status_code == 200
        html_guest = resp_guest.get_data(as_text=True)
        assert "/services/seo-geo-optimizatsiya" in html_guest
        assert "Tavsiya etilgan xizmat" in html_guest
        assert "Internal secret prompt for generator" not in html_guest
        # markdown_body strips duplicate leading '# Title' inside article-body
        assert html_guest.count("SEO va GEO orqali Google TOPga chiqish") >= 1
        assert "<h1>SEO va GEO orqali Google TOPga chiqish</h1>" in html_guest

        with client.session_transaction() as sess:
            sess["logged_in"] = True
            sess["username"] = "admin"

        resp_admin = client.get(f"/blog/{slug}")
        assert resp_admin.status_code == 200
        assert "Internal secret prompt for generator" in resp_admin.get_data(as_text=True)
    finally:
        _cleanup()
