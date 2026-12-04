import json
import os
import re
import time
from datetime import datetime
from google import genai
from google.genai import types
from utils.logger import setup_logger

logger = setup_logger("ai_service")

from config import (
    AI_RETRY_ATTEMPTS,
    AI_RETRY_DELAY,
    GEMINI_API_KEY,
    GEMINI_MODEL,
    GEMINI_MODEL_BACKUP,
)

# AI Service Errors & States
LAST_AI_ERROR = None
_preferred_model = None
_preferred_key = None

_FALLBACK_TRIGGERS = (
    "403", "404", "429", "denied", "not available", 
    "no longer available", "quota", "resourceexhausted"
)
TEXT_UNSUPPORTED_MODEL_PARTS = ("live", "native-audio", "tts", "image")
SPECIFIC_MODEL_PATTERN = re.compile(
    r"\b(?:GPT-\d+(?:\.\d+)?(?:\s+[A-Za-z-]+)?|Gemini\s+\d+(?:\.\d+)?(?:\s+[A-Za-z-]+)?|Claude\s+(?:Opus|Sonnet|Haiku)\s*\d+(?:\.\d+)?)\b",
    re.IGNORECASE,
)

def get_last_ai_error():
    return LAST_AI_ERROR

def _set_last_ai_error(message):
    global LAST_AI_ERROR
    LAST_AI_ERROR = (message or "").strip() or None

def _is_text_generation_model(model_name):
    normalized = (model_name or "").strip().lower()
    return bool(normalized) and not any(part in normalized for part in TEXT_UNSUPPORTED_MODEL_PARTS)

def _candidate_models(only_text=True):
    chain = []
    candidates = [
        _preferred_model, GEMINI_MODEL, GEMINI_MODEL_BACKUP,
        "gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash",
        "gemini-3.5-flash", "gemini-3.5-flash-lite", "gemini-3.1-flash-lite",
        "gemini-2.5-flash", "gemini-2.5-flash-lite", "gemini-flash-latest",
    ]
    for candidate in candidates:
        candidate = (candidate or "").strip()
        if candidate and candidate not in chain:
            if only_text and not _is_text_generation_model(candidate):
                continue
            chain.append(candidate)
    return chain

def _candidate_api_keys():
    from config import get_all_gemini_api_keys

    chain = []
    for candidate in [_preferred_key, GEMINI_API_KEY, *get_all_gemini_api_keys()]:
        candidate = (candidate or "").strip()
        if candidate and candidate not in chain:
            chain.append(candidate)
    return chain

def _is_fallback_error(exc):
    msg = str(exc).lower()
    return any(trigger in msg for trigger in _FALLBACK_TRIGGERS)

def _mark_working(model_id, api_key):
    global _preferred_model, _preferred_key
    _preferred_model = model_id
    _preferred_key = api_key

def _format_contents(prompt, history=None):
    if not history:
        return prompt
    contents = []
    for item in history:
        role = "user" if item.get("role") == "user" else "model"
        parts = item.get("parts")
        if not parts:
            c = item.get("content")
            parts = [c] if c else []
        text_parts = [p if isinstance(p, str) else getattr(p, "text", str(p)) for p in parts if p]
        if text_parts:
            contents.append(types.Content(role=role, parts=[types.Part.from_text(text=" ".join(text_parts))]))
    contents.append(types.Content(role="user", parts=[types.Part.from_text(text=prompt)]))
    return contents

def _response_to_text(response):
    if response is None: return ""
    try:
        response_text = getattr(response, "text", None)
        if isinstance(response_text, str) and response_text.strip(): return response_text.strip()
    except Exception: pass
    try:
        candidates = getattr(response, "candidates", None) or []
        if not candidates: return ""
        content = getattr(candidates[0], "content", None)
        parts = getattr(content, "parts", None) or []
        return "\n".join([getattr(p, "text", "") for p in parts if getattr(p, "text", "")]).strip()
    except Exception: return ""

# ----------------- UNIVERSAL GENERATION ENGINE -----------------

