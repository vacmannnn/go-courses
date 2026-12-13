package usecase

import (
	"slices"

	"github.com/vacmannnn/go-courses/lecture13_monitoring/internal/domain"
)

type Service struct {
	movies []domain.Movie
}

func New() *Service {
	return &Service{
		movies: []domain.Movie{
			{ID: 1, Title: "Inception", Year: 2010},
			{ID: 2, Title: "Interstellar", Year: 2014},
			{ID: 3, Title: "Arrival", Year: 2016},
		},
	}
}

func (s *Service) ListMovies() []domain.Movie {
	return slices.Clone(s.movies)
}

func (s *Service) FindMovie(id int) (domain.Movie, bool) {
	for _, movie := range s.movies {
		if movie.ID == id {
			return movie, true
		}
	}

	return domain.Movie{}, false
}
