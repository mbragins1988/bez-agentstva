import { useEffect, useState } from 'react';

const FAQ_ITEMS = [
  {
    q: 'Если я выберу услуги, с кем я буду работать?',
    a: 'После заявки с вами свяжется живой консультант. Он станет вашим личным гидом и будет сопровождать вас на всех этапах сделки.',
  },
  {
    q: 'Это дороже, чем обратиться в агентство?',
    a: 'Нет, это выгоднее. Вы платите только за те услуги, которые выбрали в конструкторе, и не переплачиваете за «пакет», в котором есть лишнее.',
  },
  {
    q: 'Могу ли я добавить услугу позже?',
    a: 'Да. Просто свяжитесь с вашим консультантом, и он поможет скорректировать договор.',
  },
  {
    q: 'Что, если я ошибся в конструкторе?',
    a: 'Ничего страшного. Консультант уточнит все детали при первом звонке и поможет подобрать идеальный вариант.',
  },
];

export default function App() {
  const [services, setServices] = useState([]);
  const [selectedIds, setSelectedIds] = useState([]);
  const [dealType, setDealType] = useState('sale');
  const [address, setAddress] = useState('');
  const [budget, setBudget] = useState('');

  const [clientName, setClientName] = useState('');
  const [clientPhone, setClientPhone] = useState('');
  const [clientEmail, setClientEmail] = useState('');

  const [openFaq, setOpenFaq] = useState(0);
  const [loading, setLoading] = useState(false);
  const [submitResult, setSubmitResult] = useState(null);
  const [errorMsg, setErrorMsg] = useState('');

  useEffect(() => {
    fetch('/api/services')
      .then((res) => res.json())
      .then((data) => setServices(data))
      .catch(() => setErrorMsg('Не удалось загрузить список услуг с сервера'));
  }, []);

  const toggleService = (id) => {
    setSelectedIds((prev) =>
      prev.includes(id) ? prev.filter((item) => item !== id) : [...prev, id]
    );
  };

  const totalPrice = services
    .filter((s) => selectedIds.includes(s.id))
    .reduce((sum, s) => sum + s.price, 0);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setErrorMsg('');
    setSubmitResult(null);

    try {
      const response = await fetch('/api/orders', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          deal_type: dealType,
          address: address.trim(),
          budget: Number(budget),
          service_ids: selectedIds,
          client_name: clientName.trim(),
          client_phone: clientPhone.trim(),
          client_email: clientEmail.trim(),
        }),
      });

      if (!response.ok) {
        throw new Error('Проверьте корректность заполнения всех полей');
      }

      const data = await response.json();
      setSubmitResult(data);
      setSelectedIds([]);
      setAddress('');
      setBudget('');
      setClientName('');
      setClientPhone('');
      setClientEmail('');
    } catch (err) {
      setErrorMsg(err.message || 'Ошибка при отправке заявки');
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen flex flex-col">
      {/* 1. Шапка */}
      <header className="sticky top-0 z-50 bg-white/95 backdrop-blur border-b border-slate-200">
        <div className="max-w-6xl mx-auto px-4 h-16 flex items-center justify-between">
          <a href="#" className="text-xl font-bold text-emerald-700 tracking-tight">
            Без Агентства
          </a>
          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-slate-600">
            <a href="#about" className="hover:text-emerald-700 transition">О сервисе</a>
            <a href="#how-it-works" className="hover:text-emerald-700 transition">Как это работает</a>
            <a href="#calculator" className="hover:text-emerald-700 transition">Конструктор</a>
            <a href="#contacts" className="hover:text-emerald-700 transition">Контакты</a>
          </nav>
          <a
            href="#calculator"
            className="bg-emerald-600 hover:bg-emerald-700 text-white text-sm font-semibold px-4 py-2.5 rounded-lg transition shadow-sm"
          >
            Собрать пакет
          </a>
        </div>
      </header>

      {/* 2. Первый экран */}
      <section className="relative bg-gradient-to-br from-emerald-50 via-white to-slate-100 py-20 md:py-28 border-b border-slate-200">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <h1 className="text-3xl md:text-5xl font-extrabold text-slate-900 leading-tight mb-6">
            Не ищите агентство — соберите свой пакет и получите живого консультанта за час
          </h1>
          <p className="text-lg md:text-xl text-slate-600 mb-10 max-w-2xl mx-auto">
            Мы не продаём услуги, мы помогаем вам пройти сделку без переплат и стресса
          </p>
          <a
            href="#calculator"
            className="inline-block bg-emerald-600 hover:bg-emerald-700 text-white font-semibold text-lg px-8 py-4 rounded-xl shadow-md transition"
          >
            Собрать свой пакет
          </a>
        </div>
      </section>

      {/* 3. О сервисе */}
      <section id="about" className="py-16 md:py-20 max-w-6xl mx-auto px-4">
        <h2 className="text-2xl md:text-3xl font-bold text-center mb-12">Почему выбирают нас</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6">
          {[
            { icon: '🎯', title: 'Без навязывания', desc: 'Только те услуги, которые вы выбрали.' },
            { icon: '💎', title: 'Прозрачные цены', desc: 'Стоимость видна сразу в конструкторе.' },
            { icon: '🤝', title: 'консультант', desc: 'В течение часа с вами свяжется персональный гид.' },
            { icon: '💰', title: 'Экономия', desc: 'Вы не переплачиваете за «комплексный пакет», который вам не нужен.' },
          ].map((item) => (
            <div key={item.title} className="bg-white p-6 rounded-2xl border border-slate-200 shadow-sm">
              <div className="text-3xl mb-4">{item.icon}</div>
              <h3 className="font-bold text-lg mb-2 text-slate-900">{item.title}</h3>
              <p className="text-slate-600 text-sm leading-relaxed">{item.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* 4. Как это работает */}
      <section id="how-it-works" className="py-16 md:py-20 bg-white border-y border-slate-200">
        <div className="max-w-6xl mx-auto px-4">
          <h2 className="text-2xl md:text-3xl font-bold text-center mb-12">Как это работает</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-8">
            {[
              { step: '1', title: 'Ответьте на вопросы', desc: 'Укажите тип сделки, район и бюджет.' },
              { step: '2', title: 'Соберите конструктор', desc: 'Отметьте нужные услуги (фото, проверка документов, показы, переговоры и т.д.). Система покажет примерную стоимость.' },
              { step: '3', title: 'Оставьте заявку', desc: 'Укажите имя, телефон и удобное время для связи.' },
              { step: '4', title: 'В течение часа', desc: 'К вам подключается живой консультант, который будет сопровождать вас от первого вопроса до финальных подписей.' },
            ].map((s) => (
              <div key={s.step}>
                <div className="w-10 h-10 rounded-full bg-emerald-100 text-emerald-700 font-bold flex items-center justify-center mb-4">
                  Шаг {s.step}
                </div>
                <h3 className="font-bold text-lg mb-2">{s.title}</h3>
                <p className="text-slate-600 text-sm leading-relaxed">{s.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 5. Конструктор услуг */}
      <section id="calculator" className="py-16 md:py-24 max-w-4xl mx-auto px-4 w-full">
        <h2 className="text-2xl md:text-3xl font-bold text-center mb-3">Конструктор услуг</h2>
        <p className="text-slate-600 text-center mb-10">Настройте параметры сделки и отметьте нужные опции</p>

        <form onSubmit={handleSubmit} className="bg-white rounded-2xl border border-slate-200 shadow-lg p-6 md:p-10 space-y-10">
          {/* Раздел 1 */}
          <div>
            <h3 className="text-lg font-bold text-slate-900 mb-4 pb-2 border-b">1. Данные о сделке</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Тип сделки</label>
                <select
                  value={dealType}
                  onChange={(e) => setDealType(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 bg-white focus:outline-none focus:ring-2 focus:ring-emerald-500"
                >
                  <option value="sale">Продажа</option>
                  <option value="purchase">Покупка</option>
                  <option value="rent">Аренда</option>
                </select>
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Адрес / район</label>
                <input
                  type="text"
                  required
                  placeholder="Например, Центр или ул. Ленина"
                  value={address}
                  onChange={(e) => setAddress(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Бюджет (₽)</label>
                <input
                  type="number"
                  required
                  min="1"
                  placeholder="5000000"
                  value={budget}
                  onChange={(e) => setBudget(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
            </div>
          </div>

          {/* Раздел 2: Соберите пакет */}
          <div>
            <h3 className="text-lg font-bold text-slate-900 mb-4 pb-2 border-b">2. Соберите пакет</h3>
            <div className="space-y-3">
              {services.map((service) => {
                const checked = selectedIds.includes(service.id);
                return (
                  <label
                    key={service.id}
                    className={`flex items-center justify-between p-4 rounded-xl border cursor-pointer transition ${
                      checked
                        ? 'border-emerald-500 bg-emerald-50/60'
                        : 'border-slate-200 hover:border-slate-300'
                    }`}
                  >
                    <div className="flex items-center gap-3">
                      <input
                        type="checkbox"
                        checked={checked}
                        onChange={() => toggleService(service.id)}
                        className="w-5 h-5 accent-emerald-600 rounded"
                      />
                      <span className="font-medium text-slate-800">{service.title}</span>
                    </div>
                    <span className="font-bold text-slate-900 whitespace-nowrap ml-4">
                      {service.price.toLocaleString('ru-RU')} ₽
                    </span>
                  </label>
                );
              })}
            </div>

            <div className="mt-6 p-4 rounded-xl bg-slate-900 text-white flex items-center justify-between">
              <span className="text-base md:text-lg font-medium">Ваш пакет стоит:</span>
              <span className="text-xl md:text-2xl font-extrabold text-emerald-400">
                {totalPrice.toLocaleString('ru-RU')} рублей
              </span>
            </div>
          </div>

          {/* Раздел 3: Отправка заявки */}
          <div>
            <h3 className="text-lg font-bold text-slate-900 mb-4 pb-2 border-b">3. Контактные данные</h3>
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Имя *</label>
                <input
                  type="text"
                  required
                  placeholder="Иван"
                  value={clientName}
                  onChange={(e) => setClientName(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">Телефон *</label>
                <input
                  type="tel"
                  required
                  placeholder="+7 (900) 000-00-00"
                  value={clientPhone}
                  onChange={(e) => setClientPhone(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-slate-700 mb-1">E-mail *</label>
                <input
                  type="email"
                  required
                  placeholder="ivan@example.ru"
                  value={clientEmail}
                  onChange={(e) => setClientEmail(e.target.value)}
                  className="w-full rounded-lg border border-slate-300 px-3 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500"
                />
              </div>
            </div>
          </div>

          {errorMsg && (
            <div className="p-4 rounded-xl bg-red-50 border border-red-200 text-red-700 text-sm">
              {errorMsg}
            </div>
          )}

          {submitResult && (
            <div className="p-4 rounded-xl bg-emerald-50 border border-emerald-200 text-emerald-800 text-sm">
              ✅ Заявка №{submitResult.id} принята! Итоговая стоимость:{' '}
              <strong>{submitResult.total_price.toLocaleString('ru-RU')} ₽</strong>. Живой
              консультант свяжется с вами в течение часа.
            </div>
          )}

          <button
            type="submit"
            disabled={loading}
            className="w-full bg-emerald-600 hover:bg-emerald-700 disabled:bg-slate-400 text-white font-bold text-lg py-4 rounded-xl shadow-md transition cursor-pointer"
          >
            {loading ? 'Отправляем...' : 'Отправить заявку'}
          </button>
        </form>
      </section>

      {/* 6. Блок FAQ */}
      <section className="py-16 md:py-20 bg-white border-t border-slate-200">
        <div className="max-w-3xl mx-auto px-4">
          <h2 className="text-2xl md:text-3xl font-bold text-center mb-10">Часто задаваемые вопросы</h2>
          <div className="space-y-3">
            {FAQ_ITEMS.map((item, idx) => (
              <div key={item.q} className="border border-slate-200 rounded-xl overflow-hidden">
                <button
                  type="button"
                  onClick={() => setOpenFaq(openFaq === idx ? -1 : idx)}
                  className="w-full px-6 py-4 text-left font-semibold text-slate-900 flex justify-between items-center bg-slate-50 hover:bg-slate-100 transition cursor-pointer"
                >
                  <span>{item.q}</span>
                  <span className="text-xl text-emerald-700 ml-4">{openFaq === idx ? '−' : '+'}</span>
                </button>
                {openFaq === idx && (
                  <div className="px-6 py-4 text-slate-600 text-sm leading-relaxed bg-white border-t border-slate-200">
                    {item.a}
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 7. Блок «Контакты» */}
      <section id="contacts" className="py-16 bg-slate-900 text-white">
        <div className="max-w-4xl mx-auto px-4 text-center">
          <h2 className="text-2xl md:text-3xl font-bold mb-4">Контакты</h2>
          <p className="text-slate-400 mb-8">Остались вопросы? Напишите нам в мессенджер или позвоните</p>
          <div className="flex flex-col sm:flex-row justify-center items-center gap-6 mb-8 text-lg">
            <a href="tel:+79000000000" className="hover:text-emerald-400 transition">
              +7 (912) 644-94-85
            </a>
            <a href="mailto:olyaderyabina@yandex.ru" className="hover:text-emerald-400 transition">
              olyaderyabina@yandex.ru
            </a>
          </div>
          <div className="flex flex-wrap justify-center gap-4">
            <a href="https://t.me" target="_blank" rel="noreferrer" className="px-5 py-2.5 rounded-lg bg-slate-800 hover:bg-emerald-600 transition text-sm font-medium">
              Telegram
            </a>
            <a href="https://wa.me" target="_blank" rel="noreferrer" className="px-5 py-2.5 rounded-lg bg-slate-800 hover:bg-emerald-600 transition text-sm font-medium">
              WhatsApp
            </a>
            <a href="#" className="px-5 py-2.5 rounded-lg bg-slate-800 hover:bg-emerald-600 transition text-sm font-medium">
              Макс
            </a>
            <a href="https://vk.com" target="_blank" rel="noreferrer" className="px-5 py-2.5 rounded-lg bg-slate-800 hover:bg-emerald-600 transition text-sm font-medium">
              ВКонтакте
            </a>
          </div>
        </div>
      </section>

      {/* 8. Футер */}
      <footer className="bg-slate-950 text-slate-500 py-6 text-sm border-t border-slate-800">
        <div className="max-w-6xl mx-auto px-4 flex flex-col sm:flex-row justify-between items-center gap-4">
          <span>© 2026, Без Агентства</span>
          <a href="#privacy" className="hover:text-slate-300 transition">
            Политика конфиденциальности
          </a>
        </div>
      </footer>
    </div>
  );
}
