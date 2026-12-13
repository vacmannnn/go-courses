# Лекция 13. Мониторинг HTTP-сервиса

Небольшой каталог фильмов с данными в памяти. Сервис отдаёт метрики, Prometheus
периодически забирает их, а Grafana строит графики по запросам к Prometheus.

## Запуск

Нужны запущенный Docker и Docker Compose. Из корня репозитория выполните:

```sh
cd lecture13_monitoring
make run
```

| Что открыть | Адрес |
| --- | --- |
| Каталог | [http://localhost:8080/movies](http://localhost:8080/movies) |
| Swagger UI | [http://localhost:8080/swagger/](http://localhost:8080/swagger/) |
| OpenAPI | [http://localhost:8080/openapi.yaml](http://localhost:8080/openapi.yaml) |
| Метрики сервиса | [http://localhost:8080/metrics](http://localhost:8080/metrics) |
| Prometheus | [http://localhost:9090](http://localhost:9090) |
| Дашборд Grafana | [http://localhost:3000/d/lecture13-monitoring](http://localhost:3000/d/lecture13-monitoring) |

Для входа в учебную Grafana используйте `admin` / `admin`. Порты опубликованы
на `127.0.0.1`. Если один из них занят, задайте другой, например `GRAFANA_PORT=3001 make run`.

## Запросы к сервису

| Запрос | Результат |
| --- | --- |
| `GET /healthz` | Статус сервиса |
| `GET /movies` | Список фильмов |
| `GET /movies/1` | Карточка фильма |
| `GET /movies/999` | `404`, фильм отсутствует |

Запросы можно выполнить через **Try it out** в Swagger UI или через `curl`.
Чтобы на графике появился трафик, оставьте этот цикл работать около минуты:

```sh
while true; do
  curl -sS -o /dev/null http://localhost:8080/movies
  curl -sS -o /dev/null http://localhost:8080/movies/1
  curl -sS -o /dev/null http://localhost:8080/movies/999
  sleep 1
done
```

Остановите цикл через `Ctrl+C`. Счётчик можно посмотреть сразу:

```sh
curl -fsS http://localhost:8080/metrics | grep '^http_requests_total{'
```

Для `/movies/1` и `/movies/999` метка `route` будет одинаковой — `/movies/{id}`.
Метка `code` разделяет ответы `200` и `404` на два ряда. Запросы к Swagger UI и
к самому `/metrics` в эти метрики не входят.

## Prometheus и Grafana

На странице [Targets](http://localhost:9090/targets) проверьте, что цель `catalog`
перешла в `UP`. Prometheus опрашивает её каждые 5 секунд. Для `rate(...[1m])`
дождитесь нескольких опросов. Запрос ниже показывает трафик каталога по
маршрутам и HTTP-статусам:

```promql
sum by (route, code) (rate(http_requests_total{route!="/healthz"}[1m]))
```

Источник данных и дашборд Grafana загружаются из файлов при запуске. Выберите
последние пять минут, чтобы увидеть трафик, ответы с ошибками, задержку и ресурсы каталога.
Панель CPU показывает нагрузку процесса в процентах от одного логического ядра.
Панель RAM показывает резидентную память процесса (RSS).

## Структура кода

- `cmd` собирает зависимости и запускает HTTP-сервер.
- `internal/controller` объявляет маршруты, формирует HTTP-ответы и записывает метрики.
- `internal/usecase` отдаёт список фильмов и ищет фильм по ID.
- `internal/domain` описывает фильм.

Слой внешних адаптеров здесь не нужен, поскольку каталог хранится в памяти.

`make logs` показывает логи всех контейнеров. `make down` останавливает пример.
`make check` запускает проверки Go-модуля локально.
