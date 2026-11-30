<?php

declare(strict_types=1);

namespace SportClub\Quality;

class CompetencyCalculator
{
    /**
     * Рассчитывает взвешенный индекс компетентности сотрудника (в процентах от 0 до 100).
     *
     * @param array<int, array{score: float, weight: float, max_score: float}> $evaluations
     */
    public function calculateWeightedIndex(array $evaluations): float
    {
        if (empty($evaluations)) {
            return 0.0;
        }

        $weightedSum = 0.0;
        $maxWeightedSum = 0.0;

        foreach ($evaluations as $item) {
            $score = (float) ($item['score'] ?? 0.0);
            $weight = (float) ($item['weight'] ?? 1.0);
            $maxScore = (float) ($item['max_score'] ?? 5.0);

            if ($weight <= 0 || $maxScore <= 0) {
                continue;
            }

            $normalized = min(max($score / $maxScore, 0.0), 1.0);
            $weightedSum += $normalized * $weight;
            $maxWeightedSum += $weight;
        }

        if ($maxWeightedSum === 0.0) {
            return 0.0;
        }

        return round(($weightedSum / $maxWeightedSum) * 100, 2);
    }

    /**
     * Формирует рейтинг сотрудников по убыванию индекса компетентности.
     *
     * @param array<int, array{employee_id: int, weighted_score: float}> $scores
     * @return array<int, array{employee_id: int, weighted_score: float, rank: int}>
     */
    public function rankEmployees(array $scores): array
    {
        usort($scores, static fn(array $a, array $b): int => $b['weighted_score'] <=> $a['weighted_score']);

        $result = [];
        $rank = 1;
        foreach ($scores as $index => $row) {
            if ($index > 0 && $row['weighted_score'] < $scores[$index - 1]['weighted_score']) {
                $rank = $index + 1;
            }
            $result[] = [
                'employee_id' => (int) $row['employee_id'],
                'weighted_score' => (float) $row['weighted_score'],
                'rank' => $rank,
            ];
        }

        return $result;
    }
}
