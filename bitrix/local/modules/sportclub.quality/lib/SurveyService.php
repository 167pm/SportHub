<?php

declare(strict_types=1);

namespace SportClub\Quality;

use InvalidArgumentException;

class SurveyService
{
    public function validateSubmission(int $clubId, int $employeeId, int $criterionId, float $score, float $maxScore = 5.0): void
    {
        if ($clubId <= 0 || $employeeId <= 0 || $criterionId <= 0) {
            throw new InvalidArgumentException('Некорректные идентификаторы клуба, сотрудника или критерия.');
        }

        if ($score < 0.0 || $score > $maxScore) {
            throw new InvalidArgumentException('Оценка выходит за допустимый диапазон.');
        }
    }
}
