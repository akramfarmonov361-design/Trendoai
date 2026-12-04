from flask import redirect, render_template, url_for
from models.service import Service
from models.portfolio import Portfolio
from routes.web._blueprint import web_bp

PUBLIC_SERVICE_PRICING = {
    'telegram_bot': {'min_display': '300,000', 'max_display': "3,000,000 so'm"},
    'web_site': {'min_display': '500,000', 'max_display': "3,000,000 so'm"},
    'ai_chatbot': {'min_display': '1,000,000', 'max_display': "5,000,000 so'm"},
    'target_ads': {'min_display': '600,000', 'max_display': "2,500,000 so'm"},
    'target-reklama': {'min_display': '600,000', 'max_display': "2,500,000 so'm"},
    'seo-geo-optimizatsiya': {'min_display': '1,500,000', 'max_display': "4,500,000 so'm/oy"},
    'telegram-mini-app': {'min_display': '1,500,000', 'max_display': "6,000,000 so'm"},
    'ai-agentlar': {'min_display': '2,000,000', 'max_display': "8,000,000 so'm"},
    'instagram-ai-bot': {'min_display': '1,000,000', 'max_display': "3,500,000 so'm"},
    'ai-video-reklama': {'min_display': '800,000', 'max_display': "3,000,000 so'm"},
    'korporativ-ai-rag': {'min_display': '4,000,000', 'max_display': "12,000,000 so'm"},
}

