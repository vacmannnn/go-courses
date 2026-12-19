"""Small runtime checks for homework 9 and 10. No response schema required."""
import urllib.request


def get(url):
    from advanced import http, require

    status, _, body = http(url)
    require(200 <= status < 300, f"GET {url}: HTTP {status}")
    require(body.strip(), f"GET {url}: empty response")


def change(url, method):
    from advanced import http, require

    # The assignment does not prescribe a rating payload.
    variants = [("", None)]
    if method == "PUT" and url.endswith("/rating"):
        variants = [("", b'{"rating":8}'), ("?rating=8", None),
                    ("", b'{"score":8}'), ("", b'{"value":8}'), ("", b"8")]
    for suffix, data in variants:
        request = urllib.request.Request(url + suffix, method=method, data=data,
                                         headers={"Content-Type": "application/json", "X-User-ID": "1"})
        status, _, _ = http(request)
        if status not in (400, 415, 422):
            break
    require(200 <= status < 300, f"{method} {url}: HTTP {status}")


def check_stack(number, compose, case):
    from advanced import require

    catalog = compose.base
    case("TestCourseLoadMovies", lambda: get(catalog + "/load-movies?from=1&to=3"))
    case("TestCourseLastMovie", lambda: get(catalog + "/last-movie"))
    case("TestCourseSearch", lambda: get(catalog + "/search?q=Solaris"))

    if number == 9:
        case("TestCourseHome", lambda: get(catalog + "/"))
        case("TestCourseMetrics", lambda: get(catalog + "/metrics"))
        case("TestCourseCatalogLogs", lambda: require(compose.logs().strip(), "No catalog logs"))
        for component in ("Prometheus", "Grafana"):
            case("TestCourse" + component, lambda name=component: compose.running(name.lower()))
    else:
        case("TestCourseKafka", lambda: compose.running("kafka", "redpanda"))
        case("TestCourseEmptySearch", lambda: get(catalog + "/search?q=nomatchxyz"))
        like = catalog + "/movies/1/like"
        rating = catalog + "/movies/1/rating"
        case("TestCourseLike", lambda: change(like, "PUT"))
        case("TestCourseRate", lambda: change(rating, "PUT"))
        case("TestCoursePopularSearches", lambda: get(compose.analytics + "/analytics/popular-searches"))
        case("TestCourseEmptySearches", lambda: get(compose.analytics + "/analytics/empty-searches"))
        case("TestCourseTopRated", lambda: get(compose.analytics + "/analytics/top-rated"))
        case("TestCourseUnlike", lambda: change(like, "DELETE"))
        case("TestCourseDeleteRating", lambda: change(rating, "DELETE"))
