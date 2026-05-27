"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { AppShell } from "../components/AppShell";
import { api, splitList } from "../lib/api";
import { useAuth } from "../lib/useAuth";

export default function CreateMoviePage() {
  const { user, isAdmin, ready } = useAuth();
  const [message, setMessage] = useState("");
  const [form, setForm] = useState({
    title: "",
    overview: "",
    release_year: "",
    runtime_minutes: "",
    poster_url: "",
    trailer_url: "",
    genres: "",
    keywords: "",
    directors: "",
    cast: "",
  });

  async function submit(event: FormEvent) {
    event.preventDefault();

    try {
      await api("/movies", {
        method: "POST",
        body: JSON.stringify({
          title: form.title,
          overview: form.overview,
          release_year: form.release_year ? Number(form.release_year) : null,
          runtime_minutes: form.runtime_minutes
            ? Number(form.runtime_minutes)
            : null,
          poster_url: form.poster_url || null,
          trailer_url: form.trailer_url || null,
          genres: splitList(form.genres),
          keywords: splitList(form.keywords),
          directors: splitList(form.directors),
          cast: form.cast
            .split("\n")
            .map((line) => line.trim())
            .filter(Boolean)
            .map((line, index) => {
              const [name, character_name] = line
                .split("|")
                .map((part) => part.trim());
              return {
                name,
                character_name: character_name || null,
                cast_order: index + 1,
              };
            }),
        }),
      });
      setMessage("Movie created");
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Could not create movie");
    }
  }

  if (ready && (!user || !isAdmin)) {
    return (
      <AppShell>
        <section className="section">
          <p className="empty">
            Admin access required. <Link href="/movies">Back to movies</Link>
          </p>
        </section>
      </AppShell>
    );
  }

  return (
    <AppShell>
      <form className="section stack" onSubmit={submit}>
        <div>
          <h2>Create movie</h2>
          <p className="meta">Only admin users can submit movies.</p>
        </div>

        {message && <div className="notice">{message}</div>}

        <div className="form-grid">
          <Field label="Title" value={form.title} onChange={(title) => setForm({ ...form, title })} required />
          <Field label="Release year" value={form.release_year} onChange={(release_year) => setForm({ ...form, release_year })} type="number" />
          <Field label="Runtime minutes" value={form.runtime_minutes} onChange={(runtime_minutes) => setForm({ ...form, runtime_minutes })} type="number" />
          <Field label="Poster URL" value={form.poster_url} onChange={(poster_url) => setForm({ ...form, poster_url })} />
          <Field label="Trailer URL" value={form.trailer_url} onChange={(trailer_url) => setForm({ ...form, trailer_url })} />
          <Field label="Genres" value={form.genres} onChange={(genres) => setForm({ ...form, genres })} placeholder="Drama, Sci-Fi" />
          <Field label="Keywords" value={form.keywords} onChange={(keywords) => setForm({ ...form, keywords })} />
          <Field label="Directors" value={form.directors} onChange={(directors) => setForm({ ...form, directors })} />
          <label className="field full">
            <span>Overview</span>
            <textarea
              value={form.overview}
              onChange={(event) => setForm({ ...form, overview: event.target.value })}
              required
            />
          </label>
          <label className="field full">
            <span>Cast, one per line as name | character</span>
            <textarea
              value={form.cast}
              onChange={(event) => setForm({ ...form, cast: event.target.value })}
            />
          </label>
        </div>
        <button className="primary">Create movie</button>
      </form>
    </AppShell>
  );
}

function Field({
  label,
  value,
  onChange,
  type = "text",
  placeholder,
  required = false,
}: {
  label: string;
  value: string;
  onChange: (value: string) => void;
  type?: string;
  placeholder?: string;
  required?: boolean;
}) {
  return (
    <label className="field">
      <span>{label}</span>
      <input
        type={type}
        value={value}
        placeholder={placeholder}
        required={required}
        onChange={(event) => onChange(event.target.value)}
      />
    </label>
  );
}
