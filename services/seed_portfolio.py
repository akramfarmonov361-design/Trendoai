"""
Desktopdagi loyihalarni Trendo AI Portfolio bazasiga avtomatik joylash va yangilash xizmati.
Barcha rasmlar Meta Ads (1:1 va 16:9) standartlariga moslangan Premium HD formatda.
"""
from extensions import db
from models.portfolio import Portfolio
from utils.logger import setup_logger
logger = setup_logger("seed_portfolio")


PROJECTS_DATA = [
    {
        'title': 'Optombazar.uz - O\'zbekistondagi Yirik B2B Ulgurji Savdo Platformasi',
        'category': 'web',
        'emoji': '🏬',
        'technologies': 'Next.js 14, TypeScript, Prisma, PostgreSQL, Docker, TailwindCSS, Caddy',
        'price': '15,000,000 UZS',
        'client_name': 'Optombazar B2B Group',
        'image_url': '/static/img/portfolio/optombazar.webp',
        'description': 'Katta ulgurji savdo korxonalari va do\'konlar uchun avtomatlashtirilgan ko\'p omborli B2B marketplace platformasi.',
        'problem': 'Ulgurji savdogarlar va do\'kon egalari o\'rtasida tovarlarni buyurtma qilish, hisob-kitob va yetkazib berish jarayonlari qo\'lda (qog\'oz va telefon orqali) boshqarilar edi.',
        'solution': 'To\'liq avtomatlashtirilgan ko\'p omborli, tannarx va ulgurji narxlar kalkulyatori, mijozlar shaxsiy kabineti va buyurtma boshqaruviga ega zamonaviy B2B platforma ishlab chiqildi.',
        'result': 'Buyurtmalarni qabul qilish vaqti 75% ga qisqardi, savdo aylanmasi 3.5 barobarga oshdi.',
        'features': 'Ko\'p omborli inventar, B2B shaxsiy kabinet, Ulgurji narxlar tizimi, Eksport/Import Excel, Tezkor qidiruv'
    },
    {
        'title': 'Quiz Video Generator AI - Shorts, Reels va TikTok uchun Avtomatik Video Generator',
        'category': 'ai',
        'emoji': '🎬',
        'technologies': 'Vite, TypeScript, React, Gemini AI, Canvas 2D, WebAudio API, Node.js',
        'price': '6,000,000 UZS',
        'client_name': 'Media & SMM Agentliklari',
        'image_url': '/static/img/portfolio/quiz-video-generator.webp',
        'description': 'TikTok, YouTube Shorts va Instagram Reels uchun savol-javob (quiz) formatidagi videolarni bir necha soniyada avtomatik yasab beruvchi AI stansiyasi.',
        'problem': 'SMM mutaxassislari va blogerlar har kuni TikTok va YouTube Shorts uchun savol-javob (quiz) videolarini qo\'lda montaj qilishga 3-4 soatlab vaqt sarflar edi.',
        'solution': 'Sun\'iy intellekt yordamida matnli savollarni bir necha soniyada musiqali, animatsiyali va ovozli vertikal 9:16 videolarga aylantirib beruvchi generator yaratildi.',
        'result': 'Kuniga 50+ gacha professional video yaratish imkoniyati paydo bo\'ldi, montaj xarajatlari 90% ga kamaydi.',
        'features': 'AI matn generatsiya, 9:16 vertikal format, Dinamik taymer, Fon musiqasi, Ovozli diktor, 1080p eksport'
    },
    {
        'title': 'Veo Video Generator AI - Google Veo asosidagi Video Ishlab Chiqarish Stansiyasi',
        'category': 'ai',
        'emoji': '🎥',
        'technologies': 'React 19, TypeScript, Vite 6, Express 4, Google Vertex AI (Veo 3.1 & Gemini Omni), FFmpeg',
        'price': '12,000,000 UZS',
        'client_name': 'Reklama va Media Studiyalari',
        'image_url': '/static/img/portfolio/viral-video.webp',
        'video_url': '/static/videos/veo-video-generator-demo.mp4',
        'description': 'Google Vertex AI (Veo 3.1 va Gemini Omni) yordamida matn yoki birinchi kadr rasmidan 6 xil uslubda, 16:9, 9:16 va 1:1 formatlarda 56 soniyagacha (7x8s) yaxlit video yaratuvchi veb-studiya.',
        'problem': 'Reklama va media studiyalar uchun yuqori sifatli video lavhalar, kadrlar ulanishi va ovozli sahnalarni suratga olish qimmat hamda uzoq vaqt olardi.',
        'solution': 'Veo 3.1 model zanjiri, ovozli Gemini Omni (Interactions API), Gemini 4 Argon prompt boyitish, Image-to-Video va FFmpeg avto-montajga ega studiya qurildi.',
        'result': 'Video ishlab chiqarish xarajatlari 80% ga qisqarib, bir nechta klipli tayyor hikoyalarni daqiqalar ichida generatsiya qilish yo\'lga qo\'yildi.',
        'features': 'Veo 3.1 & Gemini Omni (ovozli), 6 uslub & 3 format (9:16, 16:9, 1:1), Image-to-Video kadr ulash, 7 klipgacha (56s) storyboard'
    },
    {
        'title': 'Insta-Dub UZ - Sun\'iy Intellekt Video Dublyaj va Ovozlashtirish Platformasi',
        'category': 'ai',
        'emoji': '🎙️',
        'technologies': 'Python, Whisper AI, ElevenLabs, PyTorch, MoviePy, Flask',
        'price': '8,000,000 UZS',
        'client_name': 'Online Ta\'lim va Dublyaj Studiyalari',
        'image_url': '/static/img/portfolio/instadubuz.webp',
        'description': 'Xorijiy videolarni bir necha daqiqada o\'zbek tiliga tabiiy ovoz bilan professional dublyaj qiluvchi AI tizimi.',
        'problem': 'Xorijiy (ingliz, rus, turk) videolarni o\'zbek tiliga tarjima qilish va dublyaj qilish uchun qimmatbaho aktyorlar va studiyalar kerak edi.',
        'solution': 'Whisper orqali ovozdan matnga o\'tkazish, Gemini orqali professional tarjima va neyron ovozlar yordamida lab harakatiga mos (lip-sync) dublyaj qiluvchi platforma qurildi.',
        'result': '1 soatlik video 5 daqiqada o\'zbekcha ovozlashtirildi, dublyaj xarajatlari 15 barobarga arzonlashdi.',
        'features': 'Ko\'p tilli tarjima, Haqiqiy inson ovozi klonlash, Subtitrlar avtomatik generatsiyasi, Lip-sync moslashtirish'
    },
    {
        'title': 'Luxe Core - Premium Kiyim va Aksessuarlar E-Commerce Brend Do\'koni',
        'category': 'web',
        'emoji': '💎',
        'technologies': 'Next.js, TailwindCSS, PostgreSQL, Stripe, Payme, Click, Cloudinary',
        'price': '9,000,000 UZS',
        'client_name': 'Luxe Core Fashion Brand',
        'image_url': '/static/img/portfolio/luxe-core.webp',
        'description': 'Zamonaviy moda brendlari uchun premium dizaynga va qulay xarid imkoniyatlariga ega onlayn butik do\'koni.',
        'problem': 'Premium brend uchun oddiy shablon do\'konlar to\'g\'ri kelmas, mijozlar uchun yuqori darajadagi minimalist va tezkor onlayn xarid tajribasi talab etilar edi.',
        'solution': 'Apple uslubidagi minimalist dizayn, 3D mahsulot ko\'rish, o\'lchamlar bo\'yicha tavsiyalar va bir bosishda to\'lov tizimiga ega onlayn butik yaratildi.',
        'result': 'Sayt konversiyasi 4.2% ga yetdi, o\'rtacha xarid cheki 40% ga oshdi.',
        'features': 'Minimalist Premium UI, 3D mahsulot prevyu, Payme & Click to\'lovlari, Telegramga buyurtma xabarlari'
    },
    {
        'title': 'Futbol-Xabar - Avtomatlashtirilgan Jonli Futbol Yangiliklari va Natijalar Portali',
        'category': 'web',
        'emoji': '⚽',
        'technologies': 'Python, Flask, Football-Data API, Telegram Bot API, Redis',
        'price': '5,000,000 UZS',
        'client_name': 'Sport Media & Fan Klublar',
        'image_url': '/static/img/portfolio/futbol-xabar.webp',
        'description': 'Dunyodagi eng sara futbol ligalari yangiliklari va o\'yinlar natijalarini real vaqtda avtomatik nashr qiluvchi sport portali.',
        'problem': 'Futbol o\'yinlari natijalari, transferlar va yangiliklarni sayt va kanallarga doimiy ravishda inson omili orqali qo\'lda yozib borish sekin va qimmat edi.',
        'solution': 'Dunyo bo\'yicha 50+ ligalarni jonli kuzatib, gollar va natijalarni avtomatik tarzda tahliliy maqola qilib sayt va Telegramga chiqaruvchi bot va portal qurildi.',
        'result': 'Kunlik 30 000+ faol o\'quvchi jalb qilindi, yangiliklar e\'lon qilinish tezligi 15 soniyaga tushdi.',
        'features': 'Jonli hisoblar (Live Score), AI tahlil maqolalari, Avtomatik Telegram postlar, Match Center'
    },
    {
        'title': 'Uzum Tezkor Integratsiya - Restoranlar uchun Yetkazib Berish va Buyurtma Hubi',
        'category': 'bot',
        'emoji': '🛵',
        'technologies': 'Node.js, Telegraf Wizard FSM, Vercel Serverless, PostgreSQL, Google Sheets Webhook',
        'price': '7,500,000 UZS',
        'client_name': 'Logistika & Tezkor Kuryer HR Tarmoqlari',
        'image_url': '/static/img/portfolio/uzum-tezkor.webp',
        'video_url': '/static/videos/uzum-tezkor-demo.mp4',
        'description': 'Tezkor Kuryer referal va HR onboarding Telegram boti (@Uzumtezkorishbot): nomzodlardan 5 bosqichli ma\'lumot yig\'adi, PostgreSQL va Google Sheets ga yozadi hamda kunlik trening eslatmalarini yuboradi.',
        'problem': 'Kuniga yuzlab kuryer nomzodlarining ism, transport turi, shahar, telefon va trening sanasini qo\'lda yig\'ish HR menejerlarni band qilar edi.',
        'solution': 'Vercel Serverless va Telegraf FSM asosida 24/7 ishlovchi 5 qadamli Telegram onboarding boti, admin xabarnomalari va Vercel Cron eslatmalari qurildi.',
        'result': 'Kuryerlarni ro\'yxatdan o\'tkazish to\'liq avtomatlashdi, ma\'lumotlar real vaqtda PostgreSQL va Google Sheets ga tushadi.',
        'features': '5 bosqichli Telegram FSM, Google Sheets webhook sinxron, Vercel Cron trening eslatmasi, Admin tezkor bildirishnomalari'
    },
    {
        'title': 'Real-Smart AI - Biznes Jarayonlarini Tahlil Qiluvchi va Optimallashtiruvchi AI Platforma',
        'category': 'ai',
        'emoji': '🧠',
        'technologies': 'Python, Gemini Pro, Pandas, Streamlit, PostgreSQL, FastAPI',
        'price': '14,000,000 UZS',
        'client_name': 'Kompaniya Direktorlari va Tahlilchilar',
        'image_url': '/static/img/portfolio/real-smart-ai.webp',
        'description': 'Katta hajmdagi korporativ ma\'lumotlar, savdo va moliyaviy hisobotlarni tahlil qilib, o\'sish strategiyalarini beruvchi AI analitik platformasi.',
        'problem': 'Kompaniya rahbarlari o\'nlab Excel jadvallari va hisobotlardan xulosalar chiqarishga kunlab vaqt yo\'qotar edi.',
        'solution': 'Katta hajmdagi moliyaviy va savdo ma\'lumotlarini 1 soniyada tahlil qilib, o\'sish nuqtalarini, kamchiliklarni va kelgusi oy prognozini beruvchi AI tahlilchi yaratildi.',
        'result': 'Moliyaviy xatoliklar 35% ga kamaydi, strategik qarorlar qabul qilish 5 barobar tezlashdi.',
        'features': 'Tabiiy tilda ma\'lumotlar bilan suhbat (Chat with Data), Moliyaviy prognozlash, Avtomatik PDF hisobotlar'
    },
    {
        'title': 'Ismlar Ma\'nosi AI - Sun\'iy Intellekt Ismlar va Shaxsiyat Tahlili Boti',
        'category': 'bot',
        'emoji': '📜',
        'technologies': 'React, TypeScript, Gemini AI, Firebase, PostgreSQL, Name-Art Studio',
        'price': '5,500,000 UZS',
        'client_name': 'Ommaviy Media, Blogerlar va Telegram Kanallar',
        'image_url': '/static/img/portfolio/ismlar-manosi-ai.webp',
        'video_url': '/static/videos/ismlar-manosi-ai-demo.mp4',
        'description': 'Ismlar ma\'nosi, kelib chiqishi va shaxsiy tavsifi bo\'yicha sun\'iy intellekt yordamida audio, badiiy tasvir (10 xil name-art uslubi) va TikTok uslubidagi subtitrli qisqa video yaratuvchi AI studiya.',
        'problem': 'Media sahifalar va Telegram kanallar har bir ism uchun alohida dizayn, diktor ovozi va video montaj qilishga ko\'p vaqt sarflar edi.',
        'solution': 'Gemini AI ssenariy, neyron diktor ovozi, 10 xil badiiy ism tasviri va avtomatik subtitr sinxronizatsiyasiga ega kreditli SaaS video generator qurildi.',
        'result': 'Reels/Shorts/TikTok uchun virusli ism videolari bir necha soniyada tayyorlanib, organik ko\'rishlar va obunachilar keskin oshdi.',
        'features': '10 xil AI Name-Art uslubi, TikTok uslubida subtitrlar, Gemini ovoz va ssenariy, Kreditlar va bulutli saqlash'
    },
    {
        'title': 'JonGiyoh.uz - Tabiiy Giyohlar va Shifobaxsh Mahsulotlar Platformasi',
        'category': 'web',
        'emoji': '🌿',
        'technologies': 'React, TailwindCSS, Vercel, Node.js, Telegram Bot',
        'price': '8,000,000 UZS',
        'client_name': 'JonGiyoh Brand & Shifobaxsh Giyohlar',
        'image_url': '/static/img/portfolio/jongiyoh.webp',
        'description': 'O\'zbekistondagi tabiiy giyohlar, damlamalar va shifobaxsh mahsulotlarni onlayn xarid qilish uchun qulay e-commerce platformasi.',
        'problem': 'Shifobaxsh giyohlar va tabiiy mahsulotlar xaridorlari uchun aniq qo\'llanma, qabul qilish me\'yorlari va ishonchli onlayn yetkazib berish tizimi yo\'q edi.',
        'solution': 'Har bir giyohning xususiyatlari, xalq tabobati tavsiyalari, savat va bir tugmada buyurtma qilish imkoniyatiga ega minimalist dizaynli veb-do\'kon yaratildi.',
        'result': 'Mijozlar ishonchi 85% ga oshdi, onlayn buyurtmalar hajmi 3 barobar o\'sdi.',
        'features': 'Mahsulotlar katalogi, Shifobaxsh damlamalar qo\'llanmasi, Telegramga tezkor buyurtma, Mobil moslashuvchan dizayn'
    },
    {
        'title': 'Paketshop.uz Assistant (Malika) - Qadoqlash Mahsulotlari uchun AI Sotuvchi',
        'category': 'ai',
        'emoji': '🛍️',
        'technologies': 'TypeScript, Vite, Gemini Live AI, WebAudio, Node.js',
        'price': '7,000,000 UZS',
        'client_name': 'Paketshop.uz Ulgurji Savdo',
        'image_url': '/static/img/portfolio/paketshop-assistent.webp',
        'video_url': '/static/videos/paketshop-malika-demo.mp4',
        'description': 'Paketshop.uz mijozlari uchun qadoq o\'lchamlari, narxlar va buyurtmalarni real vaqtda ovozli va matnli qabul qiluvchi AI sotuvchi assistenti.',
        'problem': 'Ulgurji qadoq va paketlar bo\'yicha mijozlar kuniga yuzlab bir xil savollar (o\'lcham, mikron, narx) bilan operatorlarni band qilar edi.',
        'solution': 'Gemini sun\'iy intellekti asosida mijozlarga do\'stona tarzda (Malika) qadoq turlarini tavsiya qiluvchi va hisob-kitob qilib beruvchi AI assistent ishga tushirildi.',
        'result': 'Operatorlar yuki 70% ga qisqardi, tungi va dam olish kunlaridagi sotuvlar 50% ga oshdi.',
        'features': 'Real-vaqt AI suhbat, O\'lcham va mikron kalkulyatori, Ovozli diktor, Savatga avto-qo\'shish'
    },
    {
        'title': 'Mijoz Topar (Company Contact Finder) - B2B Sotuvlar uchun Kontaktlar Bazasi AI',
        'category': 'ai',
        'emoji': '🎯',
        'technologies': 'Next.js 14, TypeScript, Prisma, Google Maps API, PostgreSQL',
        'price': '11,000,000 UZS',
        'client_name': 'B2B Kompaniyalar va Sotuv Bo\'limlari',
        'image_url': '/static/img/portfolio/mijoz-topar.webp',
        'description': 'Google va ochiq manbalardan real kompaniyalarning telefon, email, manzil va rahbarlar kontaktlarini bir zumda topib beruvchi AI skaner.',
        'problem': 'Sotuv bo\'limlari sovuq qo\'ng\'iroqlar uchun yangi mijozlar kontaktlarini qo\'lda soatlab qidirib, eskirgan va yaroqsiz raqamlarga vaqt yo\'qotar edi.',
        'solution': 'Soha va hudud bo\'yicha faol kompaniyalarni skanerlab, tozalangan telefon, email va Telegram profillarini Excel formatida beruvchi B2B qidiruv tizimi yaratildi.',
        'result': 'Lid yig\'ish vaqti 10 barobarga tezlashdi, sotuvchilar konversiyasi 45% ga oshdi.',
        'features': 'Avtomatik B2B skaner, Excel/CSV eksport, Dublikatlarni tozalash, Telegram kontaktlar filtri'
    },
    {
        'title': 'Restoran Voice AI Delivery - Ovozli AI Buyurtma va Yetkazib Berish Stansiyasi',
        'category': 'ai',
        'emoji': '🍔',
        'technologies': 'React, TypeScript, Gemini Live API, WebAudio, Firebase',
        'price': '10,000,000 UZS',
        'client_name': 'Fast-Food va Restoranlar Tarmoqlari',
        'image_url': '/static/img/portfolio/restoran.webp',
        'description': 'Mijozlar bilan xuddi ofitsiant kabi ovozli muloqot qilib, taomlar va yetkazib berish manzilini aniqlovchi interaktiv AI restoran ilovasi.',
        'problem': 'Pik soatlarda (tushlik va kechki ovqat) qo\'ng\'iroqlar ko\'pligidan operatorlar ulgurmay, mijozlar kutishdan charchab buyurtmani bekor qilar edi.',
        'solution': 'Kechikishlarsiz (real-time) mijozning ovozini tushunib, menyudan taomlarni savatga soluvchi va manzilni belgilovchi AI ovozli ofitsiant qurildi.',
        'result': 'Qo\'ng\'iroq o\'tkazib yuborish holatlari nolga tushdi, buyurtma qabul qilish vaqti 40 soniyaga qisqardi.',
        'features': 'Jonli ovozli muloqot (Gemini Live), Taomlar filtri va garnirlar, Lokatsiya aniqlash, Tezkor to\'lov'
    },
    {
        'title': 'Sado AI: Biznes Yordamchisi - O\'zbek Tili uchun Korporativ AI Konsultatsiya Platformasi',
        'category': 'ai',
        'emoji': '⚡',
        'technologies': 'React 19, Vite, Tailwind 4, Express, Firebase, Gemini Live AI, Payme & Click',
        'price': '9,500,000 UZS',
        'client_name': 'SaaS Loyihalar va Biznes Egalari',
        'image_url': '/static/img/portfolio/trendo-mascot-corporate-ai.webp',
        'video_url': '/static/videos/sado-ai-demo.mp4',
        'description': 'Biznes egasi 5 daqiqada shaxsiy AI sotuv yordamchisini yaratib, Telegram, WhatsApp, Instagram/Messenger va veb-vidjetga ulaydigan hamda lidlarni Google Sheets CRM ga sinxronlaydigan SaaS platforma.',
        'problem': 'Mijozlar kechasi yoki dam olish kunlari yozganda menejerlar javob berishga ulgurmas, e\'tirozlar tahlili va ko\'p kanalli lid yig\'ish tarqoq holda qolib ketar edi.',
        'solution': 'PDF/hujjat bilimlar bazasi, Gemini Live ovozli suhbat, e\'tirozlar issiqlik xaritasi, Google Sheets sinxroni va Payme/Click obunali tayyor SaaS platforma qurildi.',
        'result': '24/7 tezkor AI javoblar orqali lidlarni yo\'qotish kamayib, do\'kon, klinika, restoran va o\'quv markazlar uchun sotuv voronkasi avtomatlashtirildi.',
        'features': 'Telegram/WhatsApp/Instagram/Web vidjet, Gemini Live ovozli chat, Google Sheets CRM sinxron, Payme & Click obuna'
    },
    {
        'title': 'TrendoAI Speak - O\'zbek va Ingliz Tili uchun Interaktiv AI Repetitor',
        'category': 'ai',
        'emoji': '🎓',
        'technologies': 'Next.js, Web Speech API, Gemini Live, Vercel, TailwindCSS',
        'price': '6,500,000 UZS',
        'client_name': 'Online Ta\'lim Markazlari va Til Maktablari',
        'image_url': '/static/img/portfolio/trendospeak.webp',
        'video_url': '/static/videos/trendospeak-demo.mp4',
        'description': 'Foydalanuvchi bilan jonli suhbat qurib, grammatika va talaffuz xatolarini to\'g\'rilab boruvchi sun\'iy intellekt repetitori.',
        'problem': 'Ingliz tilini o\'rganuvchilar jonli so\'zlashuv (Speaking) amaliyoti uchun repetitorga katta mablag\' sarflar, uyalish tufayli muloqotga kirisha olmas edi.',
        'solution': 'Qo\'rqmasdan, istalgan vaqtda erkin mavzularda ovozli muloqot qilish, darajaga mos mashqlar va xatolarni tushuntirib beruvchi interaktiv AI tutor yaratildi.',
        'result': 'O\'quvchilarning so\'zlashuv tezligi 2 oyda 40% ga oshdi, ta\'lim xarajatlari 80% ga qisqardi.',
        'features': 'Ovozli talaffuz tahlili, Grammatika tuzatish, Darajalar (A1-C1) bo\'yicha suhbat, Dialog ssenariylari'
    },
    {
        'title': 'Shifo Nur Klinikasi Chatbot - Tibbiy Konsultatsiya va Shifokor Qabuliga Yozilish AI Boti',
        'category': 'bot',
        'emoji': '🏥',
        'technologies': 'Python, Aiogram 3, PostgreSQL, Gemini AI, Webhook',
        'price': '7,500,000 UZS',
        'client_name': 'Shifo Nur Ko\'p Tarmoqli Klinikasi',
        'image_url': '/static/img/portfolio/trendo-shifo-nur-clinic-ai.webp',
        'video_url': '/static/videos/shifo-nur-demo.mp4',
        'description': 'Klinika bemorlari uchun shifokorlar jadvali, xizmat narxlari va onlayn navbatga yozilishni boshqaruvchi tibbiy sun\'iy intellekt boti.',
        'problem': 'Klinika registratsiyasida navbatlar ko\'p bo\'lib, bemorlar telefon qilib shifokorlar qabul vaqtini bilish uchun uzoq kutishga majbur bo\'lar edi.',
        'solution': 'Bemorlarning shikoyatlari bo\'yicha to\'g\'ri mutaxassisni tavsiya qiluvchi, navbatga yozuvchi va SMS eslatma yuboruvchi aqlli bot joriy etildi.',
        'result': 'Registratsiya navbatlari 60% ga kamaydi, bekor qilingan qabullar soni 4 barobarga qisqardi.',
        'features': 'Mutaxassis tavsiya etuvchi AI, Onlayn navbat va vaqt tanlash, Bemor kabineti, SMS bildirishnomalar'
    },
    {
        'title': 'Texnomarket.uz - Maishiy Texnika va Elektronika Gipermarketi E-Commerce',
        'category': 'web',
        'emoji': '💻',
        'technologies': 'Next.js 14, TypeScript, PostgreSQL, Payme, Click, Redis, TailwindCSS',
        'price': '14,000,000 UZS',
        'client_name': 'Texnomarket Maishiy Texnika Do\'konlar Tarmog\'i',
        'image_url': '/static/img/portfolio/texnomarket.webp',
        'video_url': '/static/videos/texnomarket-demo.mp4',
        'description': 'Minglab elektronika va maishiy texnika mahsulotlarini bo\'lib to\'lash (muddatli to\'lov) integratsiyasi bilan sotuvchi zamonaviy internet do\'kon.',
        'problem': 'Katta assortimentdagi mahsulotlarni filtrlash sekin ishlar, muddatli to\'lov arizalari qo\'lda uzoq ko\'rib chiqilar edi.',
        'solution': 'Bir zumda natija beruvchi qidiruv, xarakteristikalarni taqqoslash, avtomatik muddatli to\'lov skoringiga ega yuqori tezlikdagi platforma ishlab chiqildi.',
        'result': 'Sayt yuklanish tezligi 1.2 soniyaga tushdi, muddatli to\'lov orqali sotuvlar 65% ga o\'sdi.',
        'features': 'Tezkor qidiruv & Filtrlar, Mahsulotlarni solishtirish, Muddatli to\'lov kalkulyatori, 1-klikda xarid'
    }
]

