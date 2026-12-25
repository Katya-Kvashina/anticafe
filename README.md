# Anticafe Practice — симулятор обслуживания посетителей антикафе

Учебный программный прототип по теме «Работа антикафе». Он не является полнофункциональным POS/CRM и не выполняет реальные платежи. Python и Java работают в оперативной памяти и принимают одинаковые CSV-сценарии. PostgreSQL-модель реализована отдельно.

## Задача

Компания посетителей поступает в антикафе. Ей выделяется один целиком свободный стол с достаточной вместимостью. Если подходящего стола нет, заявка отклоняется (очередь ожидания не предусмотрена). По истечении заданного времени визит завершается и оплачивается, после чего стол освобождается.

Поддерживаются стратегии рассадки:

- `first` / First Fit — первый подходящий стол по возрастанию его идентификатора;
- `best` / Best Fit — подходящий стол минимальной вместимости;
- `worst` / Worst Fit — подходящий стол максимальной вместимости.

При равной вместимости выбирается стол с меньшим ID. Таблицы не объединяются. Время измеряется в целых минутах, деньги — в целых копейках. При одновременном уходе и входе сначала обрабатывается уход. При одинаковом времени входа порядок определяется ID заявки.

Условные тарифы (не цены конкретного заведения):

| Тариф | Цена за минуту на гостя | Максимум на гостя |
| --- | ---: | ---: |
| standard | 3 руб. | нет |
| capped | 4 руб. | 600 руб. |

В симуляции оплата считается успешной в момент выхода. В бизнес-логике завершение визита и подтверждение оплаты разделены, предусмотрена проверка неуспешной и повторной оплаты. Состояние до успешной оплаты — awaiting_payment. В Java освобождением стола управляет Simulator, состояние визита хранит Visit.

## Требования

- Python 3.12+;
- JDK 21 (javac и java); Maven опционален;
- Matplotlib для аналитики: `python -m pip install -r analytics/requirements.txt`;
- PostgreSQL 17 или Docker Compose только для SQL-модели;
- diagrams.net (draw.io) для редактирования диаграмм; Inkscape только при повторной генерации PNG.

Внешние библиотеки не нужны для алгоритмической части и тестов. Java тесты реализованы без JUnit, с простым автономным тестовым запускателем; Maven не обязателен.

## Полный запуск (PowerShell / Bash)

Из корневой папки проекта:

```
python -m pip install -r analytics/requirements.txt
python scripts/run_all.py
```

Скрипт проверит Python, скомпилирует Java, выполнит тестовые сценарии, сгенерирует входные данные, запустит обе реализации на демонстрационном и трёх сравнительных сценариях, сопоставит CSV и сформирует графики и PNG журналов.

В среде, где есть модуль jdk.compiler, но отсутствует исполняемый javac, скрипт использует эквивалентный запуск компилятора через `java -m jdk.compiler/com.sun.tools.javac.Main`.

### Отдельные операции

```powershell
python -m unittest discover -s python -v
python analytics/generate_scenarios.py
python python/main.py scenarios/example --output results/python
# JDK 21, PowerShell:
New-Item -ItemType Directory -Force java/target/classes
$src = Get-ChildItem java/src -Recurse -Filter *.java | ForEach-Object FullName
javac -encoding UTF-8 -d java/target/classes $src
java -cp java/target/classes anticafe.SimulationTest
java -cp java/target/classes anticafe.Main scenarios/example results/java
python scripts/compare_results.py results/python results/java
python analytics/analyze.py
python scripts/render_test_logs.py
```

Для Bash компиляция: `mkdir -p java/target/classes; javac -encoding UTF-8 -d java/target/classes $(find java/src -name '*.java')`.

## Сценарии и CSV

`scenarios/example/` — 11 заявок, включая группу, превышающую вместимость любого стола.
`scenarios/experiments/{low,medium,high}/` — по 120 заявок (375 человек), 6 столов общей вместимостью 24 места. Столы в порядке ID: 4,2,6,4,2,6. Состав групп и длительности идентичны во всех потоках. Seed 42 — размер и длительность, выбор тарифа; seed 2026 — интервалы. Интервалы 30–45, 12–20 и 5–9 мин; продолжительность 30–180 мин; группы 1–6 чел.

- `tables.csv`: id,capacity.
- `requests.csv`: id,arrival,size,duration,tariff.
- `*_visits.csv`: исходные данные, статус (paid/rejected), стол, время начала/окончания, сумма в копейках.
- `*_timeline.csv`: minute, occupied_tables, reserved_seats (ёмкость занятых столов), occupied_seats (число гостей), revenue_kop.
- `summary.csv`: доля обслуженных групп, количество гостей, выручка, средняя загрузка всего заведения, использование мест за закреплёнными столами. Горизонт для каждой нагрузки — максимум arrival+duration по всем входным заявкам, одинаковый у всех стратегий. Результаты отражают только модель, не прогноз реального заведения.

## Работа с PostgreSQL

SQL-скрипты `01_schema.sql` и `02_seed.sql` рассчитаны на чистую учебную базу. Модель содержит справочники столов и тарифов, заявки, посещения, оплату, индексы, представления и функции регистрации, окончания, отказа и оплаты. Денежные значения в копейках. Дата учёта выручки — по московскому времени.

Если установлен Docker:

```powershell
docker compose up -d --wait
docker compose exec -T postgres psql -U study -d anticafe_study -v ON_ERROR_STOP=1
```

В psql после завершения инициализации можно выполнить `SELECT * FROM anticafe.available_tables;`. Для прогонки файлов на Windows PowerShell:

```powershell
Get-Content -Raw -Encoding UTF8 sql/03_demo.sql | docker compose exec -T postgres psql -U study -d anticafe_study -v ON_ERROR_STOP=1
Get-Content -Raw -Encoding UTF8 sql/04_test.sql | docker compose exec -T postgres psql -U study -d anticafe_study -v ON_ERROR_STOP=1
docker compose down
```

На Linux/macOS замените Get-Content на cat. Для ручного запуска (psql в PATH) создайте чистую учебную базу и используйте `psql -d anticafe_study -v ON_ERROR_STOP=1 -f sql/01_schema.sql`, затем файлы 02, 03, 04 по порядку. Демонстрация и SQL smoke-тесты откатываются. Пароль Compose предназначен только для локального макета; не используйте его для реального сервера.

**Проверено в среде подготовки:** Python и Java, 12 тестовых сценариев для каждого, полное совпадение 24 пар CSV. PostgreSQL и Docker в данной среде отсутствуют: SQL подготовлен и статически проверен, но динамический SQL smoke-test следует отдельно выполнить на PostgreSQL 17.

## Диаграммы и результаты

`docs/diagrams/raw` — редактируемые .drawio; `docs/diagrams/png` — PNG-копии; `scripts/generate_diagrams.py` — единый генератор (требует Inkscape). Номера 03–12 соответствуют рисункам отчёта. Рисунки 01–02 — скриншоты интерфейсов существующих решений (вставить самостоятельно).

`results/tests/13_python_tests.png`, `14_java_tests.png`, `15_compare_results.png` — иллюстрации реальных журналов прогонов.
`results/analytics/served.png`, `seat_efficiency.png`, `revenue.png`, `timeline.png`, `occupancy.png` — рисунки 16–20.
