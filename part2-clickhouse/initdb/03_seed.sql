-- Генерация 10_000_000 записей
-- в соответствии с категориями: view 50%, click 25%, add_to_cart 10%, purchase 10%, refund 5%
-- user_id в диапазоне 1..100000
-- время 2026-09-01..2026-11-30 (3 месяца)
INSERT INTO events
SELECT
    event_time,
    event_type,
    user_id,
    country,
    if(event_type IN ('view', 'click'),
       toDecimal64(0, 2),
       toDecimal64(round(exp(3 + randNormal(0, 1) * 1.5), 2), 2)) AS amount
FROM
(
    SELECT
        toDateTime('2026-09-01 00:00:00') + toIntervalSecond(rand() % 7862400) AS event_time,
        multiIf(w < 50, 'view',
                w < 75, 'click',
                w < 85, 'add_to_cart',
                w < 95, 'purchase',
                'refund') AS event_type,
        1 + rand() % 100000 AS user_id,
        arrayElement(['RU', 'US', 'DE', 'CN', 'IN', 'BR'], 1 + rand() % 6) AS country
    FROM
    (
        SELECT rand() % 100 AS w
        FROM numbers(10000000)
    )
);
