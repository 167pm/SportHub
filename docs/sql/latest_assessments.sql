WITH latest AS (
    SELECT a.*, ROW_NUMBER() OVER (
        PARTITION BY a.employee_id
        ORDER BY a.created_at DESC, a.id DESC
    ) AS rn
    FROM assessments a
    JOIN employees e ON e.id = a.employee_id
    WHERE e.club_id = :club_id
      AND a.created_at >= :start_ts
      AND a.created_at < :end_ts
)
SELECT e.id, e.name, l.score,
       RANK() OVER (ORDER BY l.score DESC) AS place
FROM latest l
JOIN employees e ON e.id = l.employee_id
WHERE l.rn = 1
ORDER BY l.score DESC, e.name, e.id;
