"""
APScheduler yordamida kunlik avtomatlashtirilgan kontent generatsiyasi.
TrendoAI uchun moslashtirilgan.

Bitta reja mavjud: har kuni SEO_POST_HOUR:SEO_POST_MINUTE (standart 09:00,
Asia/Tashkent) da bitta post generatsiya qilinadi va Telegramga yuboriladi.
"""

import random
import sys
import time
import traceback
from datetime import datetime, timedelta
from utils.logger import setup_logger
logger = setup_logger("scheduler")


from apscheduler.schedulers.background import BackgroundScheduler

from services.ai_service import generate_post_for_seo, get_last_ai_error
from config import CATEGORIES, SITE_URL, TIMEZONE
from extensions import db

# 100% BIZNES EGALARI VA TADBIRKORLAR UCHUN YUQORI KONVERSIYALI SEO MAVZULARI
TOPICS = [
    # 💰 Narxlar, ROI va Qaror Qabul Qilish (Tijorat so'rovlari)
    "Toshkentda veb-sayt yaratish narxi 2026: Landing, korporativ sayt va internet-do'kon taqqoslash",
    "Biznes uchun Telegram bot narxi va qancha vaqtda o'zini oqlaydi (ROI hisobi)",
    "Telegram Mini App (TMA) vs Mobil ilova: Kichik va o'rta biznes uchun qaysi biri 3x foydali",
    "Telegram Mini App vs Oddiy Telegram Bot: Do'kon va restoranlar uchun qaysi biri ko'proq sotadi",
    "AmoCRM vs Bitrix24: O'zbekiston kichik va o'rta biznesi uchun qaysi CRM yaxshiroq",
    "AI Sotuv Boti vs Yangi Menejer yollash: Qaysi biri biznesga arzonroq va ko'proq foyda keltiradi",
    "O'zbekistonda AI chatbot va ovozli assistent narxlari va biznes uchun ROI hisobi",
    "Internet-do'kon uchun Payme, Click va Uzum Nasiya ulash: To'liq qo'llanma",

    # 🏭 Sohalar Bo'yicha Avtomatlashtirish va Sotuv O'sishi (Case & Playbook)
    "Restoran va Kafelar uchun Telegram Menyu Bot: Ofitsiantlar yuklamasini 40% ga qisqartirish keysi",
    "Klinikalar va Stomatologiyalar uchun Avtomatik Navbat va AI Qabul tizimi",
    "O'quv markazlari va Kurslar uchun CRM + Bot: Lidlar yo'qolishini 0 ga tushirish tajribasi",
    "Kiyim va Kosmetika do'konlari uchun Telegram Mini App: Qaytib xarid qilishni 2 barobar oshirish",
    "Rieltorlik va Ko'chmas mulk agentliklari uchun AI maslahatchi: Issiq mijozlarni avtomatik saralash",
    "Mebel va Qurilish kompaniyalari uchun kalkulyatorli sayt va CRM integratsiyasi",
    "Go'zallik salonlari va Barbershoplar uchun 24/7 onlayn yozilish boti",
    "Avtoservis va Yetkazib berish xizmatlarini Telegram va CRM orqali boshqarish",
    "Turizm agentliklari uchun turlarni avtomatik hisoblaydigan AI sotuv assistenti",
    "Ulgurji B2B savdo korxonalari uchun shaxsiy kabinet va avtomatik buyurtma platformasi",
    "Uzum Market va Wildberries sotuvchilari uchun narx monitoringi va avtomatik hisobot boti",

    # 📈 Google, Yandex, GEO va Marketing Samaradorligi
    "SEO va GEO (AI-Qidiruv) optimizatsiya: O'zbekistonda saytni Google TOP-10 va ChatGPT/Gemini javoblariga chiqarish",
    "Google va Yandex TOP-10 ga chiqish: Yangi sayt uchun 90 kunlik SEO reja",
    "Google va Yandex'dan bepul mijoz olish: O'zbek bizneslari uchun texnik SEO va Local SEO qo'llanma",
    "Google Maps va Yandex Kartada biznesni 1-o'ringa chiqarish: Mahalliy mijozlar oqimini oshirish",
    "Instagram Direct'da mijoz yo'qotmaslik: 24/7 AI sotuv botini biznesga ulash bosqichlari",
    "Instagram Direct va kommentariyalarda AI sotuv boti: Targetdan kelgan lidlarni yo'qotmaslik usuli",
    "Target reklama nega qimmatlashmoqda va Meta CAPI yordamida lid narxini qanday tushirish mumkin",
    "Meta Conversions API (CAPI) nima va nega Instagram target reklamasi narxini 35% ga arzonlashtiradi",
    "AI Video va Brend Avatarlar: Studiyasiz Reels va Uzum/Wildberries uchun reklama kreativlari yaratish",

    # ⚙️ Rahbar Nazorati, AI-Agentlar va Biznes Jarayonlari
    "n8n va AI-agentlar yordamida biznes jarayonlarini 80% avtomatlashtirish: Amaliy qo'llanma",
    "Sotuv bo'limiga AI ulash: Har bir mijozga 10 soniyada javob beruvchi aqlli tizim",
    "AI Ovozli Assistent (Call-markaz): Kiruvchi qo'ng'iroqlarni yo'qotmasdan 24/7 qabul qilish",
    "Korporativ AI Bilimlar Bazasi (Private RAG): Kompaniya hujjatlari bilan xavfsiz ishlovchi ichki tizim",
    "Rahbar uchun real-vaqt Dashboard: Excel o'rniga Telegramdan kunlik foyda va sotuvni kuzatish",
    "Telegram Mini App orqali internet-do'kon ochish: Payme, Click va CRM integratsiyasi",
    "O'zbekistonda B2B AI yechimlari: Qaysi sohalar avtomatlashtirishga eng ko'p ehtiyoj sezmoqda",
    "IT kompaniya tanlash mezonlari: Sayt yoki bot buyurtma qilishda pul kuyib ketmasligi uchun 7 qoida",
]