PROJECTS_DATA.extend([
    {
        'title': "Nur Asal - Premium Tog' Asali E-Commerce va Reels Reklama Tizimi",
        'category': 'web',
        'emoji': '🍯',
        'technologies': 'Next.js, Tailwind CSS, Telegram Bot, Remotion Video Ads',
        'price': '6,500,000 UZS',
        'client_name': 'Nur Asal Farm',
        'image_url': '/static/img/portfolio/nurasal.webp',
        'video_url': '/static/videos/nurasal-demo.mp4',
        'description': "Tabiiy tog' asali mahsulotlari uchun tezkor onlayn do'kon, buyurtma voronkasi va konversiyali Instagram Reels video tizimi.",
        'problem': "Tabiiy asal ishlab chiqaruvchilarida mijozlar ishonchini qozonuvchi zamonaviy vitrina va avtomatik buyurtma qabul qilish yo'q edi.",
        'solution': "Yuqori konversiyali web-vitrina, Telegram orqali tezkor buyurtma tugmalari va mahsulot afzalliklarini ko'rsatuvchi Reels video reklamalar ishlab chiqildi.",
        'result': "Facebook Ads orqali to'g'ridan-to'g'ri buyurtma va brend ishonchi oshdi.",
        'features': "Onlayn buyurtma voronkasi, Telegram integratsiya, Reels video reklama, Mobil moslashuvchan dizayn",
    },
    {
        'title': 'Biznes Avtomatizator - AI Video Reels, SMM va CRM Avtopost Tizimi',
        'category': 'ai',
        'emoji': '⚡',
        'technologies': 'Python, Google Gemini, FFmpeg, Remotion, Meta Graph API',
        'price': '12,000,000 UZS',
        'client_name': 'TrendoAI Studio',
        'image_url': '/static/img/portfolio/biznes-avtomatizator.webp',
        'video_url': '/static/videos/biznes-avtomatizator-demo.mp4',
        'description': "Kompaniyalar uchun ijtimoiy tarmoq kontenti, ovozli AI video roliklar va katalog reklamalarini avtomatik yaratib tarqatuvchi tizim.",
        'problem': "Bizneslar har kuni sifatli video reklama, post va Telegram/Instagram kontentini qo'lda tayyorlashga ko'p vaqt va byudjet sarflardi.",
        'solution': "O'zbek tilidagi TTS ovozlashtirish, AI ssenariy, avtomatik render va bir nechta kanallarga rejalashtirilgan nashr tizimi yaratildi.",
        'result': "Kontent ishlab chiqarish tezligi 10 barobar oshdi va muntazam trafik oqimi yo'lga qo'yildi.",
        'features': "O'zbekcha AI dublyaj va TTS, Avtomatik Reels/Shorts montaj, Ko'p kanalli avtopost, Buyurtma voronkasi",
    },
    {
        'title': "AI News Uzbekistan (aixabar.uz) - Sun'iy Intellekt Yangiliklari Portali",
        'category': 'web',
        'emoji': '📰',
        'technologies': 'React, FastAPI, Python, Gemini AI, SEO',
        'price': '7,500,000 UZS',
        'client_name': 'AI Xabar Media',
        'image_url': '/static/img/portfolio/ainews.webp',
        'video_url': '/static/videos/ainews-demo.mp4',
        'link': 'https://www.aixabar.uz',
        'demo_url': 'https://www.aixabar.uz',
        'description': "O'zbek tilida sun'iy intellekt yangiliklari, tahlillar va AI vositalari sharhlarini avtomatik jamlab beruvchi media portal.",
        'problem': "O'zbekiston auditoriyasi uchun jahon AI yangiliklarini tezkor va tushunarli tilda bir joyda yetkazib beruvchi tizim yetishmas edi.",
        'solution': "Yangiliklarni AI yordamida tarjima va tahrir qiluvchi, SEO-optimallashgan va tezkor qidiruvli yangiliklar portali ishga tushirildi.",
        'result': "Kundalik organik o'quvchilar va Telegram kanal bilan sinxron kontent oqimi shakllandi.",
        'features': "AI maqola tahriri, SEO tuzilma, Telegram auto-share, Mobil o'quvchi interfeysi",
    },
    {
        'title': "BiznesXabar (biznesdarslari.uz) - Tadbirkorlar uchun AI Media va Ta'lim Platformasi",
        'category': 'web',
        'emoji': '💼',
        'technologies': 'Next.js, Python Backend, Gemini AI, Telegram Integration',
        'price': '8,000,000 UZS',
        'client_name': 'BiznesXabar Media',
        'image_url': '/static/img/portfolio/biznesxabar.webp',
        'video_url': '/static/videos/biznesxabar-demo.mp4',
        'link': 'https://biznes-xabar.vercel.app',
        'demo_url': 'https://biznesdarslari.uz',
        'description': "Tadbirkorlar uchun amaliy biznes darslari, tahliliy xabarlar va avtomatlashtirilgan kontent portali.",
        'problem': "Biznes egalari uchun ishonchli va qisqa formatdagi amaliy tahlillar hamda darslar bazasini yuritish qiyin edi.",
        'solution': "Maqola va biznes keys-stadilarni boshqaruvchi admin panel, AI dayjest va qulay o'quv portali yaratildi.",
        'result': "Tadbirkor auditoriyasini jalb qiluvchi doimiy media platforma shakllandi.",
        'features': "Biznes darslar katalogi, AI tahlil va xulosa, Tezkor qidiruv, Mobil adaptiv dizayn",
    },
    {
        'title': "Paketshop.uz - B2B Qadoqlash Mahsulotlari Onlayn Do'koni",
        'category': 'web',
        'emoji': '📦',
        'technologies': 'Next.js, TypeScript, Tailwind CSS, Telegram Bot',
        'price': '9,500,000 UZS',
        'client_name': 'Paketshop.uz',
        'image_url': '/static/img/portfolio/paketshop.webp',
        'video_url': '/static/videos/paketshop-demo.mp4',
        'link': 'https://t.me/paketshop_uz',
        'demo_url': 'https://paketshop.uz',
        'description': "Paketlar, kraft sumkalar, skotch va qadoqlash mahsulotlarining ulgurji hamda chakana savdo platformasi.",
        'problem': "Ulgurji xaridorlar narx va o'lchamlarni menejerdan kutib o'tirishga majbur bo'lardi.",
        'solution': "Katalog, minimal buyurtma kalkulyatori va bir klikda Telegram orqali buyurtma rasmiylashtirish tizimi ishga tushirildi.",
        'result': "Buyurtmalarni rasmiylashtirish vaqti qisqarib, doimiy B2B mijozlar ulushi oshdi.",
        'features': "Ulgurji narxlar jadvali, Mahsulot filtri, Telegram buyurtma bot, Tezkor aloqa",
    },
    {
        'title': "RusGo A1 - Duolingo Metodikasida Rus Tili O'rgatuvchi AI Platforma",
        'category': 'ai',
        'emoji': '🎓',
        'technologies': 'React, TypeScript, Gemini AI, Interaktiv Mashqlar',
        'price': '6,500,000 UZS',
        'client_name': 'RusGo EdTech',
        'image_url': '/static/img/portfolio/rusgo-ai.webp',
        'video_url': '/static/videos/rusgo-demo.mp4',
        'link': 'https://rusgo.vercel.app',
        'demo_url': 'https://rusgo.vercel.app',
        'description': "O'zbek tilida so'zlashuvchilar uchun A1-B1 darajadagi rus tilini o'yinlashgan (gamification) uslubda o'rgatuvchi ilova.",
        'problem': "An'anaviy darsliklar zerikarli bo'lib, o'quvchilarning amaliy nutq va talaffuz ko'nikmasi sust rivojlanardi.",
        'solution': "Bosqichma-bosqich interaktiv darslar, so'z terish o'yinlari, streak/XP reytingi va Gemini AI suhbat mashqlari bilan boyitilgan PWA ilova yaratildi.",
        'result': "O'quvchilar kuniga 5 daqiqalik mashqlar bilan kundalik muloqot darajasiga tez chiqish imkoniyatiga ega bo'ldi.",
        'features': "Gamification bosqichlari, AI suhbat va tezkor tarjima, O'zbekcha tushuntirishlar, Mobil PWA qulaylik",
    },
    {
        'title': "BotFactory AI - Kod Yozmasdan Telegram Bot Yaratuvchi Konstruktor",
        'category': 'bot',
        'emoji': '🤖',
        'technologies': 'Python, Aiogram, Flask, Gemini AI, Docker',
        'price': '11,000,000 UZS',
        'client_name': 'BotFactory SaaS',
        'image_url': '/static/img/portfolio/botfactory.webp',
        'video_url': '/static/videos/botfactory-demo.mp4',
        'link': 'https://botfactory-am64.onrender.com/',
        'demo_url': 'https://botfactory-am64.onrender.com/',
        'description': "Tadbirkorlar uchun bir necha daqiqada AI maslahatchi va do'kon Telegram botini yaratib beruvchi SaaS konstruktor.",
        'problem': "Har bir kichik biznes uchun noldan Telegram bot dasturlash qimmat va uzoq vaqt talab qilardi.",
        'solution': "Tayyor shablonlar, mahsulot yuklash va AI prompt orqali botni avtomatik ishga tushiruvchi panel qurildi.",
        'result': "O'nlab bizneslar uchun bot ishga tushirish muddati bir necha soatga qisqardi.",
        'features': "Vizual bot konstruktori, AI konsultant ulanishi, Buyurtma bildirishnomalari, SaaS boshqaruv",
    },
    {
        'title': "EkoNazorat.uz - Ekologik Monitoring va Xabar Qilish Tizimi",
        'category': 'bot',
        'emoji': '🌿',
        'technologies': 'Python, FastAPI, Telegram Bot, SMTP Dispatch, SQLite',
        'price': '8,500,000 UZS',
        'client_name': 'Ekologiya Boshqarmasi & B2B Korxonalar',
        'image_url': '/static/img/portfolio/ekonazorat.webp',
        'video_url': '/static/videos/ekonazorat-demo.mp4',
        'link': 'https://ekonazorat.uz',
        'demo_url': 'https://ekonazorat.uz',
        'description': "Ekologiya boshqarmasi qaror va xabarnomalarini 500–600 ta korxonaga Telegram hamda SMTP email orqali tezkor yetkazish va o'qilganini nazorat qilish tizimi.",
        'problem': "Hududiy boshqarma qarorlarini yuzlab korxonalarga bir vaqtda yetkazish, o'qilganligini tasdiqlash va qaytgan (bounce) emaillarni nazorat qilish qo'lda uzoq vaqt olardi.",
        'solution': "Telegram ✅ Tanishdim tasdiq tugmasi, SMTP avtomatik tarqatish, bounce monitoring va rahbarlar uchun real-vaqt statistika paneli yaratildi.",
        'result': "500+ korxonaga hujjat yetkazish va ijro nazorati bir necha daqiqaga qisqardi va to'liq raqamli nazoratga o'tdi.",
        'features': "Telegram '✅ Tanishdim' tasdig'i, SMTP ommaviy tarqatish, Bounce xatolik nazorati, Real-vaqt ijro hisoboti",
    },
    {
        'title': "Nomoz Vaqtlari - O'zbekiston Hududlari Bo'yicha Real Vaqt Jadvali",
        'category': 'web',
        'emoji': '🕌',
        'technologies': 'React, TypeScript, PWA, Geolocation API',
        'price': '4,000,000 UZS',
        'client_name': 'Community Project',
        'image_url': '/static/img/portfolio/namoz-vaqtlari.webp',
        'video_url': '/static/videos/nomoz-vaqtlari-demo.mp4',
        'link': 'https://nomoz-vaqtlari-xi.vercel.app/',
        'demo_url': 'https://nomoz-vaqtlari-xi.vercel.app/',
        'description': "O'zbekiston shaharlari uchun aniq namoz vaqtlari, keyingi vaqtgacha taymer va qibla/kalendar ma'lumotlari.",
        'problem': "Foydalanuvchilar uchun reklamasiz, yengil va telefonda darhol ochiladigan jadval kerak edi.",
        'solution': "Tezkor yuklanuvchi, hududni avtomatik aniqlovchi va offline keshga ega web-ilova ishlab chiqildi.",
        'result': "Har kuni minglab foydalanuvchilar uchun qulay raqamli yordamchi yaratildi.",
        'features': "Hududlar bo'yicha aniq vaqt, Jonli taymer, Reklamasiz toza UI, Tezkor PWA",
    },
    {
        'title': 'Social Media Agent 2.0 - 4 Tilda YouTube Shorts va Instagram Reels Avto-SMM Boti',
        'category': 'ai',
        'emoji': '📲',
        'technologies': 'TypeScript, Node.js 20, Playwright, Google Vertex AI, Telegram Bot API',
        'price': '9,000,000 UZS',
        'client_name': 'SMM Agentliklar va Media Kanallar',
        'image_url': '/static/img/portfolio/social-media-agent.webp',
        'video_url': '/static/videos/social-media-agent-demo.mp4',
        'link': 'https://t.me/TrendoAI_bot',
        'description': "4 ta til (O'zbek, Rus, Ingliz, Turk) uchun YouTube Shorts va Instagram Reels videolarini avtomatik yuklovchi hamda izohlarga Google Vertex AI orqali javob yozuvchi SMM agent.",
        'problem': "Ko'p tilli media kanallarda har kuni o'nlab videolarni YouTube va Instagramga qo'lda yuklash hamda yuzlab izohlarga javob berish ko'p vaqt olardi.",
        'solution': "Playwright brauzer profillari va Google Vertex AI asosida 4 tilda parallel video yuklovchi va izohlarga aqlli javob qaytaruvchi avtonom daemon tizimi yaratildi.",
        'result': "SMM jamoa vaqti 90% ga tejaldi, 4 ta tildagi kanallarda kontent chiqish tezligi 4 barobar oshdi.",
        'features': "4 til (UZ/RU/EN/TR) avto-yuklash, Vertex AI izoh javob, Telegram hisobot, Cooldown va dublikat filtri",
    },
    {
        'title': 'TrendoAI Business Agent - B2B Sotuv Tahlilchisi va Avtomatik PDF KP Generatori',
        'category': 'ai',
        'emoji': '💼',
        'technologies': 'Python, Google Vertex AI, Gemini API, ReportLab PDF, SQLite, Docker',
        'price': '10,000,000 UZS',
        'client_name': 'B2B Kompaniyalar va IT Integratorlar',
        'image_url': '/static/img/portfolio/trendoai-business-agent.webp',
        'video_url': '/static/videos/trendoai-business-agent-demo.mp4',
        'link': 'https://t.me/TrendoAI_bot',
        'description': "Mijoz biznesini tahlil qilib, eng mos raqamli yechimni tanlovchi va avtomatik ravishda brendlangan PDF Tijoriy Taklif (KP) tayyorlovchi B2B AI sotuv agenti.",
        'problem': "Har bir B2B mijoz uchun individual tijoriy taklif, narx smetasi va PDF hujjat tayyorlash sotuv menejerlaridan soatlab vaqt talab qilar edi.",
        'solution': "Qat'iy JSON sxema validatsiyasi, ReportLab PDF generatori va inson tasdig'i (--approve) bilan ishlovchi B2B sotuv orkestratori ishlab chiqildi.",
        'result': "Tijoriy taklif tayyorlash vaqti 30 soniyagacha qisqardi, B2B konversiya va javob tezligi 20 barobar oshdi.",
        'features': "Avtomatik biznes tahlil, PDF Tijoriy Taklif (KP), Qat'iy JSON validatsiya, Token va xarajat statistikasi",
    },
    {
        'title': 'RusTutor Bot - 64 Amaliy Mashq va Audio Trenajorga ega Telegram Rus Tili Boti',
        'category': 'bot',
        'emoji': '🎧',
        'technologies': 'Python, Telegram Bot API, Audio TTS Pipeline, SQLite, Funnel Analytics',
        'price': '5,500,000 UZS',
        'client_name': "Til Markazlari va Mustaqil O'rganuvchilar",
        'image_url': '/static/img/portfolio/rustutor-bot.webp',
        'video_url': '/static/videos/rustutor-bot-demo.mp4',
        'link': 'https://t.me/TrendoAI_bot',
        'description': "Rossiyada ishlash va kundalik muloqot uchun 64 ta interaktiv mashq, 6 ta hayotiy mavzu hamda audio eshitib tushunish darslariga ega Telegram rus tili trenajori.",
        'problem': "Xorijda ishlovchi yurtdoshlar uchun grammatikadan holi, faqat real hayotiy vaziyatlarni (hujjat, ish joyi, tekshiruv) o'rgatuvchi tezkor trenajor yetishmas edi.",
        'solution': "Birinchi 24 mashqda jon ketmaydigan, har bir xatoni o'zbek tilida tushuntiruvchi va /stats voronka analitikasiga ega Telegram bot yaratildi.",
        'result': "Server va AI token xarajati 0 so'm bo'lgan yuqori rentabelli avtonom ta'lim mahsuloti ishga tushirildi.",
        'features': "64 ta interaktiv mashq, 6 ta hayotiy mavzu, Audio eshitish darslari, 5 ta jon va voronka analitikasi",
    },
    {
        'title': 'Vertex AI Model Garden & Billing Tester - Cloud AI Benchmark Stansiyasi',
        'category': 'ai',
        'emoji': '⚡',
        'technologies': 'React 19, TypeScript, Vite 6, Express 5, Google GenAI SDK, Vertex AI',
        'price': '6,500,000 UZS',
        'client_name': 'AI Startaplar va Dasturchilar Jamoasi',
        'image_url': '/static/img/portfolio/vertex-tester.webp',
        'video_url': '/static/videos/vertex-tester-demo.mp4',
        'link': 'https://t.me/TrendoAI_bot',
        'description': "Google Cloud Vertex AI dagi Gemini va Claude modellarini parallel sinovdan o'tkazuvchi, javob tezligi (latency) hamda $300 GCP grant kvotalarini tekshiruvchi diagnostika platformasi.",
        'problem': "Ko'plab AI modellari orasidan loyiha uchun qaysi biri eng tez ishlashi va qaysi mintaqada kvota ochiqligini aniqlash ko'p vaqt olardi.",
        'solution': "Bir tugma orqali 15+ nomzod modellarga parallel ping yuboruvchi va javob vaqtini millisekundlarda solishtiruvchi React 19 + Express 5 stansiyasi qurildi.",
        'result': "AI infratuzilma xarajatlari 45% ga qisqardi, 429/403 kvota xatolari production ga chiqmasdan oldin bartaraf etildi.",
        'features': "Parallel model benchmark, Latency va kvota diagnostikasi, $300 GCP kredit nazorati, Yagona portda Full-Stack ishlash",
    },
])