def generate_text(prompt, system_instruction=None, history=None, use_grounding=False, parse_json=False):
    """
    Generate text using available API keys and models with built-in retry and fallback logic.
    """
    _set_last_ai_error(None)
    candidates = _candidate_models()
    last_error = None
    api_keys = _candidate_api_keys()

    for api_key in api_keys:
        try:
            client = genai.Client(api_key=api_key)
        except Exception as e:
            last_error = e
            continue

        for model_id in candidates:
            # Try generation with backoff mechanism
            for attempt in range(AI_RETRY_ATTEMPTS):
                try:
                    config_kwargs = {}
                    if system_instruction:
                        config_kwargs["system_instruction"] = system_instruction
                    
                    used_grounding = False
                    if use_grounding:
                        try:
                            config_kwargs["tools"] = [types.Tool(google_search=types.GoogleSearch())]
                            used_grounding = True
                        except Exception as e:
                            logger.error(f"[ai_service] Grounding setup failed, fallback to normal: {e}")
                            if "tools" in config_kwargs: del config_kwargs["tools"]
                            used_grounding = False

                    config = types.GenerateContentConfig(**config_kwargs) if config_kwargs else None
                    contents = _format_contents(prompt, history=history)

                    response = client.models.generate_content(model=model_id, contents=contents, config=config)
                    text = _response_to_text(response)
                    
                    _mark_working(model_id, api_key)
                    
                    if parse_json:
                        return {"text": text, "response": response, "grounded": used_grounding}
                    return text, model_id

                except Exception as exc:
                    last_error = exc
                    if _is_fallback_error(exc):
                        logger.warning(f"[ai_service] Gemini {model_id} failed with key ...{api_key[-4:]}, trying next fallback...")
                        break # break retry loop, try next model
                    
                    wait_time = AI_RETRY_DELAY * (2 ** attempt)
                    logger.warning(f"[ai_service] Error ({attempt + 1}/{AI_RETRY_ATTEMPTS}): {exc}. Waiting {wait_time}s...")
                    time.sleep(wait_time)

    err_msg = f"All models and keys failed. Last error: {last_error}"
    logger.error(err_msg)
    _set_last_ai_error(err_msg)
    if parse_json:
        return None
    raise RuntimeError(err_msg)

# ----------------- DOMAIN SPECIFIC FUNCTIONS (SEO, Portfolio, etc.) -----------------

def _parse_json_response(response_text):
    cleaned = (response_text or "").strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    cleaned = cleaned.strip()
    try:
        return json.loads(cleaned)
    except Exception:
        try:
            match = re.search(r"\{.*\}", response_text or "", re.DOTALL)
            if match:
                return json.loads(match.group(0))
        except Exception:
            pass
        return None

def _extract_grounding_sources(response):
    sources = []
    seen = set()
    try:
        candidates = getattr(response, "candidates", None) or []
        if not candidates: return sources
        chunks = getattr(getattr(candidates[0], "grounding_metadata", None), "grounding_chunks", None) or []
        for chunk in chunks:
            web = getattr(chunk, "web", None)
            url = getattr(web, "uri", None)
            title = getattr(web, "title", None)
            if url and url not in seen:
                seen.add(url)
                sources.append({"url": url, "title": title})
    except Exception: pass
    return sources

def _build_fallback_keywords(topic, title):
    phrases = []
    seen = set()
    for raw in [topic or "", title or ""]:
        for piece in re.split(r"[:,()]+", raw):
            cleaned = re.sub(r"\s+", " ", piece).strip(" -")
            if cleaned and cleaned.lower() not in seen:
                seen.add(cleaned.lower())
                phrases.append(cleaned)
    for g in ["AI", "biznes", "texnologiya"]:
        if g.lower() not in seen: phrases.append(g); seen.add(g.lower())
    return ", ".join(phrases[:5])

def _coerce_post_payload(response_text, topic):
    body = (response_text or "").strip()
    if not body or body.startswith("{") or body.startswith("`"): return None
    lines = [line.strip() for line in body.splitlines() if line.strip()]
    if not lines: return None
    title = next((line.lstrip("#").strip() for line in lines if line.startswith("#")), lines[0].strip("* "))
    if len(body) < 400 or not title: return None
    if lines[0].strip("# ").strip() != title: body = f"# {title}\n\n{body}"
    return {"title": title[:120], "keywords": _build_fallback_keywords(topic, title), "content": body}

def _append_sources_section(content, sources):
    if not sources: return content
    body = (content or "").rstrip()
    if "## Manbalar" in body: return body
    lines = ["## Manbalar"] + [f"- [{s['title']}]({s['url']})" for s in sources[:5]]
    return f"{body}\n\n" + "\n".join(lines)

