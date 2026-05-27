"use client";

import { useEffect, useState } from "react";
import Link from "next/link";
import { AppShell } from "./components/AppShell";
import { MovieGrid } from "./components/MovieCard";
import { api, HomeSections, Movie } from "./lib/api";
import { useAuth } from "./lib/useAuth";

export default function HomePage() {
  const { user } = useAuth();
  const [sections, setSections] = useState<HomeSections>({
    new_releases: [],
    top_rated: [],
    popular: [],
    trending: [],
  });
  const [personalized, setPersonalized] = useState<Movie[]>([]);
  const [message, setMessage] = useState("");

  useEffect(() => {
    async function load() {
      try {
        setSections(await api<HomeSections>("/home/sections?limit=4"));
      } catch (err) {
        setMessage(err instanceof Error ? err.message : "Could not load home");
      }
    }

    void load();
  }, []);

  useEffect(() => {
    async function loadPersonalized() {
      if (!user) return;

      try {
        const data = await api<{ items: Movie[]; message?: string }>(
          "/home/personalized?limit=4&days=14"
        );
        setPersonalized(data.items || []);
        if (data.message) setMessage(data.message);
      } catch {
        setPersonalized([]);
      }
    }

    void loadPersonalized();
  }, [user]);

  return (
    <AppShell>
      <section className="hero">
        <div>
          <h2>Movie Mind</h2>
          <p>
            Browse trending films, track a watchlist, rate what you watch, and
            get recommendations from your recent activity.
          </p>
        </div>
        <Link className="button-link primary" href="/movies">
          Browse movies
        </Link>
      </section>

      {message && <div className="notice">{message}</div>}

      {user && (
        <HomeBlock title="For you" href="/movies?view=personalized">
          <MovieGrid movies={personalized} />
        </HomeBlock>
      )}

      <HomeBlock title="Trending" href="/movies?view=trending">
        <MovieGrid movies={sections.trending} />
      </HomeBlock>

      <HomeBlock title="Top rated" href="/movies?view=top_rated">
        <MovieGrid movies={sections.top_rated} />
      </HomeBlock>

      <HomeBlock title="New releases" href="/movies?view=new_releases">
        <MovieGrid movies={sections.new_releases} />
      </HomeBlock>
    </AppShell>
  );
}

function HomeBlock({
  title,
  href,
  children,
}: {
  title: string;
  href: string;
  children: React.ReactNode;
}) {
  return (
    <section className="section">
      <div className="section-head">
        <div>
          <h2>{title}</h2>
          <p className="meta">A quick preview from the backend.</p>
        </div>
        <Link className="button-link" href={href}>
          See more
        </Link>
      </div>
      {children}
    </section>
  );
}