# Dual-Funnel ("1 o'q bilan 2 quyon") jonli ilova linklari va haqiqiy Reels MP4 videolari
_LIVE_FUNNEL_OVERRIDES = {
    'optombazar': {
        'demo_url': 'https://optombazar.uz',
        'link': 'https://optombazar.uz',
        'video_url': '/static/videos/optombazar-demo.mp4',
    },
    'quiz video generator': {
        'demo_url': 'https://quiz-video-generator-yangi.vercel.app',
        'link': 'https://t.me/QuizVideoAIBot',
        'video_url': '/static/videos/quiz-video-generator-demo.mp4',
    },
    'veo video generator': {
        'link': 'https://t.me/Akramjon1984',
        'video_url': '/static/videos/veo-video-generator-demo.mp4',
    },
    'insta-dub': {
        'demo_url': 'https://instadub.vercel.app/',
        'link': 'https://instadub.vercel.app/',
        'video_url': '/static/videos/instadub-demo.mp4',
    },
    'luxe core': {
        'demo_url': 'https://luxe-core.uz',
        'link': 'https://luxe-core-uz-three.vercel.app',
        'video_url': '/static/videos/luxe-core-demo.mp4',
    },
    'futbol-xabar': {
        'demo_url': 'https://futbolxabar.uz',
        'link': 'https://www.futbolxabar.uz/',
        'video_url': '/static/videos/futbol-xabar-demo.mp4',
    },
    'uzum tezkor': {
        'demo_url': 'https://t.me/Uzumtezkorishbot',
        'link': 'https://t.me/Uzumtezkorishbot',
        'video_url': '/static/videos/uzum-tezkor-demo.mp4',
    },
    'real-smart ai': {
        'demo_url': 'https://real-smart-ai.onrender.com',
        'link': 'https://real-smart-ai.onrender.com',
        'video_url': '/static/videos/realsmart-ai-demo.mp4',
    },
    'jongiyoh': {
        'demo_url': 'https://jongiyoh.uz',
        'link': 'https://jongiyoh.uz',
        'video_url': '/static/videos/jongiyoh-demo.mp4',
    },
    'paketshop.uz assistant': {
        'demo_url': 'https://paketshop-asistent.vercel.app',
        'link': 'https://paketshop.uz',
        'video_url': '/static/videos/paketshop-malika-demo.mp4',
    },
    'mijoz topar': {
        'demo_url': 'https://mijoz-topar.vercel.app',
        'link': 'https://mijoz-topar.vercel.app',
        'video_url': '/static/videos/mijoz-topar-demo.mp4',
    },
    'restoran voice ai': {
        'demo_url': 'https://restorankfc-frontend.vercel.app/',
        'link': 'https://restoran-kfc.vercel.app/',
        'video_url': '/static/videos/restoran-demo.mp4',
    },
    'trendoai speak': {
        'demo_url': 'https://trendoaispeak-uzbek-english-tutor.vercel.app/',
        'link': 'https://trendoaispeak-uzbek-english-tutor.vercel.app/',
        'video_url': '/static/videos/trendospeak-demo.mp4',
    },
    'shifo nur': {
        'demo_url': 'https://shifo-nur-klinikasi-chatbot.vercel.app/',
        'link': 'https://shifo-nur-klinikasi-chatbot.vercel.app/',
        'video_url': '/static/videos/shifo-nur-demo.mp4',
    },
    'texnomarket': {
        'demo_url': 'https://texnomarket.vercel.app/',
        'link': 'https://texnomarket.vercel.app/',
        'video_url': '/static/videos/texnomarket-demo.mp4',
    },
    'nomoz': {
        'demo_url': 'https://nomoz-vaqtlari-xi.vercel.app/',
        'link': 'https://nomoz-vaqtlari-xi.vercel.app/',
        'video_url': '/static/videos/nomoz-vaqtlari-demo.mp4',
    },
    'ismlar': {
        'link': 'https://t.me/Akramjon1984',
        'video_url': '/static/videos/ismlar-manosi-ai-demo.mp4',
    },
    'social media agent': {
        'link': 'https://t.me/TrendoAI_bot',
        'video_url': '/static/videos/social-media-agent-demo.mp4',
    },
    'trendoai business agent': {
        'link': 'https://t.me/TrendoAI_bot',
        'video_url': '/static/videos/trendoai-business-agent-demo.mp4',
    },
    'rustutor': {
        'link': 'https://t.me/TrendoAI_bot',
        'video_url': '/static/videos/rustutor-bot-demo.mp4',
    },
    'vertex ai model garden': {
        'link': 'https://t.me/TrendoAI_bot',
        'video_url': '/static/videos/vertex-tester-demo.mp4',
    },
}

