INSERT IGNORE INTO clubs (id, name, city) VALUES
(1, 'СпортКлуб Центр', 'Москва'),
(2, 'Арена Фитнес Север', 'Санкт-Петербург');

INSERT IGNORE INTO employees (id, club_id, full_name, role_name, is_active) VALUES
(1, 1, 'Алексей Смирнов', 'Персональный тренер', 1),
(2, 1, 'Мария Волкова', 'Администратор рецепции', 1),
(3, 2, 'Дмитрий Орлов', 'Инструктор групповых программ', 1);

INSERT IGNORE INTO clients (id, club_id, full_name, visit_count, last_visit_at) VALUES
(1, 1, 'Тестовый Клиент 1', 12, NOW() - INTERVAL 2 DAY),
(2, 1, 'Тестовый Клиент 2', 5, NOW() - INTERVAL 5 DAY),
(3, 2, 'Тестовый Клиент 3', 20, NOW() - INTERVAL 1 DAY);

INSERT IGNORE INTO survey_criteria (id, code, title, weight, max_score, is_active) VALUES
(1, 'POLITENESS', 'Вежливость и коммуникация', 1.20, 5.00, 1),
(2, 'PUNCTUALITY', 'Пунктуальность и организованность', 1.00, 5.00, 1),
(3, 'TECHNIQUE', 'Профессионализм и качество услуги', 1.50, 5.00, 1);

INSERT IGNORE INTO survey_responses (id, club_id, employee_id, client_id, criterion_id, score, comment, submitted_at) VALUES
(1, 1, 1, 1, 1, 5.00, 'Отличная тренировка и внимательный подход', NOW() - INTERVAL 2 DAY),
(2, 1, 1, 1, 3, 4.80, 'Чётко следит за техникой', NOW() - INTERVAL 2 DAY),
(3, 1, 2, 2, 1, 4.50, 'Быстро оформили проход', NOW() - INTERVAL 5 DAY),
(4, 2, 3, 3, 3, 5.00, 'Энергичное занятие', NOW() - INTERVAL 1 DAY);

INSERT INTO employee_competency_scores (employee_id, period_start, period_end, weighted_score, rating_rank)
VALUES
(1, DATE_FORMAT(NOW(), '%Y-%m-01'), LAST_DAY(NOW()), 97.78, 1),
(3, DATE_FORMAT(NOW(), '%Y-%m-01'), LAST_DAY(NOW()), 100.00, 1),
(2, DATE_FORMAT(NOW(), '%Y-%m-01'), LAST_DAY(NOW()), 90.00, 2)
ON DUPLICATE KEY UPDATE weighted_score = VALUES(weighted_score), rating_rank = VALUES(rating_rank);
