"""Small happy-path checks for the HTML and Kafka homework steps."""
import urllib.parse
import uuid


def search_analytics(catalog, analytics):
    from advanced import eventually, expect_search, films, http, require

    query = "missing" + uuid.uuid4().hex[:12]
    expect_search(films(catalog, "/search?q=" + query), [])

    def contains_query(path):
        status, _, body = http(analytics + "/analytics/" + path)
        require(status == 200, "Expected HTTP 200 from " + path)
        require(query in body.lower(), "Missing search " + query + " in " + path)
        return True

    for path in ("popular-searches", "empty-searches"):
        eventually(lambda: contains_query(path))


def basic_cache(base, docker):
    from advanced import MOVIES, expect_search, films, require

    first = films(base, "/search?q=Solaris")
    expect_search(first, [MOVIES[0]])
    second = films(base, "/search?q=Solaris")
    require(first == second, "Repeated search returned different results")
    ttls = docker.redis_ttls()
    require(any(3500 <= ttl <= 3600 for ttl in ttls.values()), "No Redis response cache entry with a one-hour TTL")


def html_search(base):
    from advanced import FormParser, http, require

    status, headers, body = http(base + "/")
    require(status == 200 and "text/html" in headers.get("Content-Type", ""),
            "GET / must serve the HTML search form")
    parser = FormParser()
    parser.feed(body)
    require(parser.action is not None and parser.query, "Expected a form with input name=q")
    target = urllib.parse.urlsplit(urllib.parse.urljoin(base + "/", parser.action))
    origin = urllib.parse.urlsplit(base)
    require((target.scheme, target.netloc) == (origin.scheme, origin.netloc), "Form must submit to this service")
    for query in ("Solaris", "Tarkovsky"):
        parameters = urllib.parse.parse_qsl(target.query, keep_blank_values=True)
        parameters = [(key, value) for key, value in parameters if key != "q"] + [("q", query)]
        url = urllib.parse.urlunsplit(target._replace(query=urllib.parse.urlencode(parameters), fragment=""))
        status, headers, body = http(url)
        require(status == 200 and "text/html" in headers.get("Content-Type", "") and "Solaris" in body,
                "HTML search by title/director must show the matching movie: " + query)
