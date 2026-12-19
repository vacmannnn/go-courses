"""Regression cases for the format-independent homework 9 and 10 checks."""
from http.client import BadStatusLine
from pathlib import Path
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import advanced
import check
import smoke


class SmokeTests(unittest.TestCase):
    def test_any_nonblank_get_response(self):
        for body in ("movies", "[]", '{"items": []}', "<html>search</html>"):
            with self.subTest(body=body), mock.patch.object(advanced, "http", return_value=(200, {}, body)):
                smoke.get("http://catalog/search?q=Solaris")

    def test_empty_or_failed_get(self):
        for status, body in ((200, "  "), (404, "missing"), (500, "error")):
            with self.subTest(status=status), mock.patch.object(advanced, "http", return_value=(status, {}, body)):
                with self.assertRaises(AssertionError):
                    smoke.get("http://catalog/metrics")

    def test_like_and_delete_accept_empty_success(self):
        for path, method in (("like", "PUT"), ("like", "DELETE"), ("rating", "DELETE")):
            with mock.patch.object(advanced, "http", return_value=(204, {}, "")) as request:
                smoke.change("http://catalog/movies/1/" + path, method)
                self.assertEqual(request.call_args.args[0].method, method)

    def test_rating_query_fallback(self):
        with mock.patch.object(advanced, "http", side_effect=[(422, {}, ""), (201, {}, "")]) as request:
            smoke.change("http://catalog/movies/1/rating", "PUT")
            self.assertTrue(request.call_args.args[0].full_url.endswith("?rating=8"))

    def test_rating_server_error_is_not_retried(self):
        with mock.patch.object(advanced, "http", return_value=(500, {}, "")) as request:
            with self.assertRaisesRegex(AssertionError, "HTTP 500"):
                smoke.change("http://catalog/movies/1/rating", "PUT")
            request.assert_called_once()

    def test_running_services_ignore_registry_and_stopped_containers(self):
        stack = advanced.Compose.__new__(advanced.Compose)
        stack.services = ["logs", "broker"]
        stack.config = {"services": {"logs": {"image": "grafana/loki:3"},
                                     "broker": {"image": "redpandadata/redpanda:v26"},
                                     "grafana": {"image": "grafana/grafana"}}}
        stack.running("kafka", "redpanda")
        stack.running("loki")
        with self.assertRaisesRegex(AssertionError, "grafana"):
            stack.running("grafana")

    def test_kafka_ui_is_not_a_broker(self):
        stack = advanced.Compose.__new__(advanced.Compose)
        stack.services = ["ui"]
        stack.config = {"services": {"ui": {"image": "provectuslabs/kafka-ui:latest"}}}
        with self.assertRaisesRegex(AssertionError, "kafka"):
            stack.running("kafka", "redpanda")

    def test_non_http_port_before_catalog(self):
        stack = advanced.Compose.__new__(advanced.Compose)
        stack.services = ["catalog"]
        stack.config = {"services": {"catalog": {"ports": [{"target": 9090}, {"target": 8080}]}}}
        stack.roles, stack.prefix, stack.source = {"catalog": "catalog"}, [], None
        with mock.patch.object(advanced, "run", side_effect=["127.0.0.1:9090", "127.0.0.1:8080"]):
            probe = mock.Mock(side_effect=[BadStatusLine("grpc"), True])
            self.assertEqual(stack.http_base("catalog", probe), "http://127.0.0.1:8080")

    def test_wrong_endpoint_does_not_hide_other_results(self):
        def response(request):
            if isinstance(request, str) and request.endswith("/popular-searches"):
                return 500, {}, "error"
            return 200, {}, "ok"

        with tempfile.TemporaryDirectory() as tmp, mock.patch.object(advanced, "Compose") as compose, \
                mock.patch.object(advanced, "http", side_effect=response), mock.patch.object(advanced, "run"), \
                mock.patch.object(advanced, "Upstream"), mock.patch.object(advanced, "list_modules", return_value=[Path(tmp)]):
            compose.return_value.base = "http://catalog"
            compose.return_value.analytics = "http://analytics"
            code, output = advanced.evaluate("task10", Path(tmp))
        tests, _ = check.parse_events(output)
        self.assertEqual(code, 1)
        self.assertEqual(len(tests), 15)
        self.assertEqual([t["name"] for t in tests if t["status"] == "fail"], ["TestCoursePopularSearches"])
        compose.return_value.close.assert_called_once()