SERVICES_DATA = {
    'ai_content': {
        'key': 'ai_content',
        'title': 'AI Kontent Generatsiya',
        'icon': '🤖',
        'description': "Sun'iy intellekt yordamida SEO-optimallashtirilgan blog maqolalari va marketing kontentlari.",
        'features': [
            'Avtomatik blog postlar va maqolalar',
            'SEO kalit so\'zlar tahlili va integratsiyasi',
            'Telegram kanallarga avtomatik yuborish',
            'Ko\'p tilli kontent yaratish (Uz, Ru, En)'
        ],
        'price': '500,000 so\'m/oy dan',
        'full_description': "TrendoAI taklif etayotgan AI Kontent Generatsiya xizmati sizning biznesingiz uchun avtomatik, sifatli va SEO-optimallashtirilgan kontent yaratishga yordam beradi. Bizning tizim Google-ning eng so'nggi Gemini AI texnologiyasi asosida ishlaydi va o'zbek tilidagi eng mukammal, inson tomonidan yozishga o'xshash kontentni taqdim etadi.",
        'meta_desc': "AI yordamida professional blog va marketing kontentlari yaratish. TrendoAI AI-agentlari biznesingiz uchun 24/7 ishlaydi."
    },
    'telegram_bot': {
        'key': 'telegram_bot',
        'title': 'Telegram Botlar',
        'icon': '📱',
        'description': "Biznesingiz uchun murakkab funksional va foydalanuvchilarga qulay Telegram botlar.",
        'features': [
            'Telegram Mini App (Web App) yaratish',
            'To\'lov tizimlari (Click, Payme) integratsiyasi',
            'Boshqaruv paneli (Admin Panel)',
            'Mijozlar bazasi va statistika'
        ],
        'price': "300,000 - 3,000,000 so'm",
        'full_description': "Sizning biznes jarayonlaringizni avtomatlashtirish uchun murakkab va foydali Telegram botlarni ishlab chiqamiz. Savdo botlari, mijozlarni qo'llab-quvvatlash botlari, e-commerce Mini Applar va maxsus tizimlar - barchasini TrendoAI jamoasi taqdim etadi.",
        'meta_desc': "Telegram botlar va Mini Applar ishlab chiqish. Biznesingizni Telegram orqali avtomatlashtiring va savdoni oshiring."
    },
    'web_site': {
        'key': 'web_site',
        'title': 'Web Saytlar',
        'icon': '🌐',
        'description': "Zamonaviy, o'ta tez va SEO-optimallashtirilgan professional veb-saytlar.",
        'features': [
            'Landing Page (Bir sahifali sayt)',
            'Korporativ va brend saytlari',
            'E-commerce (Internet do\'konlar)',
            'Zamonaviy UI/UX va mobil moslashuv'
        ],
        'price': "500,000 - 3,000,000 so'm",
        'full_description': "Biz zamonaviy texnologiyalar (Next.js, React, Flask, Node.js) yordamida har qanday murakkablikdagi veb-saytlarni yaratamiz. Saytlarimiz tezligi, Google qidiruv tizimi uchun to'liq optimalligi va brendingizga mos dizayni bilan ajralib turadi.",
        'meta_desc': "Professional veb-saytlar yaratish. Landing page, korporativ saytlar va internet do'konlar. SEO va mobil adaptiv."
    },
    'ai_chatbot': {
        'key': 'ai_chatbot',
        'title': 'AI Chatbot Yaratish',
        'icon': '🧠',
        'description': "Mijozlaringizga sun'iy intellekt orqali 24/7 xizmat ko'rsatish tizimi.",
        'features': [
            'Intellektual javoblar (LLM asosida)',
            'Mavjud ma\'lumotlar bazasi bilan integratsiya',
            'Telegram, WhatsApp va Sayt uchun yagona bot',
            'Mijozlar bilan insondek muloqot'
        ],
        'price': "1,000,000 - 5,000,000 so'm",
        'full_description': "Mijozlaringiz bilan kechayu-kunduz muloqot qiladigan, ularning savollariga aniq va aqlli javob beradigan AI chatbotlarni yarating. Gemini yoki ChatGPT asosidagi ushbu tizimlar xodimlar xarajatini kamaytiradi va mijozlar talabiga tezkor javob beradi.",
        'meta_desc': "Aqlli AI Chatbotlar va virtual assistentlar yaratish. Biznesingiz uchun sun'iy intellektli mijozlar xizmati."
    },
    'smm': {
        'key': 'smm',
        'title': 'SMM Avtomatlashtirish',
        'icon': '📢',
        'description': "Ijtimoiy tarmoqlar uchun AI agentlar yordamida avtomatik boshqaruv.",
        'features': [
            'Postlarni AI yordamida rejalashtirish',
            'Kreativ rasm va matnlar generatsiyasi',
            'Avtomatik ijtimoiy tarmoq tahlili',
            'Kross-platforma posting (TG, FB, IG)'
        ],
        'price': '800,000 so\'m/oy dan',
        'full_description': "Ijtimoiy tarmoqlardagi faolligingizni aqlli avtomatlashtirish orqali yanada samarali qiling. Bizning AI tizimlarimiz trendlarni kuzatadi, matn yozadi va brendingiz uchun foydali auditoriyani jalb qilishga yordam beradi.",
        'meta_desc': "AI SMM avtomatlashtirish xizmatlari. Kontent yaratish va ijtimoiy tarmoqlarni avtomatik boshqarish."
    },
    'consulting': {
        'key': 'consulting',
        'title': 'IT Konsalting',
        'icon': '💡',
        'description': "Raqamli transformatsiya va sun'iy intellektni joriy qilish bo'yicha maslahatlar.",
        'features': [
            'Biznes jarayonlarni texnik audit qilish',
            'AI texnologiyalarini rejalashtirish',
            'Dasturiy mahsulotlar arxitekturasi',
            'Top-menejment uchun texnik treninglar'
        ],
        'price': '500,000 so\'m/soat dan',
        'full_description': "Sizning g'oyangizni qanday qilib texnologiya orqali amalga oshirish yoki mavjud tizimingizni qanday optimallashtirish bo'yicha professional maslahat beramiz. AI asrida biznesingizni yangi bosqichga olib chiqishda yo'l ko'rsatamiz.",
        'meta_desc': "Professional IT konsalting va AI audit xizmatlari. Biznesingizni raqamli transformatsiya qiling."
    },
    'crm_integration': {
        'key': 'crm_integration',
        'title': 'CRM Integratsiya',
        'icon': '⚙️',
        'description': "Sotuv jarayonlarini avtomatlashtirish va mijozlar bazasini tartibga solish.",
        'features': [
            'AmoCRM / Bitrix24 integratsiyasi',
            'Telegram botdan CRM ga lidlar tushishi',
            'Sotuv voronkalarini avtomatlashtirish',
            'Menejerlar faoliyatini nazorat qilish'
        ],
        'price': '2,000,000 so\'m',
        'full_description': "Biznesingizda tartib o'rnating! Buyurtmalarni Excel yoki daftarda emas, zamonaviy CRM tizimlarida yuriting. Biz sizning Telegram botingiz, saytingiz va Instagram sahifangizni yagona CRM bazasiga ulab beramiz. Har bir mijoz nazoratda bo'ladi.",
        'meta_desc': "CRM tizimlarini (AmoCRM, Bitrix24) joriy qilish va integratsiya xizmatlari. Biznes jarayonlarni avtomatlashtirish."
    },
    'voice_ai': {
        'key': 'voice_ai',
        'title': 'AI Ovozli Assistent',
        'icon': '📞',
        'description': "Call-markazlar o'rniga sun'iy intellekt asosidagi aqlli ovozli operatorlar.",
        'features': [
            'Kiruvchi qo\'ng\'iroqlarga javob berish',
            'Mijozlarga avtomatik qo\'ng\'iroq qilish (Cold calling)',
            'Inson ovozidan farq qilmaydigan muloqot',
            '24/7 ish tartibi'
        ],
        'price': '3,000,000 so\'m dan',
        'full_description': "Endi katta call-markaz ushlash shart emas. Bizning AI ovozli assistentlarimiz mijozlaringiz bilan xuddi insondek gaplashadi, savollarga javob beradi va buyurtma qabul qiladi. Bu xarajatlarni 70% ga qisqartiradi.",
        'meta_desc': "AI ovozli assistentlar va virtual call-markaz xizmatlari. Sun'iy intellekt orqali mijozlar bilan ovozli muloqot."
    },
    'marketplace_auto': {
        'key': 'marketplace_auto',
        'title': 'Marketpleys Avtomatlashtirish',
        'icon': '🛍️',
        'description': "Uzum va Wildberries da savdo qiluvchilar uchun maxsus botlar va dasturlar.",
        'features': [
            'Tovarlarni avtomatik yuklash',
            'Raqobatchilar narxini kuzatish',
            'Sotuvlar analitikasi (Bot orqali)',
            'Ombor qoldiqlarini boshqarish'
        ],
        'price': '1,500,000 so\'m',
        'full_description': "E-tijoratda vaqt bu pul. Uzum Market yoki Wildberries do'koningizni boshqarishni avtomatlashtiring. Bizning yechimlarimiz orqali siz narxlarni tezkor o'zgartirishingiz va kunlik foydani telefoningizdan kuzatib borishingiz mumkin.",
        'meta_desc': "Uzum va Wildberries marketpleyslari uchun avtomatlashtirish xizmatlari. Savdoni oshirish uchun maxsus dasturlar."
    },
    'data_analytics': {
        'key': 'data_analytics',
        'title': 'Data Analitika',
        'icon': '📊',
        'description': "Biznes ko'rsatkichlarini real vaqtda kuzatib borish uchun Dashboardlar.",
        'features': [
            'Sotuv va xarajatlar Dashboardi',
            'Telegram orqali kunlik hisobotlar',
            'Power BI / Google Data Studio integratsiyasi',
            'Marketing samaradorligi tahlili'
        ],
        'price': '2,500,000 so\'m',
        'full_description': "Raqamlarga asoslanib qaror qabul qiling. Biz sizning barcha ma'lumotlaringizni (Excel, CRM, 1C) yagona tushunarli Dashboardga yig'ib beramiz. Endi biznesingiz holatini bir qarashda tushunasiz.",
        'meta_desc': "Biznes uchun Data Analitika va Dashboardlar yaratish. Power BI va Google Data Studio xizmatlari."
    },
    'seo-geo-optimizatsiya': {
        'key': 'seo-geo-optimizatsiya',
        'title': 'SEO va GEO (AI-Qidiruv) Optimizatsiya',
        'icon': '🔍',
        'description': "Saytingizni Google, Yandex TOP-10 hamda ChatGPT va Gemini AI javoblariga chiqarish xizmati.",
        'features': [
            'To\'liq texnik SEO audit va tezlik optimizatsiyasi',
            'O\'zbek va rus tillarida semantik kalit so\'zlar strategiyasi',
            'GEO: ChatGPT, Gemini va Google AI Overviews uchun optimizatsiya',
            'Schema.org (JSON-LD), Google Maps va Local SEO sozlash'
        ],
        'price': "1,500,000 so'm/oy dan",
        'full_description': "Reklamaga har oy katta mablag' sarflamasdan barqaror organik mijozlar oqimini yarating. TrendoAI klassik Google va Yandex SEO bilan birga zamonaviy GEO (Generative Engine Optimization) texnologiyasini qo'llaydi — natijada biznesingiz nafaqat qidiruv tizimlari TOP-10 da, balki ChatGPT, Gemini va Perplexity tavsiyalarida ham ko'rinadi.",
        'meta_desc': "O'zbekistonda professional SEO va GEO (AI-qidiruv) optimizatsiya xizmati. Saytni Google TOP-10 va AI javoblariga chiqarish."
    },
    'telegram-mini-app': {
        'key': 'telegram-mini-app',
        'title': 'Telegram Mini App (TMA) Yaratish',
        'icon': '📲',
        'description': "Telegram ichida ishlaydigan to'liq internet-do'kon, yetkazib berish va bron qilish ilovalari.",
        'features': [
            'Telegram ichida tezkor Web App (mobil ilova o\'rnini bosadi)',
            'Payme, Click va Uzum Nasiya to\'lov integratsiyasi',
            'Katalog, savat, buyurtma kuzatuvi va push-bildirishnomalar',
            'CRM, ombor va admin panel bilan to\'liq sinxronizatsiya'
        ],
        'price': "1,500,000 - 6,000,000 so'm",
        'full_description': "Mijozlaringizga App Store yoki Play Market'dan ilova yuklatish shart emas. Telegram Mini App (TMA) orqali ular to'g'ridan-to'g'ri Telegram ichida mahsulot tanlaydi, savatga qo'shadi va Payme/Click orqali to'lov qiladi. Restoranlar, internet-do'konlar, klinikalar va xizmat ko'rsatish bizneslari uchun eng tejamkor va yuqori konversiyali yechim.",
        'meta_desc': "Telegram Mini App (TMA) yaratish xizmati. Telegram ichida internet-do'kon, Payme/Click to'lov va CRM integratsiyasi."
    },
    'ai-agentlar': {
        'key': 'ai-agentlar',
        'title': 'AI-Agentlar va Biznes Avtomatlashtirish',
        'icon': '⚡',
        'description': "n8n, Make va maxsus AI-agentlar yordamida sotuv, hujjat va kundalik jarayonlarni to'liq avtomatlashtirish.",
        'features': [
            'Mustaqil qaror qabul qiluvchi avtonom AI-agentlar',
            'n8n / Make orqali CRM, 1C, Google Sheets va Telegram bog\'lash',
            'Lidlarni avtomatik saralash, baholash va menejerga uzatish',
            'Avtomatik hisobotlar, shartnoma va bildirishnomalar generatsiyasi'
        ],
        'price': "2,000,000 - 8,000,000 so'm",
        'full_description': "Oddiy chatbotdan keyingi bosqich — mustaqil AI-agentlar. Ular nafaqat mijozga javob beradi, balki CRM'ga ma'lumot kiritadi, 1C dan qoldiq tekshiradi, Google Sheets'ni yangilaydi va rahbarga kunlik tahlil yuboradi. Rutina ishlarni 80% gacha qisqartiring va jamoangizni asosiy strategik vazifalarga yo'naltiring.",
        'meta_desc': "Biznes uchun AI-agentlar yaratish va n8n/Make orqali jarayonlarni avtomatlashtirish. CRM, Telegram va 1C integratsiyasi."
    },
    'instagram-ai-bot': {
        'key': 'instagram-ai-bot',
        'title': 'Instagram Direct & WhatsApp AI Sotuv Boti',
        'icon': '💬',
        'description': "Instagram kommentariya, Direct va WhatsApp xabarlariga soniyalar ichida javob beruvchi AI sotuvchi.",
        'features': [
            'Reels va post kommentariyalariga avto-javob + Direct\'ga yozish',
            'Mijoz savollariga mahsulot katalogi asosida aqlli AI maslahat',
            'Telefon raqam va buyurtmalarni avtomatik yig\'ib CRM\'ga yuborish',
            '24/7 uzluksiz ishlash — targetdan kelgan hech bir lid yo\'qolmaydi'
        ],
        'price': "1,000,000 - 3,500,000 so'm",
        'full_description': "Instagram target reklamasiga pul tikib, Direct'ga kech javob berish sabab mijoz yo'qotmang. Bizning AI sotuv botimiz kommentariyaga '+' yoki narx so'ragan har bir foydalanuvchiga 5 soniya ichida Direct'da shaxsiy taklif yuboradi, mahsulot tanlashda yordam beradi va tayyor buyurtmani menejeringizga uzatadi.",
        'meta_desc': "Instagram Direct va WhatsApp uchun AI sotuv boti. Kommentariyaga avto-javob, 24/7 mijozlarga xizmat va CRM integratsiyasi."
    },
    'target-reklama': {
        'key': 'target-reklama',
        'title': 'Target Reklama + Meta CAPI',
        'icon': '🎯',
        'description': "Instagram va Facebook'da Meta Conversions API (CAPI) va AI kreativlar bilan natijali target reklama.",
        'features': [
            'Facebook va Instagram Ads strategiyasi va aniq auditoriya tanlash',
            'Meta Pixel + Server-side Conversions API (CAPI) professional sozlash',
            'AI yordamida yuqori CTR beruvchi kreativ va matnlarni A/B test qilish',
            'CRM bilan bog\'langan real ROI va haftalik tahliliy hisobotlar'
        ],
        'price': "600,000 - 2,500,000 so'm/oy",
        'full_description': "Shunchaki klik va layklar emas, balki aniq buyurtma va sotuv olib keladigan target reklama. TrendoAI jamoasi reklama kabinetingizni Meta Pixel va server-side Conversions API (CAPI) orqali to'g'ri optimallashtiradi, har bir sarflangan dollarning natijasini CRM'da aniq hisoblaydi.",
        'meta_desc': "O'zbekistonda professional target reklama xizmati. Instagram/Facebook Ads, Meta Pixel, CAPI sozlash va sotuvni oshirish."
    },
    'ai-video-reklama': {
        'key': 'ai-video-reklama',
        'title': 'AI Video, Avatar va Reklama Kreativlari',
        'icon': '🎬',
        'description': "Reels, Shorts, target reklama va marketpleyslar uchun zamonaviy AI video va brend avatarlari.",
        'features': [
            'Brendingiz uchun realistik AI-avatar spiker yaratish',
            'O\'zbek, rus va ingliz tillarida sifatli AI dublyaj va subtitr',
            'Instagram Reels, YouTube Shorts va target uchun UGC video kreativlar',
            'Uzum Market va Wildberries mahsulot kartochkalari uchun video-taqdimot'
        ],
        'price': "800,000 so'm dan",
        'full_description': "Studiyaga katta byudjet va ko'p vaqt sarflamasdan haftasiga o'nlab sifatli reklama videolarini ishlab chiqaring. Zamonaviy generativ AI texnologiyalari yordamida mahsulotingizni jozibador ko'rsatuvchi video-roliklar, AI-avatarli taqdimotlar va ko'p tilli reklama kreativlarini tez va hamyonbop narxda tayyorlaymiz.",
        'meta_desc': "AI video reklama, brend avatar va UGC kreativlar yaratish xizmati. Reels, target va Uzum/Wildberries uchun zamonaviy videolar."
    },
    'korporativ-ai-rag': {
        'key': 'korporativ-ai-rag',
        'title': 'Korporativ AI Bilimlar Bazasi (RAG)',
        'icon': '🏢',
        'description': "Kompaniya hujjatlari, reglament va narxnomalari asosida ishlovchi xavfsiz ichki AI yordamchi.",
        'features': [
            'PDF, Word, Excel, 1C va ichki nizomlar asosida aniq javoblar (RAG)',
            'Ma\'lumotlar maxfiyligi — kompaniya ma\'lumotlari tashqariga chiqmaydi',
            'Yangi xodimlarni tez o\'qitish (Onboarding) va HR/yuridik ko\'mak',
            'Web-portal yoki yopiq Telegram bot orqali xodimlar kirish huquqi'
        ],
        'price': "4,000,000 so'm dan",
        'full_description': "Katta kompaniyalarda xodimlar kerakli reglament, shartnoma shabloni yoki narxnomani izlashga har kuni soatlab vaqt yo'qotadi. Korporativ RAG (Retrieval-Augmented Generation) tizimi sizning barcha ichki hujjatlaringizni o'rganadi va xodimlarga bir necha soniyada manbasi ko'rsatilgan aniq javob beradi.",
        'meta_desc': "Kompaniyalar uchun xavfsiz korporativ AI bilimlar bazasi (Private RAG). Hujjatlar bilan ishlovchi sun'iy intellekt tizimi."
    },
}

