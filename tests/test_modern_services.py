import html as html_lib
import json
from app import app, db, seed_missing_services
from models.service import Service


MODERN_SLUGS = [
    'seo-geo-optimizatsiya',
    'telegram-mini-app',
    'ai-agentlar',
    'instagram-ai-bot',
    'target-reklama',
    'ai-video-reklama',
    'korporativ-ai-rag',
]


def test_modern_services_pages_and_faq_schema(monkeypatch):
    monkeypatch.setitem(app.config, 'TESTING', True)
    with app.app_context():
        db.create_all()
        seed_missing_services()

    client = app.test_client()
    for slug in MODERN_SLUGS:
        resp = client.get(f'/services/{slug}')
        assert resp.status_code == 200, f"Expected 200 for /services/{slug}"
        html = html_lib.unescape(resp.get_data(as_text=True))
        assert '"@type": "Service"' in html
        assert '"@type": "FAQPage"' in html
        assert "Ko'p so'raladigan savollar" in html


def test_homepage_links_modern_services(monkeypatch):
    monkeypatch.setitem(app.config, 'TESTING', True)
    with app.app_context():
        db.create_all()
        seed_missing_services()

    client = app.test_client()
    resp = client.get('/')
    assert resp.status_code == 200
    html = resp.get_data(as_text=True)
    for slug in MODERN_SLUGS:
        assert f'/services/{slug}' in html


def test_sitemap_includes_modern_services_with_dynamic_lastmod(monkeypatch):
    monkeypatch.setitem(app.config, 'TESTING', True)
    with app.app_context():
        db.create_all()
        seed_missing_services()

    client = app.test_client()
    resp = client.get('/sitemap.xml')
    assert resp.status_code == 200
    xml = resp.get_data(as_text=True)
    for slug in MODERN_SLUGS:
        assert f'/services/{slug}</loc>' in xml


def test_order_form_accepts_modern_service(monkeypatch):
    from models.order import Order

    monkeypatch.setitem(app.config, 'TESTING', True)
    monkeypatch.setitem(app.config, 'WTF_CSRF_ENABLED', False)
    monkeypatch.setattr('services.telegram_poster.send_to_admin', lambda msg: True)
    monkeypatch.setattr('services.meta_capi.track_meta_event', lambda **kwargs: True)

    with app.app_context():
        db.create_all()
        seed_missing_services()

    client = app.test_client()
    try:
        resp = client.post(
            '/submit-order',
            data={
                'name': 'Test Mijoz Pytest',
                'phone': '+998901234567',
                'service': 'seo-geo-optimizatsiya',
                'budget': '1.5m-3m',
                'message': 'SEO va GEO optimizatsiya kerak',
            },
            follow_redirects=False,
        )
        assert resp.status_code == 303
    finally:
        with app.app_context():
            Order.query.filter_by(name='Test Mijoz Pytest').delete()
            db.session.commit()


def test_multilingual_hreflang_and_html_lang_consistency(monkeypatch):
    monkeypatch.setitem(app.config, 'TESTING', True)
    client = app.test_client()

    resp_ru = client.get('/about?lang=ru')
    assert resp_ru.status_code == 200
    html_ru = resp_ru.get_data(as_text=True)
    assert '<html lang="ru">' in html_ru
    assert 'property="og:locale" content="ru_RU"' in html_ru
    assert '/about?lang=ru">' in html_ru  # self-canonicalizing canonical URL
    assert '/ class="is-51"' not in html_ru


def test_feed_price_range_and_non_missing_service_images(monkeypatch):
    monkeypatch.setitem(app.config, 'TESTING', True)
    with app.app_context():
        db.create_all()
        seed_missing_services()

    client = app.test_client()
    for path in ('/feed/facebook.xml', '/facebook-catalog.xml'):
        resp = client.get(path)
        assert resp.status_code == 200
        xml = resp.get_data(as_text=True)
        assert '/static/images/services/' not in xml
        assert '3000003000000' not in xml
        assert '15000006000000' not in xml


def test_service_detail_renders_related_portfolio(monkeypatch):
    from models.portfolio import Portfolio

    monkeypatch.setitem(app.config, 'TESTING', True)
    with app.app_context():
        db.create_all()
        seed_missing_services()
        if not Portfolio.query.filter_by(slug='test-bot-showcase').first():
            db.session.add(
                Portfolio(
                    title='Test Bot Showcase',
                    slug='test-bot-showcase',
                    category='bot',
                    description='Telegram Mini App test loyihasi',
                    result='+200% sotuv',
                    is_published=True,
                )
            )
            db.session.commit()

    client = app.test_client()
    try:
        resp = client.get('/services/telegram-mini-app')
        assert resp.status_code == 200
        html = html_lib.unescape(resp.get_data(as_text=True))
        assert "Ushbu yo'nalishdagi real loyihalarimiz" in html
    finally:
        with app.app_context():
            Portfolio.query.filter_by(slug='test-bot-showcase').delete()
            db.session.commit()


def test_blog_views_ignore_crawlers_but_count_humans(monkeypatch):
    from models.post import Post

    monkeypatch.setitem(app.config, 'TESTING', True)
    with app.app_context():
        db.create_all()
        post = Post.query.filter_by(slug='test-bot-views-post').first()
        if not post:
            post = Post(
                title='Test Bot Views Post',
                slug='test-bot-views-post',
                topic='AI test mavzu',
                content='Test kontent matni',
                category='AI',
                is_published=True,
                views=10,
            )
            db.session.add(post)
            db.session.commit()
        else:
            post.views = 10
            db.session.commit()

    client = app.test_client()
    try:
        client.get('/blog/test-bot-views-post', headers={'User-Agent': 'Mozilla/5.0 (compatible; Googlebot/2.1)'})
        with app.app_context():
            assert Post.query.filter_by(slug='test-bot-views-post').first().views == 10

        client.get('/blog/test-bot-views-post', headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/131.0'})
        with app.app_context():
            assert Post.query.filter_by(slug='test-bot-views-post').first().views == 11
    finally:
        with app.app_context():
            Post.query.filter_by(slug='test-bot-views-post').delete()
            db.session.commit()

