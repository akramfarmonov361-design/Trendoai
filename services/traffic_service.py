"""Built-in public traffic tracker for Google, Yandex, AI Search, and social sources."""

import re
from datetime import datetime, timedelta
from urllib.parse import urlsplit

from extensions import db
from models.interaction import TrafficStat

_BOT_UA_RE = re.compile(
    r'bot|crawl|spider|slurp|facebookexternalhit|telegrambot|whatsapp|preview|'
    r'lighthouse|headless|curl|wget|python-requests|uptime|monitor|pingdom|'
    r'bingpreview|yandex|googleother|bytespider|ahrefs|semrush',
    re.IGNORECASE,
)

_SKIP_PREFIXES = (
    '/admin',
    '/api',
    '/static',
    '/set-lang',
    '/sw.js',
    '/favicon',
    '/sitemap',
    '/robots',
    '/feed',
)

_AI_SEARCH_UTM = {'chatgpt', 'openai', 'perplexity', 'gemini', 'claude'}
_TELEGRAM_UTM = {'telegram', 'tg'}
_SOCIAL_UTM = {'instagram', 'ig', 'facebook', 'fb', 'meta'}

_AI_SEARCH_HOSTS = (
    'gemini.google.',
    'chatgpt.',
    'openai.',
    'perplexity.',
    'claude.ai',
    'copilot.microsoft.',
)


def is_bot_user_agent(ua: str) -> bool:
    """Return True if the User-Agent belongs to a crawler, bot, or CLI monitor."""
    if not ua or not ua.strip():
        return True
    return bool(_BOT_UA_RE.search(ua))


def _normalize_host(host: str) -> str:
    clean = (host or '').strip().lower()
    if ':' in clean:
        clean = clean.split(':', 1)[0]
    if clean.startswith('www.'):
        clean = clean[4:]
    return clean


def classify_traffic_source(referer: str, utm_source: str = '', request_host: str = '') -> str | None:
    """Classify traffic source into google/yandex/ai_search/telegram/instagram_fb/direct/other.

    Returns None for internal site navigation so page-to-page clicks aren't double-counted.
    """
    ref_host = ''
    if referer and referer.strip():
        ref_host = _normalize_host(urlsplit(referer.strip()).netloc)
        req_host = _normalize_host(request_host)
        if ref_host and (ref_host == req_host or ref_host == 'trendoai.uz'):
            return None

    utm = (utm_source or '').strip().lower()
    if utm:
        if utm == 'google':
            return 'google'
        if utm == 'yandex':
            return 'yandex'
        if utm in _AI_SEARCH_UTM:
            return 'ai_search'
        if utm in _TELEGRAM_UTM:
            return 'telegram'
        if utm in _SOCIAL_UTM:
            return 'instagram_fb'

    if not ref_host:
        return 'direct'

    # Check AI search before google. because gemini.google.com contains 'google.'
    if any(h in ref_host for h in _AI_SEARCH_HOSTS):
        return 'ai_search'
    if 'google.' in ref_host:
        return 'google'
    if 'yandex.' in ref_host or ref_host == 'ya.ru' or ref_host.endswith('.ya.ru'):
        return 'yandex'
    if ref_host == 't.me' or ref_host.endswith('.t.me') or 'telegram.' in ref_host:
        return 'telegram'
    if 'instagram.' in ref_host or 'facebook.' in ref_host or ref_host == 'fb.com' or ref_host.endswith('.fb.com') or ref_host == 'l.facebook.com' or ref_host == 'lm.facebook.com':
        return 'instagram_fb'

    return 'other'


def record_public_visit(req, resp) -> None:
    """Persist one visit into TrafficStat for public 200 HTML GET responses."""
    if req.method != 'GET' or resp.status_code != 200:
        return
    if (resp.mimetype or '').split(';')[0].strip().lower() != 'text/html':
        return

    path_raw = req.path or '/'
    if any(path_raw.startswith(prefix) for prefix in _SKIP_PREFIXES):
        return

    ua = req.headers.get('User-Agent', '')
    if is_bot_user_agent(ua):
        return

    source = classify_traffic_source(
        req.referrer or '',
        req.args.get('utm_source', ''),
        req.host or '',
    )
    if source is None:
        return

    path = path_raw[:200]
    today = datetime.now().date()

    try:
        row = TrafficStat.query.filter_by(day=today, source=source, path=path).first()
        if row:
            row.visits = (row.visits or 0) + 1
        else:
            db.session.add(TrafficStat(day=today, source=source, path=path, visits=1))
        db.session.commit()
    except Exception:
        db.session.rollback()


def get_traffic_summary(days: int = 30) -> dict:
    """Aggregate traffic totals and top search-driven pages over the last N days."""
    totals = {
        'google': 0,
        'yandex': 0,
        'ai_search': 0,
        'telegram': 0,
        'instagram_fb': 0,
        'direct': 0,
        'other': 0,
        'all': 0,
    }
    try:
        since_day = datetime.now().date() - timedelta(days=max(days - 1, 0))
        rows = TrafficStat.query.filter(TrafficStat.day >= since_day).all()

        page_map = {}
        for r in rows:
            visits = r.visits or 0
            if r.source in totals:
                totals[r.source] += visits
            else:
                totals['other'] += visits
            totals['all'] += visits

            if r.source in ('google', 'yandex', 'ai_search'):
                entry = page_map.setdefault(
                    r.path,
                    {'path': r.path, 'google': 0, 'yandex': 0, 'ai_search': 0, 'visits': 0},
                )
                entry[r.source] += visits
                entry['visits'] += visits

        top_search_pages = sorted(
            page_map.values(),
            key=lambda item: item['visits'],
            reverse=True,
        )[:6]
        return {'totals': totals, 'top_search_pages': top_search_pages}
    except Exception:
        return {'totals': totals, 'top_search_pages': []}
