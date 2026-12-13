package controller

import (
	"encoding/json"
	"net/http"
	"strconv"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/promhttp"

	"github.com/vacmannnn/go-courses/lecture13_monitoring/internal/usecase"
)

func NewRouter(service *usecase.Service, registry *prometheus.Registry) *http.ServeMux {
	mux := http.NewServeMux()
	handler := handler{service: service}
	metrics := newRequestMetrics(registry)

	mux.Handle("GET /healthz", metrics.instrument("/healthz", handler.health))
	mux.Handle("GET /movies", metrics.instrument("/movies", handler.movies))
	mux.Handle("GET /movies/{id}", metrics.instrument("/movies/{id}", handler.movie))
	mux.Handle("GET /metrics", promhttp.HandlerFor(registry, promhttp.HandlerOpts{}))
	registerSwagger(mux)

	return mux
}

type handler struct {
	service *usecase.Service
}

func (h handler) health(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
}

func (h handler) movies(w http.ResponseWriter, _ *http.Request) {
	writeJSON(w, http.StatusOK, h.service.ListMovies())
}

func (h handler) movie(w http.ResponseWriter, r *http.Request) {
	id, err := strconv.Atoi(r.PathValue("id"))
	if err != nil || id < 1 {
		writeJSON(w, http.StatusBadRequest, map[string]string{"error": "movie ID must be a positive integer"})
		return
	}

	movie, ok := h.service.FindMovie(id)
	if !ok {
		writeJSON(w, http.StatusNotFound, map[string]string{"error": "movie not found"})
		return
	}

	writeJSON(w, http.StatusOK, movie)
}

func writeJSON(w http.ResponseWriter, status int, payload any) {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(payload)
}
