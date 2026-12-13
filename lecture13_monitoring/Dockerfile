FROM golang:1.26.4-alpine AS build

WORKDIR /src
COPY go.mod go.sum ./
RUN go mod download
COPY cmd ./cmd
COPY internal ./internal
RUN CGO_ENABLED=0 go build -trimpath -o /catalog ./cmd

FROM alpine:3.24

COPY --from=build /catalog /usr/local/bin/catalog
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/usr/local/bin/catalog"]