SERVICE_FAQS = {
    'seo-geo-optimizatsiya': [
        {
            'q': "SEO va GEO (AI-qidiruv) optimizatsiya qancha vaqtda natija beradi?",
            'a': "Texnik xatolar tuzatilgach dastlabki o'sish 3–6 haftada seziladi. Barqaror Google TOP-10 va ChatGPT/Gemini tavsiyalariga chiqish odatda 2–4 oy davom etadi."
        },
        {
            'q': "GEO optimizatsiya oddiy SEO'dan nimasi bilan farq qiladi?",
            'a': "Oddiy SEO faqat Google va Yandex qidiruviga qaratilgan bo'lsa, GEO saytingiz strukturasini, Schema.org ma'lumotlarini va ekspert kontentini ChatGPT, Gemini hamda Google AI Overviews kabi sun'iy intellekt tizimlari sizni tavsiya qiladigan tarzda moslashtiradi."
        },
        {
            'q': "SEO xizmati narxiga nimalar kiradi?",
            'a': "To'liq texnik audit, raqobatchilar tahlili, o'zbek va rus tillarida kalit so'zlar yig'ish, meta-teglar va JSON-LD sozlash, SEO maqolalar rejasi va oylik Search Console hisobotlari kiradi."
        },
    ],
    'telegram-mini-app': [
        {
            'q': "Telegram Mini App mobil ilovadan nimasi bilan afzal?",
            'a': "Mijoz App Store yoki Play Market'dan hech narsa yuklab olishi shart emas — Telegram ichida 1 soniyada ochiladi. Ishlab chiqish narxi esa iOS/Android ilovadan 3–5 barobar arzon."
        },
        {
            'q': "Telegram Mini App ichida Payme va Click orqali to'lov qilsa bo'ladimi?",
            'a': "Ha, Payme, Click, Uzum Bank va naqd to'lov usullari to'liq integratsiya qilinadi, buyurtmalar esa admin panel va Telegram guruhga avtomatik tushadi."
        },
        {
            'q': "Telegram Mini App necha kunda tayyor bo'ladi?",
            'a': "Standart internet-do'kon yoki katalog TMA 7–14 kun ichida tayyorlanadi. Murakkab CRM/1C integratsiyali tizimlar 2–4 hafta oladi."
        },
    ],
    'ai-agentlar': [
        {
            'q': "AI-agent oddiy chatbotdan nimasi bilan farq qiladi?",
            'a': "Oddiy chatbot faqat matnli javob beradi. AI-agent esa mustaqil harakat qiladi: CRM'da bitim ochadi, Google Sheets yoki 1C'ni yangilaydi, hisob-faktura yuboradi va menejerga tayyor xulosa chiqaradi."
        },
        {
            'q': "Qaysi tizimlar bilan AI-agentlarni ulash mumkin?",
            'a': "AmoCRM, Bitrix24, Telegram, Instagram, WhatsApp, 1C, Google Workspace, Notion, PostgreSQL va API'si bor har qanday biznes dasturi bilan n8n yoki maxsus kod orqali ulaymiz."
        },
    ],
    'instagram-ai-bot': [
        {
            'q': "Instagram AI bot akkaunt bloklanishiga olib kelmaydimi?",
            'a': "Yo'q. Biz faqat rasmiy Meta Graph API orqali ishlaymiz, shuning uchun Instagram qoidalariga 100% mos va akkauntingiz uchun mutlaqo xavfsiz."
        },
        {
            'q': "Bot o'zbek tilida (lotin va kirill) hamda rus tilida javob bera oladimi?",
            'a': "Ha, AI bot mijoz qaysi tilda yozsa (o'zbek lotin, kirill, rus yoki ingliz tilida), aynan o'sha tilda tabiiy va savodli javob beradi."
        },
    ],
    'target-reklama': [
        {
            'q': "Meta Conversions API (CAPI) nima uchun kerak?",
            'a': "Oddiy brauzer Pixel'i iOS cheklovlari va ad-blockerlar sabab 30–40% konversiyani yo'qotadi. Server-side CAPI barcha lid va xaridlarni Meta'ga aniq uzatib, reklama narxini (CPL) pasaytiradi."
        },
        {
            'q': "Reklama byudjeti xizmat narxiga kiradimi?",
            'a': "Yo'q, reklama byudjeti to'g'ridan-to'g'ri sizning Meta Ads kabinetingizdan sarflanadi. Biz strategiya, kreativlar, CAPI sozlash va doimiy optimizatsiya uchun xizmat haqi olamiz."
        },
    ],
    'ai-video-reklama': [
        {
            'q': "AI-avatar bilan video tayyorlash uchun suratga tushish kerakmi?",
            'a': "Istasangiz o'zingizning 2 daqiqalik videongiz asosida shaxsiy raqamli egizagingizni (AI-avatar) yaratamiz yoki brendingizga mos tayyor virtual spikerdan foydalanamiz."
        },
        {
            'q': "Bitta AI reklama videosi qancha vaqtda tayyor bo'ladi?",
            'a': "Ssenariy tasdiqlangach 1–3 ish kunida tayyor montaj, subtitr va ovozlashtirish bilan topshiriladi."
        },
    ],
    'korporativ-ai-rag': [
        {
            'q': "Kompaniya maxfiy hujjatlari ChatGPT yoki boshqa modellarni o'qitishga ketib qolmaydimi?",
            'a': "Yo'q. Korporativ API va izolyatsiya qilingan vektor bazadan foydalaniladi — ma'lumotlaringiz uchinchi tomon modellarini o'qitishda ishlatilmaydi va faqat sizning serveringizda saqlanadi."
        },
        {
            'q': "Qaysi formatdagi hujjatlarni yuklash mumkin?",
            'a': "PDF, Word (.docx), Excel (.xlsx), Google Docs, Notion sahifalari, HTML hamda ichki ma'lumotlar bazalarini ulash mumkin."
        },
    ],
}