for _item in PROJECTS_DATA:
    _title_low = _item['title'].lower()
    for _needle, _extra in _LIVE_FUNNEL_OVERRIDES.items():
        if _needle in _title_low:
            for _k, _v in _extra.items():
                if not _item.get(_k):
                    _item[_k] = _v
            break

PORTFOLIO_IMAGE_RULES = (
    (('paketshop.uz - b2b', 'paketshop e-commerce'), 'paketshop'),
    (('insta', 'dub', 'video', 'dublyaj'), 'instadubuz'),
    (('bolajon', 'english', 'bola'), 'bolajon-ai-english'),
    (('botfactory', 'chatbot factory', 'factory'), 'botfactory'),
    (('ism', 'ismlar'), 'ismlar-manosi-ai'),
    (('luxe', 'kiyim', 'brend'), 'luxe-core'),
    (('optom', 'optombazar'), 'optombazar'),
    (('restoran', 'voice ai delivery', 'ovqat', 'fastfood'), 'restoran'),
    (('mijoz', 'finder', 'lid', 'topar'), 'mijoz-topar'),
    (('text', 'ovoz', 'speech', 'diktor'), 'text-ovoz'),
    (('nova', 'novatech'), 'novatech'),
    (('real', 'smart', 'rieltor'), 'real-smart-ai'),
    (('paket', 'qadoq', 'assistent'), 'paketshop-assistent'),
    (('texno', 'elektronika'), 'texnomarket'),
    (('speak', 'trendospeak'), 'trendospeak'),
    (('uzum', 'yetkazib'), 'uzum-tezkor'),
    (('vibe', 'kodlash', 'kurs'), 'vibecoding'),
    (('viral', 'reels', 'tiktok'), 'viral-video'),
    (('jongiyoh', 'giyoh'), 'jongiyoh'),
    (('futbol',), 'futbol-xabar'),
    (('shifo', 'klinika'), 'trendo-shifo-nur-clinic-ai'),
    (('sado',), 'trendo-mascot-corporate-ai'),
    (('nurasal', 'nur asal', 'asal'), 'nurasal'),
    (('biznes avtomatizator', 'biznes-avtomatizator'), 'biznes-avtomatizator'),
    (('ai news', 'aixabar', 'ainews'), 'ainews'),
    (('biznesxabar', 'biznesdarslari'), 'biznesxabar'),
    (('rusgo',), 'rusgo-ai'),
    (('ekonazorat', 'ekologik', 'ekologiya'), 'ekonazorat'),
    (('botfactory',), 'botfactory'),
    (('namoz', 'nomoz'), 'namoz-vaqtlari'),
    (('social media agent', 'smm agent'), 'social-media-agent'),
    (('trendoai business agent', 'kp generator'), 'trendoai-business-agent'),
    (('rustutor',), 'rustutor-bot'),
    (('vertex ai', 'billing tester'), 'vertex-tester'),
)


