# openweather-api-artem38180

Лёгкий типизированный Python-клиент для **OpenWeatherMap API** без внешних runtime-зависимостей (использует только стандартную библиотеку `urllib`).

- **GitHub репозиторий:** https://github.com/Artem38180/openweather-api-artem38180
- **TestPyPI:** https://test.pypi.org/project/openweather-api-artem38180/
- **Лицензия:** MIT

## Особенности («идеальный PyPI-пакет»)

- Современная `src/`-структура (`pyproject.toml` по PEP 517/621 + `setup.py`/`setup.cfg` для совместимости)
- Поддержка Python **3.8 – 3.13** и всех основных ОС (Linux, Windows, macOS)
- Ноль обязательных зависимостей в рантайме (подходит для удалённого импорта из ЛР-2)
- Строгая типизация (`mypy` + маркер `py.typed` по PEP 561)
- Проверка стиля (`flake8`)
- Покрытие юнит-тестами (`pytest` + `pytest-cov`, порог `fail_under = 95%`)
- CI/CD через GitHub Actions: автоматические проверки и публикация в **TestPyPI**

## Установка

Из TestPyPI:

```bash
pip install -i https://test.pypi.org/simple/ openweather-api-artem38180
```

Из исходников для разработки:

```bash
git clone https://github.com/Artem38180/openweather-api-artem38180.git
cd openweather-api-artem38180
pip install -e ".[dev]"
```

## Быстрый старт

```python
from openweather_artem38180 import OpenWeatherClient, format_weather_summary

client = OpenWeatherClient(api_key="ВАШ_API_КЛЮЧ", units="metric", lang="ru")

# Текущая погода по названию города
weather = client.get_current_weather("Moscow")
print(format_weather_summary(weather))

# Погода по координатам
weather_coords = client.get_weather_by_coords(55.7558, 37.6173)
print(weather_coords.temperature, weather_coords.description)

# Прогноз на 5 дней (с ограничением количества интервалов)
forecast = client.get_forecast("Saint Petersburg", count=4)
for item in forecast.items:
    print(item.timestamp_txt, item.temperature, item.description)
```

## Обработка ошибок

Библиотека предоставляет понятную иерархию исключений:

- `WeatherError` — базовое исключение пакета
- `APIKeyError` — пустой или неверный API-ключ (HTTP 401)
- `CityNotFoundError` — город не найден (HTTP 404)
- `RateLimitError` — превышен лимит запросов (HTTP 429)
- `APIResponseError` — сетевая ошибка или неожиданный ответ API

## Вспомогательные функции

- `kelvin_to_celsius(temp_k)` — перевод из Кельвинов в Цельсии
- `celsius_to_fahrenheit(temp_c)` — перевод из Цельсиев в Фаренгейты
- `fahrenheit_to_celsius(temp_f)` — перевод из Фаренгейтов в Цельсии
- `format_weather_summary(weather)` — красивая строка со сводкой погоды

## Тестирование и проверки качества

```bash
pytest
flake8 src tests
mypy
```

## Сравнение с существующими PyPI-пакетами

Анализ устройства `requests`, `yandex-weather-api` и `python-open-weather` см. в файле [COMPARISON.md](https://github.com/Artem38180/openweather-api-artem38180/blob/main/COMPARISON.md).

## Сборка и публикация в TestPyPI

```bash
python -m build
python -m twine check dist/*
python -m twine upload --repository testpypi dist/*
```

Либо автоматически через GitHub Actions: workflow `.github/workflows/publish-testpypi.yml` (запускается вручную кнопкой **Run workflow** или при пуше тега `v*`).
