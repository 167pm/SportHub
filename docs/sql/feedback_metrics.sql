SELECT club_id, COUNT(*) AS count,
       ROUND(100.0 * SUM(CASE WHEN rating >= 4
          THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2) AS csat,
       ROUND(100.0 * (SUM(CASE WHEN recommendation >= 9
          THEN 1 ELSE 0 END) - SUM(CASE WHEN recommendation <= 6
          THEN 1 ELSE 0 END)) / NULLIF(COUNT(*), 0), 2) AS nps,
       ROUND(AVG(rating), 2) AS average
FROM feedback
WHERE club_id = :club_id
  AND created_at >= :start_ts AND created_at < :end_ts
GROUP BY club_id;
