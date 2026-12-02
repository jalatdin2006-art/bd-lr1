import psycopg


class AppError(Exception):
    pass


GENERAL = {
    "23505": "Нарушена уникальность (UNIQUE)",
    "23502": "Не заполнено обязательное поле (NOT NULL)",
    "23514": "Значение не прошло проверку (CHECK)",
    "23503": "Нарушена ссылочная целостность (FOREIGN KEY)",
    "23001": "Нарушена ссылочная целостность (RESTRICT)",
    "22P02": "Несоответствие типов: значение имеет неверный формат",
    "22007": "Несоответствие типов: неверный формат даты, времени или интервала",
    "22008": "Несоответствие типов: дата или время вне допустимого диапазона",
    "22003": "Несоответствие типов: число не помещается в столбец",
    "22001": "Несоответствие типов: строка длиннее допустимого",
    "42P01": "Таблица не найдена — сначала создайте схему и таблицы",
    "42704": "Тип данных не найден — сначала создайте схему и таблицы",
}

DETAILS = {
    "analyst_full_name_check": "ФИО должно содержать не менее 5 символов",
    "analyst_email_check": "e-mail указан в неверном формате",
    "analyst_email_key": "аналитик с таким e-mail уже зарегистрирован",
    "detector_code_check": "код: заглавная латинская буква и ещё 2–31 символ из A–Z, 0–9, «_», «-»",
    "detector_code_key": "детектор с таким кодом уже есть",
    "detector_params_count_check": "число параметров должно быть больше нуля",
    "traffic_capture_capture_name_key": "захват с таким названием уже есть",
    "traffic_capture_vectors_check": "отметьте хотя бы один вектор атаки",
    "traffic_capture_packets_mln_check": "объём трафика должен быть больше нуля",
    "traffic_capture_target_ports_check": "порты должны быть в диапазоне 1–65535",
    "traffic_capture_check": "дата окончания захвата раньше даты начала",
    "experiment_detector_id_name_key": "у этого детектора уже есть эксперимент с таким названием",
    "experiment_detector_id_fkey": "выбранный детектор не существует",
    "experiment_capture_id_fkey": "выбранный захват трафика не существует",
    "experiment_owner_id_fkey": "выбранный аналитик не существует",
    "trial_attempt_check": "номер попытки должен быть от 1 до 50",
    "trial_experiment_id_attempt_key": "в этом эксперименте уже есть попытка с таким номером",
    "trial_experiment_id_fkey": "выбранный эксперимент не существует",
    "trial_train_time_check": "время обучения не может быть отрицательным",
    "trial_accuracy_check": "accuracy должна быть от 0 до 1",
    "trial_f1_check": "F1 должна быть от 0 до 1",
    "trial_fp_rate_check": "доля ложных срабатываний должна быть от 0 до 1",
    "trial_threshold_check": "порог должен быть строго между 0 и 1",
    "trial_finished_has_metrics": "у завершённого испытания должны быть указаны accuracy и F1",
}

FIELDS = {
    "full_name": "ФИО", "email": "E-mail", "code": "Код", "title": "Название", "family": "Семейство",
    "capture_name": "Название захвата", "vectors": "Векторы атак", "packets_mln": "Объём",
    "captured_from": "Начало", "captured_to": "Окончание", "detector_id": "Детектор",
    "capture_id": "Захват", "name": "Название", "focus_vector": "Вектор", "experiment_id": "Эксперимент",
    "attempt": "Попытка",
}


# Человекопонятный текст ошибки
def explain(exc, action="save"):
    if isinstance(exc, psycopg.OperationalError) and not getattr(exc, "sqlstate", None):
        return "Нет связи с сервером PostgreSQL. Проверьте, что сервер запущен и параметры подключения верны."
    code = getattr(exc, "sqlstate", None) or ""
    diag = getattr(exc, "diag", None)
    constraint = getattr(diag, "constraint_name", None)
    column = getattr(diag, "column_name", None)
    if code in ("23503", "23001") and action == "delete":
        return ("Удаление запрещено ссылочной целостностью (ON DELETE RESTRICT / NO ACTION): "
                f"на эту запись ссылаются другие строки (ограничение {constraint}).")
    head = GENERAL.get(code)
    if head is None:
        if code.startswith("08"):
            return "Соединение с PostgreSQL потеряно. Подключитесь заново."
        return f"Ошибка базы данных [{code or '—'}]: {exc}"
    if constraint in DETAILS:
        return f"{head}: {DETAILS[constraint]}."
    if code == "23502" and column:
        return f"{head}: «{FIELDS.get(column, column)}»."
    return head + "."
