import Link from "next/link";
import { genreNames, getMovieId, Movie } from "../lib/api";

export function Poster({ movie }: { movie: Movie }) {
  if (movie.poster_url) {
    return (
      <div className="poster">
        <img src={movie.poster_url} alt="" />
      </div>
    );
  }

  return <div className="poster">No poster</div>;
}

export function MovieCard({ movie }: { movie: Movie }) {
  const id = getMovieId(movie);

  return (
    <article className="movie-card">
      <Poster movie={movie} />
      <div className="movie-body">
        <h3>{movie.title}</h3>
        <p>{movie.overview}</p>
        <div className="pills">
          {movie.release_year && <span className="pill">{movie.release_year}</span>}
          <span className="pill">
            Rating {movie.average_rating?.toFixed?.(1) ?? "0.0"}
          </span>
          {typeof movie.score === "number" && (
            <span className="pill">Score {movie.score.toFixed(2)}</span>
          )}
        </div>
        <div className="pills">
          {genreNames(movie)
            .slice(0, 3)
            .map((genre) => (
              <span className="pill" key={genre}>
                {genre}
              </span>
            ))}
        </div>
        {movie.reason && <p className="meta">{movie.reason}</p>}
        {id && (
          <Link className="button-link primary" href={`/movies/${id}`}>
            Details
          </Link>
        )}
      </div>
    </article>
  );
}

export function MovieGrid({ movies }: { movies: Movie[] }) {
  if (!movies.length) return <p className="empty">No movies found.</p>;

  return (
    <div className="grid">
      {movies.map((movie) => (
        <MovieCard key={`${getMovieId(movie)}-${movie.title}`} movie={movie} />
      ))}
    </div>
  );
}
