# Исследование устройства PyPI-пакетов

Краткий разбор трёх пакетов из задания: `requests`, `yandex-weather-api` и `python-open-weather`.

| Критерий | `requests` | `yandex-weather-api` | `python-open-weather` | Наш `openweather-api-artem38180` |
|---|---|---|---|---|
| **Расположение кода** | `src/requests/` | пакет с `__init__.py` и модулями клиента | простая обёртка над OpenWeather API | `src/openweather_artem38180/` (PEP 517 `src/`-layout) |
| **Конфигурация сборки** | `pyproject.toml` + `setup.py` / `setup.cfg` | `pyproject.toml` / `setup.py` | `setup.py` | `pyproject.toml` (PEP 621) + `setup.py` + `setup.cfg` |
| **Модульность** | разделение на `api.py`, `models.py`, `exceptions.py`, `adapters.py`, `utils.py` | разделение клиента, исключений и моделей данных | компактная структура клиента | `client.py`, `models.py`, `exceptions.py`, `utils.py`, `__version__.py` |
| **Зависимости** | `charset-normalizer`, `idna`, `urllib3`, `certifi` | `requests` / `aiohttp` | `requests` | **0 внешних зависимостей** (только stdlib `urllib`) |
| **Типизация** | частичная | зависит от версии | минимальная | строгая (`mypy` + `py.typed`, PEP 561) |
| **Тесты и CI** | `pytest`, матрица версий Python, GitHub Actions | `pytest`, базовый CI | минимальные/отсутствуют | `pytest` + `pytest-cov` (порог 95%), `flake8`, `mypy`, GitHub Actions (Linux/Windows/macOS, Python 3.9–3.13) |
| **Документация и лицензия** | подробный `README`, docs, Apache-2.0 | `README` с примерами, MIT | `README`, MIT | `README.md` с установкой с TestPyPI и примерами, `LICENSE` (MIT) |

## Выводы

1. **`src/`-структура** защищает от случайного импорта несобранного пакета при запуске тестов.
2. **Единый источник метаданных** (`pyproject.toml`) — современный стандарт, а минимальный `setup.py` сохраняет обратную совместимость.
3. **Разделение ответственности** (`client`, `models`, `exceptions`, `utils`) делает пакет удобным для сопровождения и тестирования.
4. **Отказ от лишних зависимостей** упрощает установку и позволяет без проблем загружать пакет удалённо (ЛР-2).
