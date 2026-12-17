[Українська](README.md) | [Русский](README.ru.md)

# Delivery Tracker

Кастомний застосунок для Frappe Framework для обліку заявок на доставку. Працює на чистому Frappe v14/v15+ без встановлення ERPNext.

## Встановлення на локальний bench

```bash
cd ~/frappe-bench
bench get-app https://github.com/M8L8T/delivery_tracker.git
bench --site <site_name> install-app delivery_tracker
bench --site <site_name> migrate
```

Після встановлення документ `Delivery Request` доступний через пошук у Frappe Desk. Права за замовчуванням налаштовані для ролі `System Manager`.

## API

Метод `delivery_tracker.api.get_delivery_requests` потребує авторизації (`@frappe.whitelist()`).  
Токен (`api_key:api_secret`) можна згенерувати в профілі користувача: **User -> API Access -> Generate Keys**.

Отримати всі актуальні заявки (чернетки та проведені, крім скасованих):

```bash
curl -X GET "http://localhost:8000/api/method/delivery_tracker.api.get_delivery_requests" \
  -H "Authorization: token <api_key>:<api_secret>"
```

Фільтрація за статусом (`Draft`, `In Transit`, `Delivered`, `Cancelled`):

```bash
curl -G "http://localhost:8000/api/method/delivery_tracker.api.get_delivery_requests" \
  --data-urlencode "status=In Transit" \
  -H "Authorization: token <api_key>:<api_secret>"
```

Приклад відповіді:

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

## Тести

```bash
bench --site <site_name> run-tests --app delivery_tracker
```