def _contains_unrequested_model_versions(topic, content):
    topic_lower = (topic or "").lower()
    for match in SPECIFIC_MODEL_PATTERN.finditer(content or ""):
        if match.group(0).lower() not in topic_lower: return True
    return False

_SERVICE_CTA_RULES = (
    (("seo", "geo", "google top", "ai overview", "qidiruv"), "/services/seo-geo-optimizatsiya", "SEO va GEO (AI-Qidiruv) Optimizatsiya"),
    (("mini app", "tma", "web app"), "/services/telegram-mini-app", "Telegram Mini App (TMA) Yaratish"),
    (("instagram", "direct", "whatsapp"), "/services/instagram-ai-bot", "Instagram Direct & WhatsApp AI Sotuv Boti"),
    (("target", "capi", "pixel", "meta ads", "reklama"), "/services/target-reklama", "Target Reklama + Meta CAPI"),
    (("video", "avatar", "reels", "ugc", "dublyaj"), "/services/ai-video-reklama", "AI Video, Avatar va Reklama Kreativlari"),
    (("rag", "hujjat", "korporativ", "bilimlar bazasi"), "/services/korporativ-ai-rag", "Korporativ AI Bilimlar Bazasi (RAG)"),
    (("agent", "n8n", "make", "mcp", "avtomat"), "/services/ai-agentlar", "AI-Agentlar va Biznes Avtomatlashtirish"),
    (("telegram",), "/services/telegram_bot", "Telegram Botlar"),
    (("sayt", "web", "next.js", "landing", "pwa"), "/services/web_site", "Web Saytlar"),
)


def resolve_service_for_topic(text):
    """Matn yoki mavzuga eng mos TrendoAI xizmati ma'lumotlarini qaytaradi."""
    text_lower = (text or "").lower()
    target_path, target_label = "/services/ai_chatbot", "AI Chatbot Yaratish"
    for keywords, path, label in _SERVICE_CTA_RULES:
        if any(kw in text_lower for kw in keywords):
            target_path, target_label = path, label
            break

    slug = target_path.rsplit("/", 1)[-1]
    icon = "🚀"
    description = f"TrendoAI jamoasi bilan {target_label} xizmatini biznesingizga tez va sifatli joriy qiling."
    price = "Kelishuv asosida"
    try:
        from routes.web.services_routes import SERVICES_DATA
        srv = SERVICES_DATA.get(slug)
        if srv:
            target_label = srv.get("title") or target_label
            icon = srv.get("icon") or icon
            description = srv.get("description") or description
            price = srv.get("price") or price
    except Exception:
        pass

    return {
        "slug": slug,
        "path": target_path,
        "title": target_label,
        "icon": icon,
        "description": description,
        "price": price,
    }


def _append_service_cta(content, topic):
    body = (content or "").rstrip()
    if not body or "/services/" in body:
        return body

    srv = resolve_service_for_topic(topic)
    cta = (
        "\n\n---\n\n"
        f"**Biznesingiz uchun yechim kerakmi?** TrendoAI jamoasi "
        f"[{srv['title']}](https://trendoai.uz{srv['path']}) xizmatini taklif qiladi — "
        f"[bepul konsultatsiya](https://trendoai.uz/order) orqali loyihangiz bo'yicha aniq smeta oling."
    )
    return f"{body}{cta}"


