package main

import (
	"log"
	"net/http"
	"time"

	"github.com/prometheus/client_golang/prometheus"
	"github.com/prometheus/client_golang/prometheus/collectors"

	"github.com/vacmannnn/go-courses/lecture13_monitoring/internal/controller"
	"github.com/vacmannnn/go-courses/lecture13_monitoring/internal/usecase"
)

func main() {
	service := usecase.New()
	registry := prometheus.NewRegistry()
	registry.MustRegister(collectors.NewProcessCollector(collectors.ProcessCollectorOpts{}))
	server := http.Server{
		Addr:              ":8080",
		Handler:           controller.NewRouter(service, registry),
		ReadHeaderTimeout: 5 * time.Second,
	}

	log.Printf("movie catalog listening on %s", server.Addr)
	log.Fatal(server.ListenAndServe())
}