SERVICE_I18N_PREFIX = {
    'seo-geo-optimizatsiya': 'ms_seo_geo',
    'telegram-mini-app': 'ms_tma',
    'ai-agentlar': 'ms_ai_agents',
    'instagram-ai-bot': 'ms_ig_bot',
    'target-reklama': 'ms_target_capi',
    'ai-video-reklama': 'ms_ai_video',
    'korporativ-ai-rag': 'ms_corp_rag',
}


def get_service_faqs(service):
    """Xizmat uchun maxsus yoki standart SEO FAQ ro'yxatini qaytaradi."""
    custom = SERVICE_FAQS.get(service.slug)
    if custom:
        return custom
    return [
        {
            'q': f"{service.title} xizmati narxi qancha?",
            'a': f"Boshlang'ich narx: {service.price or 'kelishuv asosida'}. Aniq smeta bepul konsultatsiya va texnik topshiriqdan so'ng belgilanadi."
        },
        {
            'q': f"{service.title} loyihasi qancha vaqtda tayyor bo'ladi?",
            'a': "Loyiha murakkabligiga qarab o'rtacha 5 kundan 3 haftagacha vaqt oladi. Har bir bosqichda sizga oraliq natijalar ko'rsatib boriladi."
        },
        {
            'q': "Loyiha topshirilgandan keyin texnik qo'llab-quvvatlash bormi?",
            'a': "Ha, TrendoAI barcha loyihalar uchun 1 oylik bepul kafolat va undan keyin oylik texnik qo'llab-quvvatlash xizmatini taqdim etadi."
        },
    ]

