# DummyJSON API Tests

API-проверки публичного сервиса [DummyJSON](https://dummyjson.com): авторизация, профиль пользователя, CRUD корзины, негативные сценарии.

## Опыт

| Направление | Опыт |
|---|---|
| Ручное тестирование | Да, 5+ лет (web, mobile, API, автоматизация) |
| Нагрузочное тестирование | Да (JMeter, k6) |
| Тестирование безопасности | нет |

## Стек

- Python 3.11+
- pytest
- requests

## Установка и запуск

```bash
pip install -r requirements.txt
pytest
```

С подробным выводом:

```bash
pytest -v
```

## Реализованные проверки

### Auth

| # | Метод | Сценарий |
|---|---|---|
| 1 | `POST /auth/login` | Успешная авторизация: 200, `accessToken`, `refreshToken`, корректный `username` |
| 2 | `POST /auth/login` | Неверный пароль: 400, `Invalid credentials` |
| 3 | `GET /auth/me` | С Bearer-токеном: 200, данные совпадают с сессией, токен не возвращается |
| 4 | `GET /auth/me` | Без токена: 401, `Access Token is required` |

### Carts

| # | Метод | Сценарий |
|---|---|---|
| 5 | `GET /carts/user/{userId}` | Список корзин пользователя, `userId` в каждой записи |
| 6 | `GET /carts/{cartId}` | Корзина по id: структура, согласованность `totalProducts` / `totalQuantity` |
| 7 | `POST /carts/add` | Создание корзины: 201, расчёт количества и состава |
| 8 | `PUT /carts/{cartId}` | Обновление с `merge: true`: новый товар добавлен |
| 9 | `DELETE /carts/{cartId}` | Удаление: `isDeleted: true`, `deletedOn` заполнен |

### Негативные

| Сценарий | Ожидание | Фактическое поведение API |
|---|---|---|
| `GET /carts/99999` | 404 | 404, cart not found |
| `POST /carts/add` без `userId` | 400 | 400, `User id is required` |
| `PUT /carts/{id}` с невалидным `products` | 400 | 400, валидация формата массива |
| `POST /carts/add` с `quantity: -1` | 400 | **201** — API принимает отрицательное количество и считает отрицательный `total`. Тест фиксирует дефект валидации, не падает |

## Структура

```
.
├── config.py          # URL, тестовые данные
├── conftest.py        # session, auth fixtures
├── tests/
│   ├── test_auth.py
│   └── test_carts.py
├── requirements.txt
└── pytest.ini
```

## Примечания

- `POST /carts/add`, `PUT`, `DELETE` — симуляция: данные не сохраняются на сервере. Для чтения/обновления/удаления используется существующий `cartId = 1`.
- Тесты независимы от порядка запуска, кроме общей session-fixture авторизации.