_CATEGORY_RULES = (
    ("Texnik Yo'riqnomalar", (
        "jwt", "oauth", "rate limit", "api xavfsiz", "prompt injection",
        "fastapi", "postgresql", "pgvector", "docker", "ci/cd", "redis",
        "celery", "cloudflare", "ddos", "webhook vs polling", "slm",
        "ollama", "vllm", "prompt caching", "arxitektura", "xavfsizlik",
    )),
    ("Case Studies", (
        "keys", "roi", "tajribasi", "restoran", "kafe", "klinika",
        "stomatologiya", "o'quv markaz", "rieltor", "avtoservis",
        "qisqartirish", "oshirish",
    )),
    ("Telegram Botlar", ("telegram", "tma", "mini app", "bot")),
    ("Web Saytlar", (
        "sayt", "landing", "seo", "geo", "next.js", "astro",
        "pwa", "webp", "avif", "e-commerce", "headless",
        "google top", "yandex", "internet-do'kon",
    )),
    ("Avtomatlashtirish", (
        "avtomat", "n8n", "make", "crm", "amocrm", "bitrix",
        "uzum", "wildberries", "target", "capi", "pixel",
        "video", "avatar", "reels", "mcp", "pipeline", "agent",
    )),
    ("AI Chatbotlar", (
        "chatbot", "chat-bot", "rag", "bilimlar bazasi", "gemini",
        "deepseek", "multimodal", "ovozli", "voice",
        "instagram direct", "whatsapp", "ai",
    )),
)


def infer_category_for_topic(topic: str) -> str:
    """Mavzudan kelib chiqib eng mos blog kategoriyasini aniqlaydi."""
    text = (topic or "").lower()
    for cat_name, keywords in _CATEGORY_RULES:
        if any(kw in text for kw in keywords):
            if cat_name in CATEGORIES:
                return cat_name
    return "Avtomatlashtirish" if "Avtomatlashtirish" in CATEGORIES else CATEGORIES[0]




# Kunlik post bir marta chiqishi kerak. Ichki APScheduler bilan tashqi cron
# bir kunda ikkalasi ham ishga tushsa, ikkinchisi shu oyna ichida to'xtaydi.
_DUPLICATE_WINDOW_HOURS = 20


def _strip_tz(value):
    """tz-aware vaqtni naive ga keltiradi.

    Postgres ``now()`` ni ``timestamptz`` qaytaradi, ya'ni psycopg2 tz-aware
    datetime beradi. ``Post.created_at`` esa oddiy ``DateTime`` — naive.
    Ularni to'g'ridan-to'g'ri ayirish ``TypeError`` beradi va qalqon jim
    ravishda ishlamay qolardi (chaqiruvchi xatoni yutib, generatsiyani davom
    ettiradi). Ikkala qiymat ham bir xil sessiya mintaqasidagi ``now()`` dan
    kelgani uchun tzinfo ni shunchaki olib tashlash to'g'ri natija beradi.
    """
    if isinstance(value, datetime) and value.tzinfo is not None:
        return value.replace(tzinfo=None)
    return value


