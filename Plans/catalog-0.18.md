---
status: reviewed
---

# First period for reusable RUB subscription links

## Доменный контекст

Контекст: параметр первого периода доступен у двух разных инструментов с собственными схемами.
Инварианты: у многоразовой ссылки каждый покупатель получает свою подписку. Обычная цена сохраняется в `unit_amount`.
Источники: [справка MCP](../README.md), [проверка опубликованных схем](../scripts/check_catalog.py).
Неизвестное: контрольная сумма зеркала проверяется после публикации.

## Verification Criteria

- The reusable tool's optional object has the documented integer fields and limits.
- The skill describes the first receipt, renewal price, and idempotent reuse of the token.
- The landing mirror and discovery index match the published version.
