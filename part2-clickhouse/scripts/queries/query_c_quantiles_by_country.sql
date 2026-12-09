-- квантили amount (0.5, 0.9, 0.99) по странам
SELECT country, quantiles(0.5, 0.9, 0.99)(amount) AS amount_quantiles
FROM events
GROUP BY country
ORDER BY country;