def _post_published_recently(window_hours=_DUPLICATE_WINDOW_HOURS):
    """Oxirgi ``window_hours`` soat ichida post chiqqan-chiqmaganini aytadi.

    Ikkala vaqt ham bazaning o'z soatidan olinadi: ``Post.created_at`` ustuni
    ``server_default=now()`` bilan to'ladi, shuning uchun uni ilova soati bilan
    solishtirish mintaqa farqi bo'lganda noto'g'ri natija berardi.
    """
    from models import Post

    last_created = _strip_tz(db.session.query(db.func.max(Post.created_at)).scalar())
    if not isinstance(last_created, datetime):
        return False

    reference = _strip_tz(db.session.query(db.func.now()).scalar())
    if not isinstance(reference, datetime):
        # SQLite ``now()`` ni matn qaytaradi — u holda ilova soatiga qaytamiz.
        reference = datetime.now()

    return (reference - last_created) < timedelta(hours=window_hours)


def generate_and_publish_post(topic=None, category=None, force=False):
    """
    Yangi post generatsiya qilib, bazaga saqlaydi va Telegramga yuboradi.

    topic: Agar berilsa, ushbu mavzuda yozadi. Aks holda takrorlanmagan yangi trend mavzu tanlaydi.
    category: Agar berilsa, ushbu kategoriyani qo'yadi. Aks holda random tanlaydi.
    force: Kunlik takrorlanish qalqonini chetlab o'tadi (qo'lda chaqiruvlar uchun).
    """
    current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    logger.info(f"\n{'=' * 60}")
    logger.info(f"[scheduler] TrendoAI post generatsiyasi boshlandi... [{current_time}]")
    logger.info(f"{'=' * 60}")
    sys.stdout.flush()

    from models import Post
    from extensions import db

    def _get_app():
        from app import app
        return app

    with _get_app().app_context():
        # Avtomatik chaqiruvlarda kuniga bitta post. Tekshiruvning o'zi yiqilsa
        # generatsiya davom etadi — post ikkilangandan ko'ra chiqmay qolgani yomonroq.
        if not force and topic is None:
            try:
                if _post_published_recently():
                    logger.info("[scheduler] Bugun post allaqachon chiqarilgan — o'tkazib yuborildi.")
                    return None
            except Exception as exc:
                logger.warning(f"[scheduler] Takrorlanish tekshiruvi ishlamadi, davom etamiz: {exc}")

        # Takrorlanmagan yangi trend mavzuni tanlash
        if topic:
            selected_topic = topic
        else:
            try:
                recent_topics = [
                    row[0] for row in db.session.query(Post.topic).order_by(Post.created_at.desc()).limit(30).all()
                    if row[0]
                ]
                available_topics = [t for t in TOPICS if t not in recent_topics]
                if not available_topics:
                    available_topics = TOPICS
                selected_topic = random.choice(available_topics)
            except Exception:
                selected_topic = random.choice(TOPICS)

        selected_category = category if category else infer_category_for_topic(selected_topic)

        logger.info(f"[scheduler] Tanlangan trend mavzu: {selected_topic}")
        logger.info(f"[scheduler] Kategoriya: {selected_category}")
        try:
            post_data = generate_post_for_seo(selected_topic)

            if post_data:
                from services.image_fetcher import get_image_for_topic, build_image_prompt

                existing_unsplash_urls = [
                    row[0] for row in db.session.query(Post.image_url)
                    .filter(
                        Post.image_url.isnot(None),
                        Post.image_url.contains("images.unsplash.com"),
                    )
                    .all()
                ]
                image_url = get_image_for_topic(
                    selected_topic,
                    exclude_image_urls=existing_unsplash_urls,
                )
                image_prompt = build_image_prompt(
                    topic=selected_topic,
                    title=post_data.get("title"),
                    category=selected_category,
                )
                logger.info(f"[scheduler] Rasm: {image_url[:50]}...")

                new_post = Post(
                    title=post_data["title"],
                    content=post_data["content"],
                    topic=selected_topic,
                    category=selected_category,
                    keywords=post_data["keywords"],
                    image_url=image_url,
                    image_prompt=image_prompt,
                    is_published=True,
                )
                new_post.reading_time = new_post.calculate_reading_time()

                db.session.add(new_post)
                db.session.commit()

                new_post.slug = new_post.generate_slug()
                db.session.commit()

                try:
                    from services.cache_service import cache_delete_prefix
                    cache_delete_prefix("blog:")
                except Exception as cache_err:
                    logger.warning(f"[scheduler] Blog keshini tozalash xatosi: {cache_err}")

                logger.info(f"[scheduler] Yangi post '{new_post.title}' bazaga saqlandi.")

                from services.telegram_poster import send_photo_to_channel, send_to_telegram_channel

                def escape_md(text):
                    if not text:
                        return text
                    for char in ["_", "*", "[", "]", "`", "~", ">", "#", "+", "-", "=", "|", "{", "}", ".", "!"]:
                        text = text.replace(char, "\\" + char)
                    return text

                post_url = f"{SITE_URL}/blog/{new_post.slug}" if new_post.slug else f"{SITE_URL}/post/{new_post.id}"
                safe_title = escape_md(new_post.title)
                safe_category = escape_md(selected_category.replace(" ", "_"))

                tg_caption = f"""📝 *Yangi Maqola!*

*{safe_title}*

🏷 *Kategoriya:* #{safe_category}
⏱ *O'qish vaqti:* {new_post.reading_time} daqiqa

🔗 [Maqolani to'liq o'qish]({post_url})

#TrendoAI #Texnologiya #Biznes"""

                success = False
                if image_url:
                    success = send_photo_to_channel(image_url, tg_caption)
                else:
                    success = send_to_telegram_channel(tg_caption)

                if success:
                    logger.info("[scheduler] Telegram kanalga yuborildi!")
                else:
                    logger.info("[scheduler] Telegram yuborishda muammo yuz berdi")

                try:
                    from services.push_service import notify_all_subscribers

                    logger.info("[scheduler] Push xabar yuborilmoqda...")
                    push_count = notify_all_subscribers(
                        title=f"🆕 Yangi Maqola: {new_post.title}",
                        message=f"{selected_category} | O'qish uchun bosing!",
                        url=post_url,
                    )
                    logger.info(f"[scheduler] {push_count} ta obunachiga push yuborildi.")
                except Exception as push_err:
                    logger.warning(f"[scheduler] Push yuborishda xato: {push_err}", exc_info=True)

                try:
                    from services.seo_indexer import ping_search_engines
                    ping_search_engines([post_url, f"{SITE_URL}/sitemap.xml", f"{SITE_URL}/blog"])
                    logger.info("[scheduler] Google & IndexNow tezkor indekslashga ping yuborildi!")
                except Exception as seo_err:
                    logger.error(f"[scheduler] SEO ping error: {seo_err}")

                return True

            ai_error_detail = get_last_ai_error() or "Noma'lum AI xatosi"
            error_msg = (
                "Post generatsiya qilishda xatolik yuz berdi "
                "(AI javob bermadi yoki xato qaytardi).\n"
                f"Mavzu: {selected_topic}\n"
                f"Sabab: {ai_error_detail}"
            )
            logger.error(error_msg)
            try:
                from services.telegram_poster import send_admin_alert

                send_admin_alert(error_msg)
            except Exception:
                pass
            return False
        except Exception as exc:
            error_msg = (
                "Scheduler (generate_post) xatosi yuz berdi:\n\n"
                f"{str(exc)}\n\n"
                f"Mavzu: {selected_topic}"
            )
            logger.error(error_msg)
            traceback.print_exc()
            sys.stdout.flush()
            try:
                from services.telegram_poster import send_admin_alert

                send_admin_alert(error_msg)
            except Exception:
                pass
            return False

    logger.info(f"{'=' * 60}\n")


