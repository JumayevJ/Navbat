COPY = {
    "en": ["Join the queue", "People ahead", "Estimated wait", "minutes", "Your ticket",
           "Waiting", "It’s your turn. Please go to the service desk.", "Missed turn. Ask staff to recall your ticket.",
           "Service complete", "Ticket cancelled", "Cancel ticket", "Queue paused", "Now serving",
           "No ticket is being served", "Enable browser alerts", "Your turn is approaching", "Back to the queue",
           "Open the link in a browser with cookies enabled.", "Service information", "Queue status", "Your position", "Live connection interrupted. Reconnecting…"],
    "uz": ["Navbatga qo‘shilish", "Oldingizdagi odamlar", "Taxminiy kutish", "daqiqa", "Chiptangiz",
           "Kutish", "Navbatingiz keldi. Xizmat peshtaxtasiga boring.", "Navbat o‘tib ketdi. Xodimdan qayta chaqirishni so‘rang.",
           "Xizmat yakunlandi", "Chipta bekor qilindi", "Chiptani bekor qilish", "Navbat to‘xtatilgan", "Hozir xizmatda",
           "Hozir xizmat ko‘rsatilmayapti", "Brauzer bildirishnomalarini yoqish", "Navbatingiz yaqinlashdi", "Navbat sahifasiga qaytish",
           "Havolani cookie fayllari yoqilgan brauzerda oching.", "Xizmat haqida", "Navbat holati", "Navbatdagi o‘rningiz", "Ulanish uzildi. Qayta ulanmoqda…"],
    "ru": ["Встать в очередь", "Человек впереди", "Примерное ожидание", "мин", "Ваш талон",
           "Ожидание", "Ваша очередь. Подойдите к стойке обслуживания.", "Вызов пропущен. Попросите сотрудника вызвать вас снова.",
           "Обслуживание завершено", "Талон отменён", "Отменить талон", "Очередь приостановлена", "Сейчас обслуживается",
           "Сейчас никого не обслуживают", "Включить уведомления браузера", "Ваша очередь приближается", "Назад к очереди",
           "Откройте ссылку в браузере с включёнными файлами cookie.", "Об услуге", "Статус очереди", "Ваше место", "Связь прервалась. Переподключаемся…"],
}
KEYS = ("join ahead wait minutes ticket waiting called skipped completed cancelled cancel paused serving "
        "nobody alerts approaching back cookies details status position reconnect").split()


def context(request):
    language = request.GET.get("lang", request.COOKIES.get("navbat_lang", "en"))
    if language not in COPY:
        language = "en"
    return {"lang": language, "t": dict(zip(KEYS, COPY[language], strict=True))}
