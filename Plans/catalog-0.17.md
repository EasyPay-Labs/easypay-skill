---
status: in-progress
---

# EasyPay Skill 0.17

## Доменный контекст

Контекст: каждому сценарию партнёра соответствует инструмент с опубликованной схемой.
Инварианты: `first_period` имеет отдельную сумму за корзину и длительность. Новая ссылка на подписку для одного покупателя и многоразовая ссылка имеют разные схемы MCP.
Домены: Тестирование ([проверка каталога](../scripts/check_catalog.py), [публикация зеркала](../DEPLOY.md)).
Источники: [публичный README](../README.md), [проверка каталога](../scripts/check_catalog.py). Проверка сообщает о расхождении имён, формы, обязательности и границ полей первого периода.
Неизвестное: зеркало считается обновлённым после проверки опубликованных байтов и индекса.

## Requirements

- Link directly to the public MCP guide.
- Document reusable RUB links and the four RUB payment and subscription read tools.
- Explain first-period availability, cart totals, receipts and renewals for a link for one buyer. Route separate first-period pricing for reusable links to the Mini App while its MCP schema omits the field.
- Publish the reviewed skill and sync the landing site's copy and discovery digest.

## Verification Criteria

- The skill lists each public tool once and matches the live `tools/list` catalog.
- The public guide resolves directly. The one-buyer subscription schema exposes `first_period`, and the reusable-link flow reflects its own schema.
- The landing site's public copy and discovery digest match the published skill.
