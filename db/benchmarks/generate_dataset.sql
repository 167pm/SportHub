-- Скрипт генерации синтетических записей для нагрузочных замеров (1000 / 5000 / 10000 записей)
-- Вызов: CALL generate_benchmark_responses(1000);

DELIMITER $$

DROP PROCEDURE IF EXISTS generate_benchmark_responses$$

CREATE PROCEDURE generate_benchmark_responses(IN p_rows INT)
BEGIN
    DECLARE i INT DEFAULT 0;
    WHILE i < p_rows DO
        INSERT INTO survey_responses (club_id, employee_id, client_id, criterion_id, score, comment, submitted_at)
        VALUES (
            1 + (i % 2),
            1 + (i % 3),
            1 + (i % 3),
            1 + (i % 3),
            ROUND(3.5 + (RAND() * 1.5), 2),
            CONCAT('Benchmark synthetic feedback #', i + 1),
            NOW() - INTERVAL (i % 30) DAY
        );
        SET i = i + 1;
    END WHILE;
END$$

DELIMITER ;
