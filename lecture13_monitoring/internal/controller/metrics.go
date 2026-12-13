package controller

import (
	"net/http"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promhttp"
)

type requestMetrics struct {
	requests *prometheus.CounterVec
	duration *prometheus.HistogramVec
}

func newRequestMetrics(registry *prometheus.Registry) requestMetrics {
	metrics := requestMetrics{
		requests: prometheus.NewCounterVec(prometheus.CounterOpts{
			Name: "http_requests_total",
			Help: "Total number of completed HTTP requests.",
		}, []string{"route", "code"}),
		duration: prometheus.NewHistogramVec(prometheus.HistogramOpts{
			Name:    "http_request_duration_seconds",
			Help:    "HTTP request duration in seconds.",
			Buckets: []float64{0.0001, 0.0005, 0.001, 0.005, 0.01, 0.05, 0.1, 0.5},
		}, []string{"route"}),
	}
	registry.MustRegister(metrics.requests, metrics.duration)

	return metrics
}

func (m requestMetrics) instrument(route string, handler http.HandlerFunc) http.Handler {
	// Привязываем шаблон маршрута один раз, чтобы ID фильма не создавали новые ряды.
	labels := prometheus.Labels{"route": route}
	timed := promhttp.InstrumentHandlerDuration(m.duration.MustCurryWith(labels), handler)
	return promhttp.InstrumentHandlerCounter(m.requests.MustCurryWith(labels), timed)
}