def resolve_portfolio_image(title=None, image_url=None, category=None, for_feed=False, site_url=""):
    """Portfolio yoki xizmat uchun rasm manzilini aniqlaydi (sayt uchun WebP, Meta feed uchun JPG)."""
    ext = "jpg" if for_feed else "webp"
    suffix = "?v=2026_sep" if for_feed else ""
    prefix = site_url.rstrip("/") if for_feed and site_url else ""

    if image_url and str(image_url).strip():
        img = str(image_url).strip()
        # Legacy '/static/images/services/' papkasi diskda mavjud emas — mavzuli haqiqiy rasmga o'tkazamiz
        if not img.startswith('/static/images/services/'):
            if not for_feed:
                return img
            if not any(img.endswith(x) for x in ('og-image.jpg', 'hero-social.png', '.svg')):
                if not img.startswith('http'):
                    img = img.replace('.webp', '.jpg').replace('.png', '.jpg')
                    path = img if img.startswith('/') else '/' + img
                    return f"{prefix}{path}{suffix}"
                return img

    t_lower = (title or '').lower()
    cat_lower = (category or '').lower()

    for keywords, slug_base in PORTFOLIO_IMAGE_RULES:
        if any(w in t_lower for w in keywords):
            return f"{prefix}/static/img/portfolio/{slug_base}.{ext}{suffix}"

    if for_feed:
        if cat_lower == 'bot' or 'bot' in t_lower:
            return f"{prefix}/static/img/portfolio/botfactory.{ext}{suffix}"
        if cat_lower == 'ai' or 'ai' in t_lower:
            return f"{prefix}/static/img/portfolio/instadubuz.{ext}{suffix}"

    return f"{prefix}/static/img/portfolio/trendoai-uz.{ext}{suffix}"


