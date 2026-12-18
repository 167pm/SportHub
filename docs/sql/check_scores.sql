SELECT a.id, a.score AS stored_score,
       ROUND((100.0 * SUM(ans.value * ans.weight)
         / (5 * SUM(ans.weight)))::numeric, 2) AS recalculated
FROM assessments a
JOIN answers ans ON ans.assessment_id = a.id
GROUP BY a.id, a.score
ORDER BY a.id;
