-- число событий по event_type и toStartOfHour(event_time)
SELECT event_type, toStartOfHour(event_time) AS hour, count() AS events
FROM events
GROUP BY event_type, hour
ORDER BY hour DESC, event_type ASC
LIMIT 15;