<?php

declare(strict_types=1);

require_once __DIR__ . '/../bitrix/local/modules/sportclub.quality/lib/CompetencyCalculator.php';

use SportClub\Quality\CompetencyCalculator;

$calculator = new CompetencyCalculator();

$evaluations = [
    ['score' => 5.0, 'weight' => 1.2, 'max_score' => 5.0],
    ['score' => 4.8, 'weight' => 1.5, 'max_score' => 5.0],
];

$index = $calculator->calculateWeightedIndex($evaluations);
if (abs($index - 97.78) > 0.01) {
    fwrite(STDERR, "Ошибка расчёта индекса: ожидалось 97.78, получено {$index}\n");
    exit(1);
}

$ranked = $calculator->rankEmployees([
    ['employee_id' => 2, 'weighted_score' => 90.00],
    ['employee_id' => 1, 'weighted_score' => 97.78],
]);

if ($ranked[0]['employee_id'] !== 1 || $ranked[0]['rank'] !== 1) {
    fwrite(STDERR, "Ошибка ранжирования сотрудников\n");
    exit(1);
}

echo "OK: all CompetencyCalculator tests passed.\n";
