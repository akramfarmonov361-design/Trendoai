import csv
import io
import os
import pickle
import xml.etree.ElementTree as ET

import pytest

from app import create_app, migrate_portfolio_images
from extensions import db
from models.portfolio import Portfolio
from services.seed_portfolio import seed_desktop_portfolios
from services.view_models import portfolio_page


@pytest.fixture
def app():
    app = create_app()
    app.config.update({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def test_seed_desktop_portfolios_populates_live_urls_and_real_mp4_assets(app):
    created, _ = seed_desktop_portfolios(return_counts=True)
    assert created >= 25

    created_again, updated = seed_desktop_portfolios(return_counts=True)
    assert created_again == 0
    assert updated == created

    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    seeded_videos = 0
    for item in Portfolio.query.all():
        if item.video_url:
            assert item.video_url.startswith('/static/videos/')
            assert item.video_url.endswith('.mp4')
            abs_path = os.path.join(root_dir, item.video_url.lstrip('/').replace('/', os.sep))
            assert os.path.isfile(abs_path), f"Missing MP4 asset: {abs_path}"
            assert os.path.getsize(abs_path) > 100_000, f"MP4 looks too small: {abs_path}"
            seeded_videos += 1

    assert seeded_videos >= 30

    jongiyoh = Portfolio.query.filter(Portfolio.title.ilike('%JonGiyoh%')).first()
    assert jongiyoh is not None
    assert jongiyoh.demo_url == 'https://jongiyoh.uz'
    assert jongiyoh.video_url == '/static/videos/jongiyoh-demo.mp4'

    rusgo = Portfolio.query.filter(Portfolio.title.ilike('%RusGo%')).first()
    assert rusgo is not None
    assert rusgo.demo_url == 'https://rusgo.vercel.app'
    assert rusgo.video_url == '/static/videos/rusgo-demo.mp4'
    assert rusgo.image_url == '/static/img/portfolio/rusgo-ai.webp'

    sado = Portfolio.query.filter(Portfolio.title.ilike('%Sado AI%')).first()
    assert sado is not None
    assert sado.video_url == '/static/videos/sado-ai-demo.mp4'

    eko = Portfolio.query.filter(Portfolio.title.ilike('%EkoNazorat%')).first()
    assert eko is not None
    assert eko.video_url == '/static/videos/ekonazorat-demo.mp4'
    assert eko.image_url == '/static/img/portfolio/ekonazorat.webp'

    uzum = Portfolio.query.filter(Portfolio.title.ilike('%Uzum Tezkor%')).first()
    assert uzum is not None
    assert uzum.demo_url == 'https://t.me/Uzumtezkorishbot'
    assert uzum.video_url == '/static/videos/uzum-tezkor-demo.mp4'

    ismlar = Portfolio.query.filter(Portfolio.title.ilike('%Ismlar%')).first()
    assert ismlar is not None
    assert ismlar.video_url == '/static/videos/ismlar-manosi-ai-demo.mp4'
    assert ismlar.image_url == '/static/img/portfolio/ismlar-manosi-ai.webp'

    veo = Portfolio.query.filter(Portfolio.title.ilike('%Veo Video%')).first()
    assert veo is not None
    assert veo.video_url == '/static/videos/veo-video-generator-demo.mp4'

    speak = Portfolio.query.filter(Portfolio.title.ilike('%TrendoAI Speak%')).first()
    assert speak is not None
    assert speak.video_url == '/static/videos/trendospeak-demo.mp4'

    shifo = Portfolio.query.filter(Portfolio.title.ilike('%Shifo Nur%')).first()
    assert shifo is not None
    assert shifo.video_url == '/static/videos/shifo-nur-demo.mp4'

    texno = Portfolio.query.filter(Portfolio.title.ilike('%Texnomarket%')).first()
    assert texno is not None
    assert texno.video_url == '/static/videos/texnomarket-demo.mp4'

    nomoz = Portfolio.query.filter(Portfolio.title.ilike('%Nomoz%')).first()
    assert nomoz is not None
    assert nomoz.video_url == '/static/videos/nomoz-vaqtlari-demo.mp4'

    malika = Portfolio.query.filter(Portfolio.title.ilike('%Malika%')).first()
    assert malika is not None
    assert malika.video_url == '/static/videos/paketshop-malika-demo.mp4'

    smm = Portfolio.query.filter(Portfolio.title.ilike('%Social Media Agent%')).first()
    assert smm is not None
    assert smm.video_url == '/static/videos/social-media-agent-demo.mp4'

    kp = Portfolio.query.filter(Portfolio.title.ilike('%TrendoAI Business Agent%')).first()
    assert kp is not None
    assert kp.video_url == '/static/videos/trendoai-business-agent-demo.mp4'

    rustutor = Portfolio.query.filter(Portfolio.title.ilike('%RusTutor%')).first()
    assert rustutor is not None
    assert rustutor.video_url == '/static/videos/rustutor-bot-demo.mp4'

    vertex = Portfolio.query.filter(Portfolio.title.ilike('%Vertex AI Model Garden%')).first()
    assert vertex is not None
    assert vertex.video_url == '/static/videos/vertex-tester-demo.mp4'

    # Backfills dummy YouTube video links safely
    jongiyoh.video_url = 'https://www.youtube.com/watch?v=old'
    db.session.commit()
    migrate_portfolio_images()
    db.session.refresh(jongiyoh)
    assert jongiyoh.video_url == '/static/videos/jongiyoh-demo.mp4'


def test_dual_funnel_portfolio_pages_render_and_respect_csp(client):
    seed_desktop_portfolios()

    res = client.get('/portfolio')
    assert res.status_code == 200
    all_pages_html = res.get_data(as_text=True)
    for page_num in (2, 3):
        p_res = client.get(f'/portfolio?page={page_num}')
        assert p_res.status_code == 200
        all_pages_html += p_res.get_data(as_text=True)

    assert 'https://jongiyoh.uz' in all_pages_html
    assert '&amp;project=' in all_pages_html or '&project=' in all_pages_html
    assert 'id="modalVideo"' in all_pages_html
    assert 'id="modalDetailBtn"' in all_pages_html

    jongiyoh = Portfolio.query.filter(Portfolio.title.ilike('%JonGiyoh%')).first()
    detail_res = client.get(f'/portfolio/project/{jongiyoh.slug}')
    assert detail_res.status_code == 200
    detail_html = detail_res.get_data(as_text=True)
    assert 'dual-funnel-hero' in detail_html
    assert '/static/videos/jongiyoh-demo.mp4' in detail_html
    assert 'https://jongiyoh.uz' in detail_html
    assert f'project={jongiyoh.slug}' in detail_html
    assert 'data-track-view-demo' in detail_html
    assert 'data-track-add-to-cart' in detail_html

    # A project with video but without public demo_url still renders cleanly without broken links
    nurasal = Portfolio.query.filter(Portfolio.title.ilike('%Nur Asal%')).first()
    assert nurasal is not None
    nurasal_res = client.get(f'/portfolio/project/{nurasal.slug}')
    assert nurasal_res.status_code == 200
    nurasal_html = nurasal_res.get_data(as_text=True)
    assert '/static/videos/nurasal-demo.mp4' in nurasal_html
    assert 'href="None"' not in nurasal_html

    order_res = client.get(f'/order?service=web&project={jongiyoh.slug}&title=JonGiyoh')
    assert order_res.status_code == 200
    assert 'order.js' in order_res.get_data(as_text=True)


def test_dual_funnel_meta_catalog_xml_and_video_csv_feeds(client):
    seed_desktop_portfolios()

    fb_xml = client.get('/facebook-catalog.xml')
    assert fb_xml.status_code == 200
    xml_text = fb_xml.get_data(as_text=True)
    root = ET.fromstring(xml_text)
    items = root.findall('./channel/item')
    assert len(items) >= 25
    assert 'https://jongiyoh.uz' in xml_text
    assert '<g:custom_label_3>has_video</g:custom_label_3>' in xml_text

    api_xml = client.get('/api/catalog.xml')
    assert api_xml.status_code == 200
    api_text = api_xml.get_data(as_text=True)
    ET.fromstring(api_text)
    assert '<g:price>0 UZS</g:price>' not in api_text

    csv_res = client.get('/feed/meta-videos.csv')
    assert csv_res.status_code == 200
    rows = list(csv.DictReader(io.StringIO(csv_res.get_data(as_text=True))))
    assert len(rows) >= 30
    video_urls = {r['video[0].url'] for r in rows}
    assert any(u.endswith('/static/videos/jongiyoh-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/luxe-core-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/nurasal-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/rusgo-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/sado-ai-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/ekonazorat-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/uzum-tezkor-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/ismlar-manosi-ai-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/veo-video-generator-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/trendospeak-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/shifo-nur-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/texnomarket-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/nomoz-vaqtlari-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/paketshop-malika-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/social-media-agent-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/trendoai-business-agent-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/rustutor-bot-demo.mp4') for u in video_urls)
    assert any(u.endswith('/static/videos/vertex-tester-demo.mp4') for u in video_urls)


def test_dual_funnel_view_model_and_to_dict_are_picklable(app):
    seed_desktop_portfolios()
    pagination = Portfolio.query.order_by(Portfolio.id.asc()).paginate(page=1, per_page=10)
    payload = portfolio_page(pagination, resolve_image=lambda p: p.image_url)
    roundtrip = pickle.loads(pickle.dumps(payload))
    assert any(card.get('demo_url') for card in roundtrip['items'])
    assert any(card.get('price') for card in roundtrip['items'])
    d = pagination.items[0].to_dict()
    assert 'demo_url' in d and 'video_url' in d and 'price' in d
