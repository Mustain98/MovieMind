"use client";

import { FormEvent, useEffect, useState } from "react";
import { useParams } from "next/navigation";
import { AppShell } from "../../components/AppShell";
import { MovieGrid, Poster } from "../../components/MovieCard";
import { api, Comment, genreNames, getMovieId, Movie } from "../../lib/api";
import { useAuth } from "../../lib/useAuth";

export default function MovieDetailPage() {
  const params = useParams<{ id: string }>();
  const { user, isAdmin } = useAuth();
  const [movie, setMovie] = useState<Movie | null>(null);
  const [comments, setComments] = useState<Comment[]>([]);
  const [similar, setSimilar] = useState<Movie[]>([]);
  const [comment, setComment] = useState("");
  const [rating, setRating] = useState(5);
  const [message, setMessage] = useState("");

  async function load() {
    try {
      const [detail, commentData, similarData] = await Promise.all([
        api<Movie>(`/movies/${params.id}`),
        api<Comment[]>(`/movies/${params.id}/comments`),
        api<{ items: Movie[] }>(`/movies/${params.id}/similar?limit=6`).catch(
          () => ({ items: [] })
        ),
      ]);
      setMovie(detail);
      setComments(commentData);
      setSimilar(similarData.items || []);
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Could not load movie");
    }
  }

  useEffect(() => {
    void load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [params.id]);

  async function saveRating() {
    if (!movie) return;

    try {
      await api(`/movies/${getMovieId(movie)}/rate?rating=${rating}`, {
        method: "POST",
      });
      setMessage("Rating saved");
      await load();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Rating failed");
    }
  }

  async function saveWatchlist() {
    if (!movie) return;

    try {
      await api(`/movies/${getMovieId(movie)}/watchlist`, { method: "POST" });
      setMessage("Added to watchlist");
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Could not save");
    }
  }

  async function postComment(event: FormEvent) {
    event.preventDefault();
    if (!comment.trim() || !movie) return;

    try {
      await api(`/movies/${getMovieId(movie)}/comments`, {
        method: "POST",
        body: JSON.stringify({ content: comment }),
      });
      setComment("");
      setMessage("Comment posted");
      await load();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Comment failed");
    }
  }

  async function deleteComment(commentId: string) {
    try {
      await api(`/movies/comments/${commentId}`, { method: "DELETE" });
      setMessage("Comment deleted");
      await load();
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Delete failed");
    }
  }

  if (!movie) {
    return (
      <AppShell>
        <section className="section">
          <p className="empty">{message || "Loading movie..."}</p>
        </section>
      </AppShell>
    );
  }

  return (
    <AppShell>
      {message && <div className="notice">{message}</div>}

      <section className="section detail">
        <div className="detail-hero">
          <Poster movie={movie} />
          <div className="stack">
            <h2>{movie.title}</h2>
            <p className="meta">
              {movie.release_year || "Unknown year"} | Rating{" "}
              {movie.average_rating?.toFixed?.(1) ?? "0.0"} (
              {movie.rating_count || 0})
            </p>
            <p>{movie.overview}</p>
            <div className="pills">
              {genreNames(movie).map((genre) => (
                <span className="pill" key={genre}>
                  {genre}
                </span>
              ))}
            </div>
            <div className="actions">
              {user && (
                <>
                  <select
                    value={rating}
                    onChange={(event) => setRating(Number(event.target.value))}
                  >
                    {[1, 2, 3, 4, 5].map((value) => (
                      <option key={value} value={value}>
                        {value}
                      </option>
                    ))}
                  </select>
                  <button onClick={saveRating}>Rate</button>
                  <button onClick={saveWatchlist}>Add to watchlist</button>
                </>
              )}
            </div>
          </div>
        </div>
      </section>

      <section className="section stack">
        <div className="section-head">
          <div>
            <h2>Comments</h2>
            <p className="meta">{comments.length} visible comments</p>
          </div>
        </div>

        {user ? (
          <form className="stack" onSubmit={postComment}>
            <label className="field">
              <span>Add a comment</span>
              <textarea
                value={comment}
                onChange={(event) => setComment(event.target.value)}
                maxLength={1000}
              />
            </label>
            <button className="primary">Post comment</button>
          </form>
        ) : (
          <p className="empty">Sign in to post a comment.</p>
        )}

        {comments.map((item) => (
          <article className="comment" key={item.id}>
            <div>
              <p>{item.content}</p>
              <p className="meta">
                {item.id} | {new Date(item.created_at).toLocaleString()}
              </p>
            </div>
            {isAdmin && (
              <button className="danger" onClick={() => deleteComment(item.id)}>
                Delete
              </button>
            )}
          </article>
        ))}
      </section>

      <section className="section">
        <div className="section-head">
          <div>
            <h2>Similar movies</h2>
            <p className="meta">Based on the movie embedding.</p>
          </div>
        </div>
        <MovieGrid movies={similar} />
      </section>
    </AppShell>
  );
}
