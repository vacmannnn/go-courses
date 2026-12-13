package controller

import (
	_ "embed"
	"net/http"

	swaggerfiles "github.com/swaggo/files/v2"
)

//go:embed openapi.yaml
var openAPI []byte

//go:embed swagger.html
var swaggerHTML []byte

func registerSwagger(mux *http.ServeMux) {
	mux.HandleFunc("GET /openapi.yaml", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "application/yaml")
		_, _ = w.Write(openAPI)
	})
	mux.HandleFunc("GET /swagger/{$}", func(w http.ResponseWriter, _ *http.Request) {
		w.Header().Set("Content-Type", "text/html; charset=utf-8")
		_, _ = w.Write(swaggerHTML)
	})
	mux.Handle("GET /swagger/assets/", http.StripPrefix("/swagger/assets/", http.FileServerFS(swaggerfiles.FS)))
}