@web_bp.route('/services')
def services():
    """Legacy xizmatlar URL'ini bosh sahifaga yo'naltirish"""
    return redirect(url_for('web.index'), code=301)

@web_bp.route('/services/<service_key>')
def service_detail(service_key):
    """Xizmat batafsil sahifasi"""
    service = Service.query.filter_by(slug=service_key).first_or_404()

    category_map = {
        'web_site': 'web',
        'seo-geo-optimizatsiya': 'web',
        'telegram_bot': 'bot',
        'telegram-mini-app': 'bot',
        'instagram-ai-bot': 'bot',
        'smm': 'smm',
        'target-reklama': 'smm',
        'ai-video-reklama': 'smm',
        'design': 'design',
        'ai': 'ai',
        'ai-agentlar': 'ai',
        'korporativ-ai-rag': 'ai',
    }
    cat = category_map.get(service.slug)
    if not cat:
        if 'bot' in service.slug or 'telegram' in service.slug:
            cat = 'bot'
        elif 'ai' in service.slug:
            cat = 'ai'

    related_portfolio = []
    if cat:
        from services.seed_portfolio import resolve_portfolio_image
        raw_related = (
            Portfolio.query.filter_by(category=cat, is_published=True)
            .order_by(Portfolio.is_featured.desc(), Portfolio.created_at.desc())
            .limit(3)
            .all()
        )
        for p in raw_related:
            related_portfolio.append({
                'title': p.title,
                'slug': p.slug,
                'description': p.description,
                'results': p.result,
                'image_url': resolve_portfolio_image(p.title, p.image_url, p.category),
            })

    all_services = Service.query.filter_by(is_active=True).order_by(Service.order.asc()).all()
    pricing = PUBLIC_SERVICE_PRICING.get(service.slug)
    public_price = (
        f"{pricing['min_display']} - {pricing['max_display']}"
        if pricing
        else service.price
    )
    service_faqs = get_service_faqs(service)
    service_i18n_prefix = SERVICE_I18N_PREFIX.get(service.slug, '')

    return render_template('service_detail.html',
                           service=service,
                           related_portfolio=related_portfolio,
                           services=all_services,
                           public_price=public_price,
                           service_faqs=service_faqs,
                           service_i18n_prefix=service_i18n_prefix)