scheduler = BackgroundScheduler(timezone=TIMEZONE)

# Har kuni faqat bitta post chiqarish (soat 09:00 yoki configdagi vaqt)
try:
    from config import SEO_POST_HOUR, SEO_POST_MINUTE
except ImportError:
    SEO_POST_HOUR, SEO_POST_MINUTE = 9, 0

scheduler.add_job(
    generate_and_publish_post,
    "cron",
    hour=SEO_POST_HOUR,
    minute=SEO_POST_MINUTE,
    id="daily_seo_post",
    name=f"TrendoAI Kunlik Post ({SEO_POST_HOUR}:{SEO_POST_MINUTE:02d})",
)

logger.info(f"[scheduler] Har kuni soat {SEO_POST_HOUR}:{SEO_POST_MINUTE:02d} da 1 ta post chiqishi sozlandi")



def get_scheduled_jobs():
    """Barcha rejalashtirilgan vazifalarni qaytaradi."""
    jobs = []
    for job in scheduler.get_jobs():
        jobs.append(
            {
                "id": job.id,
                "name": job.name,
                # Scheduler hali start qilinmagan bo'lsa next_run_time mavjud emas
                "next_run": str(getattr(job, "next_run_time", "pending (scheduler ishga tushmagan)")),
            }
        )
    return jobs


if __name__ == "__main__":
    scheduler.start()
    logger.info("[scheduler] TrendoAI Scheduler ishga tushdi!")
    logger.info(f"[scheduler] Jami vazifalar: {len(scheduler.get_jobs())}")

    try:
        while True:
            time.sleep(60)
    except KeyboardInterrupt:
        scheduler.shutdown()
        logger.info("Scheduler to'xtatildi.")