def _build_seo_post_prompt(topic, current_date_str, grounded=True):
    grounding_note = (
        "- Google Search grounding yoqilgan: statistikalar, narxlar va faktlarni faqat qidiruvdan tasdiqlangan holda yozing."
        if grounded
        else "- Tasdiqlanmagan aniq model versiyasi raqamlarini (masalan GPT-5, Gemini 9) to'qib chiqarmang."
    )
    return (
        f"Siz TrendoAI uchun O'zbekistondagi biznes egalari, kompaniya direktorlari va tadbirkorlarga mo'ljallangan amaliy SEO va GEO maqola muallifisiz.\n"
        f"Mavzu: {topic}\n"
        f"Sana: {current_date_str}\n\n"
        f"QAT'IY TALABLAR:\n"
        f"1. Maqsadli o'quvchi va uslub: O'zbekistondagi tadbirkor va rahbar uchun sof, tushunarli o'zbek tilida (lotin alifbosi) yozing. Dasturchilar jargoni va murakkab kod atamalaridan qoching; har bir texnologiyani biznes foydasi orqali tushuntiring (tejalgan vaqt, kamaygan xodim xarajati, oshgan sotuv va tez javob).\n"
        f"2. Hajmi: 900–1300 so'z.\n"
        f"3. title: 50–65 belgili, tadbirkor e'tiborini tortadigan SEO sarlavha (oxiriga '- TrendoAI' qo'shmang).\n"
        f"4. meta_description: 140–160 belgili, Google qidiruvida bosishga undaydigan aniq tavsif.\n"
        f"5. keywords: vergul bilan ajratilgan 5–6 ta aniq kalit so'z.\n"
        f"6. content (Markdown) tuzilishi:\n"
        f"   - Kirish (2–3 ta qisqa gap: biznesdagi real muammo va maqoladan olinadigan foyda). Maqola boshiga sarlavhani # yoki ## qilib qaytadan yozmang.\n"
        f"   - 4–6 ta mazmunli ## H2 bo'limi (va kerakli joylarda ### H3 hamda ro'yxatlar).\n"
        f"   - Kamida 1 ta Markdown taqqoslash jadvali (masalan: yechim variantlari, taxminiy so'm/oy xarajat, muddat va kutilayotgan ROI).\n"
        f"   - O'zbekiston biznesi (Toshkent / hududlar, Payme/Click, Telegram, Instagram, CRM) kontekstida 1 ta aniq amaliy misol yoki bosqichma-bosqich cheklist.\n"
        f"   - ## Ko'p so'raladigan savollar bo'limi (biznes egasi beradigan 3 ta amaliy savol-javob: narx, muddat, foyda).\n"
        f"   - Qisqa ## Xulosa.\n"
        f"{grounding_note}\n\n"
        f"Faqat toza JSON formatida qaytaring (boshqa matn yozmang): "
        f"{{\"title\": \"...\", \"meta_description\": \"...\", \"keywords\": \"...\", \"content\": \"...\"}}"
    )


def generate_post_for_seo(topic):
    current_date_str = datetime.now().strftime("%Y-%m-%d")
    prompt = _build_seo_post_prompt(topic, current_date_str, grounded=True)

    try:
        res = generate_text(prompt, use_grounding=True, parse_json=True)
        if not res:
            logger.warning("[generate_post_for_seo] Grounding javob bermadi, oddiy rejimda qayta urinilmoqda...")
            fallback_prompt = _build_seo_post_prompt(topic, current_date_str, grounded=False)
            res = generate_text(fallback_prompt, use_grounding=False, parse_json=True)
        if not res:
            return None

        response_text = res["text"]
        parsed = _parse_json_response(response_text) or _coerce_post_payload(response_text, topic)

        if parsed and "content" in parsed:
            sources = _extract_grounding_sources(res["response"]) if res.get("grounded") else []
            parsed["content"] = _append_sources_section(parsed["content"], sources)
            if not res.get("grounded") and _contains_unrequested_model_versions(topic, parsed["content"]):
                _set_last_ai_error("AI javobi tekshirilmagan model versiyalarini tilga oldi.")
                return None
            parsed["content"] = _append_service_cta(parsed["content"], topic)
            return parsed

        _set_last_ai_error("AI javobi yaroqsiz formatda.")
    except Exception as e:
        logger.error(f"[generate_post_for_seo] Failed: {e}")
    return None

def generate_marketing_post_for_telegram():
    prompt = "TrendoAI uchun Telegram kanaliga qisqa va jalb qiluvchi post yozing. 150-200 so'z."
    try:
        text, _ = generate_text(prompt)
        return text
    except Exception: return None

def generate_custom_content(prompt_text):
    try:
        text, _ = generate_text(prompt_text)
        return text
    except Exception: return None

def generate_portfolio_content(title, category):
    prompt = f"Portfolio kontenti yozing. Mavzu: {title}. Kategoriya: {category}. Faqat JSON qaytaring: {{\"description\": \"...\", \"technologies\": \"...\", \"features\": \"...\", \"details\": \"...\", \"meta_description\": \"...\", \"meta_keywords\": \"...\"}}"
    try:
        res = generate_text(prompt, parse_json=True)
        if res: return _parse_json_response(res["text"])
    except Exception: pass
    return None