def seed_desktop_portfolios(return_counts=False):
    """Desktopdagi loyihalarni bazaga kiritish va rasmlarini yangilash"""
    created_count = 0
    updated_count = 0
    try:
        existing = {p.title: p for p in Portfolio.query.all()}
        for data in PROJECTS_DATA:
            if data['title'] not in existing:
                p = Portfolio(
                    title=data['title'],
                    category=data['category'],
                    emoji=data['emoji'],
                    technologies=data['technologies'],
                    price=data['price'],
                    client_name=data['client_name'],
                    image_url=data['image_url'],
                    link=data.get('link') or data.get('demo_url'),
                    demo_url=data.get('demo_url') or data.get('link'),
                    video_url=data.get('video_url'),
                    description=data['description'],
                    problem=data['problem'],
                    solution=data['solution'],
                    result=data['result'],
                    features=data['features'],
                    is_featured=True,
                    is_published=True
                )
                db.session.add(p)
                db.session.commit()
                p.slug = p.generate_slug()
                db.session.commit()
                created_count += 1
                logger.info(f"[seed] Portfolio qo'shildi: {p.title}")
            else:
                p = existing[data['title']]
                is_custom_upload = bool(
                    p.image_url
                    and (
                        p.image_url.startswith('/static/uploads/')
                        or p.image_url.startswith('http://')
                        or p.image_url.startswith('https://')
                    )
                )
                if not is_custom_upload:
                    p.image_url = data['image_url']
                if not p.price and data.get('price'):
                    p.price = data['price']
                if not p.link and (data.get('link') or data.get('demo_url')):
                    p.link = data.get('link') or data.get('demo_url')
                if not p.demo_url and (data.get('demo_url') or data.get('link')):
                    p.demo_url = data.get('demo_url') or data.get('link')
                cur_vid = (p.video_url or '').strip().lower()
                if data.get('video_url') and not cur_vid.startswith('/static/uploads/'):
                    p.video_url = data['video_url']
                if not p.client_name:
                    p.client_name = data.get('client_name')
                if not p.problem:
                    p.problem = data.get('problem')
                if not p.solution:
                    p.solution = data.get('solution')
                if not p.result:
                    p.result = data.get('result')
                if not p.features:
                    p.features = data.get('features')
                if not p.slug:
                    p.slug = p.generate_slug()
                db.session.commit()
                updated_count += 1
    except Exception as e:
        db.session.rollback()
        logger.info(f"[seed] Xatolik: {e}")
        if return_counts:
            raise
    if return_counts:
        return created_count, updated_count