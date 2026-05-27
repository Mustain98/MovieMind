"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "../components/AppShell";
import { MovieGrid } from "../components/MovieCard";
import { api, getMovieId, Movie } from "../lib/api";
import { useAuth } from "../lib/useAuth";

export default function WatchlistPage() {
  const { user, ready } = useAuth();
  const [movies, setMovies] = useState<Movie[]>([]);
  const [message, setMessage] = useState("");

  async function load() {
    try {
      setMovies(await api<Movie[]>("/movies/watchlist/me"));
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Could not load watchlist");
    }
  }

  async function remove(movie: Movie) {
    try {
      await api(`/movies/${getMovieId(movie)}/watchlist`, { method: "DELETE" });
      await load();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Could not remove movie");
    }
  }

  useEffect(() => {
    if (user) void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [user]);

  return (
    <AppShell>
      <section className="section stack">
        <div className="section-head">
          <div>
            <h2>Watchlist</h2>
            <p className="meta">Movies you saved.</p>
          </div>
        </div>

        {message && <div className="notice error">{message}</div>}
        {ready && !user && (
          <p className="empty">
            Sign in to manage a watchlist. <Link href="/login">Sign in</Link>
          </p>
        )}

        {user && (
          <>
            <div className="watchlist-actions">
              {movies.map((movie) => (
                <div className="notice" key={getMovieId(movie)}>
                  <strong>{movie.title}</strong>
                  <button className="danger" onClick={() => remove(movie)}>
                    Remove
                  </button>
                </div>
              ))}
            </div>
            <MovieGrid movies={movies} />
          </>
        )}
      </section>
    </AppShell>
  );
}
