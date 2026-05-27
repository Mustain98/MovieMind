"use client";

import { FormEvent, Suspense, useEffect, useState } from "react";
import { useSearchParams } from "next/navigation";
import { AppShell } from "../components/AppShell";
import { MovieGrid } from "../components/MovieCard";
import { api, HomeSections, Movie } from "../lib/api";
import { useAuth } from "../lib/useAuth";

const labels: Record<string, string> = {
  all: "All movies",
  new_releases: "New releases",
  top_rated: "Top rated",
  popular: "Popular",
  trending: "Trending",
  personalized: "For you",
};

export default function MoviesPage() {
  return (
    <Suspense fallback={<MoviesFallback />}>
      <MoviesContent />
    </Suspense>
  );
}

function MoviesFallback() {
  return (
    <AppShell>
      <section className="section">
        <p className="empty">Loading movies...</p>
      </section>
    </AppShell>
  );
}

function MoviesContent() {
  const searchParams = useSearchParams();
  const initialView = searchParams.get("view") || "all";
  const { user } = useAuth();
  const [view, setView] = useState(initialView);
  const [query, setQuery] = useState("");
  const [movies, setMovies] = useState<Movie[]>([]);
  const [message, setMessage] = useState("");

  async function load(nextView = view) {
    setMessage("");

    try {
      if (nextView === "all") {
        setMovies(await api<Movie[]>("/movies?limit=60"));
        return;
      }

      if (nextView === "personalized") {
        const data = await api<{ items: Movie[]; message?: string }>(
          "/home/personalized?limit=40&days=14"
        );
        setMovies(data.items || []);
        if (data.message) setMessage(data.message);
        return;
      }

      const data = await api<HomeSections>("/home/sections?limit=40");
      setMovies((data as Record<string, Movie[]>)[nextView] || []);
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Could not load movies");
    }
  }

  async function search(event: FormEvent) {
    event.preventDefault();
    if (!query.trim()) {
      await load(view);
      return;
    }

    try {
      setMovies(
        await api<Movie[]>(
          `/movies/search?query=${encodeURIComponent(query)}&limit=40`
        )
      );
      setMessage("Search results");
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Search failed");
    }
  }

  useEffect(() => {
    void load(initialView);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [initialView]);

  function changeView(nextView: string) {
    setView(nextView);
    setQuery("");
    void load(nextView);
  }

  return (
    <AppShell>
      <section className="section">
        <div className="section-head">
          <div>
            <h2>{labels[view] || "Movies"}</h2>
            <p className="meta">Browse, search, then open a movie for details.</p>
          </div>
        </div>

        <form className="searchbar roomy" onSubmit={search}>
          <input
            value={query}
            onChange={(event) => setQuery(event.target.value)}
            placeholder="Search movies"
          />
          <button className="primary">Search</button>
        </form>

        <div className="tabs">
          {["all", "trending", "top_rated", "popular", "new_releases"].map(
            (item) => (
              <button
                key={item}
                className={view === item ? "primary" : ""}
                onClick={() => changeView(item)}
              >
                {labels[item]}
              </button>
            )
          )}
          {user && (
            <button
              className={view === "personalized" ? "primary" : ""}
              onClick={() => changeView("personalized")}
            >
              For you
            </button>
          )}
        </div>
      </section>

      {message && <div className="notice">{message}</div>}

      <section className="section">
        <MovieGrid movies={movies} />
      </section>
    </AppShell>
  );
}
