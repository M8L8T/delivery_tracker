[Українська](README.md) | [Русский](README.ru.md)

# Delivery Tracker

Кастомное приложение для Frappe Framework (учет заявок на доставку). Работает на чистом Frappe v14/v15+ без установки ERPNext.

## Установка на локальный bench

```bash
cd ~/frappe-bench
bench get-app https://github.com/M8L8T/delivery_tracker.git
bench --site <site_name> install-app delivery_tracker
bench --site <site_name> migrate
```

После установки документ `Delivery Request` доступен через поиск в Frappe Desk. Права по умолчанию настроены для роли `System Manager`.

## API

Метод `delivery_tracker.api.get_delivery_requests` требует авторизации (`@frappe.whitelist()`).  
Токен (`api_key:api_secret`) можно сгенерировать в профиле пользователя: **User -> API Access -> Generate Keys**.

Получить все актуальные заявки (черновики и проведенные, кроме отмененных):

```bash
curl -X GET "http://localhost:8000/api/method/delivery_tracker.api.get_delivery_requests" \
  -H "Authorization: token <api_key>:<api_secret>"
```

Фильтрация по статусу (`Draft`, `In Transit`, `Delivered`, `Cancelled`):

```bash
curl -G "http://localhost:8000/api/method/delivery_tracker.api.get_delivery_requests" \
  --data-urlencode "status=In Transit" \
  -H "Authorization: token <api_key>:<api_secret>"
```

Пример ответа:

```json
{
  "message": [
    {
      "name": "DR-2026-00001",
      "client_name": "Acme LLC",
      "delivery_date": "2026-12-20",
      "status": "In Transit",
      "total_amount": 399.97
    }
  ]
}
```

## Тесты

```bash
bench --site <site_name> run-tests --app delivery_tracker
```
