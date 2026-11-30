# Контракт взаимодействия (анкетирование и расчёт)

## Отправка анкеты клиента
- **Метод:** `POST /local/api/survey/submit.php`
- **Тело запроса (JSON):**
  ```json
  {
    "club_id": 1,
    "employee_id": 1,
    "client_id": 1,
    "criterion_id": 1,
    "score": 5.0,
    "comment": "Отличная тренировка"
  }
  ```
- **Успешный ответ (`201 Created`):**
  ```json
  {
    "status": "ok",
    "response_id": 105
  }
  ```
