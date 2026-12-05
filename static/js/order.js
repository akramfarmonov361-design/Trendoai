// TrendoAI — buyurtma sahifasi: URL parametridan xizmatni tanlash.
// Inline blokdan chiqarildi (CSP: script-src 'self').

// URL'dan service parametrni olish va avtomatik tanlash
    document.addEventListener('DOMContentLoaded', function () {
        const urlParams = new URLSearchParams(window.location.search);
        const serviceParam = urlParams.get('service');
        const budgetParam = urlParams.get('budget');
        const daysParam = urlParams.get('days');
        const projectParam = urlParams.get('project');
        const titleParam = urlParams.get('title');

        if (serviceParam) {
            const serviceSelect = document.getElementById('service');
            if (serviceSelect) {
                const serviceMap = {
                    web: 'web_site',
                    'web sayt': 'web_site',
                    'veb-saytlar': 'web_site',
                    bot: 'telegram_bot',
                    'telegram bot': 'telegram_bot',
                    'telegram-botlar': 'telegram_bot',
                    ai: 'ai_chatbot',
                    'ai chatbot': 'ai_chatbot',
                    'ai-chatbotlar': 'ai_chatbot',
                    target: 'target_ads',
                    'target reklama': 'target_ads',
                    'target-reklama': 'target_ads',
                    mobile: 'other',
                };
                const normalizedService = serviceParam.trim().toLowerCase();
                serviceSelect.value = serviceMap[normalizedService] || serviceParam;
                // AddToCart event if coming from service page
                if (typeof fbq !== 'undefined') {
                    fbq('track', 'AddToCart', {
                        content_ids: [projectParam ? `portfolio_${projectParam}` : 'service_' + serviceParam.replace('_', '-')],
                        content_type: 'product'
                    });
                }
            }
        }

        if (budgetParam) {
            const budgetSelect = document.getElementById('budget');
            const numericBudget = parseInt(budgetParam.replace(/[^0-9]/g, ''), 10);
            if (budgetSelect && !Number.isNaN(numericBudget) && numericBudget > 0) {
                if (numericBudget < 800000) budgetSelect.value = '300k-800k';
                else if (numericBudget < 1500000) budgetSelect.value = '800k-1.5m';
                else if (numericBudget <= 3000000) budgetSelect.value = '1.5m-3m';
                else if (numericBudget <= 5000000) budgetSelect.value = '3m-5m';
                else budgetSelect.value = '5m+';
            }
        }

        const projectLabel = (titleParam || projectParam || '').trim();
        const messageInput = document.getElementById('message');
        if (messageInput && !messageInput.value.trim()) {
            if (budgetParam && serviceParam) {
                messageInput.value = `Kalkulyatordan hisoblangan loyiha:\n- Yo'nalish: ${serviceParam}\n- Taxminiy smeta: ${budgetParam}` + (daysParam ? `\n- Muddat: ${daysParam}` : '');
            } else if (projectLabel) {
                messageInput.value = `Salom! Men "${projectLabel}" loyihasiga o'xshash tizimni o'z biznesim uchun buyurtma qilmoqchiman. Narx va muddat bo'yicha ma'lumot bersangiz.`;
            }
        }
    });

    // Facebook Pixel - Form submission tracking
    const orderForm = document.querySelector('.order-form');
    if (orderForm && typeof fbq !== 'undefined') {
        orderForm.addEventListener('submit', function () {
            const serviceId = document.getElementById('service').value;
            const serviceName = document.getElementById('service').selectedOptions[0]?.text || 'Unknown';
            const budget = document.getElementById('budget').value || '0';

            // Map form values to catalog IDs (slugs usually have hyphens, keys have underscores)
            const catalogId = 'service_' + serviceId.replace('_', '-');

            // Lead/Purchase event for Catalog matching
            fbq('track', 'Purchase', {
                content_name: serviceName,
                content_category: 'Service Order',
                content_ids: [catalogId],
                content_type: 'product',
                value: 0.00, // No price fixed yet
                currency: 'UZS'
            });

            // Standard Lead event
            fbq('track', 'Lead', {
                content_name: serviceName,
                content_category: 'Service Order'
            });
        });
    }

    // Google Analytics - Form submission tracking  
    if (orderForm && typeof gtag !== 'undefined') {
        orderForm.addEventListener('submit', function () {
            gtag('event', 'generate_lead', {
                'event_category': 'Order',
                'event_label': document.getElementById('service').value
            });
        });
    }
