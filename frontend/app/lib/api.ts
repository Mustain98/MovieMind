export const API_BASE =
  process.env.NEXT_PUBLIC_API_BASE_URL?.replace(/\/$/, "") ||
  "http://localhost:8000";

export type User = {
  id: string;
  username: string;
  email: string;
  is_active?: boolean;
  is_superuser: boolean;
};

export type Movie = {
  id?: string;
  movie_id?: string;
  title: string;
  overview: string;
  release_year?: number | null;
  runtime_minutes?: number | null;
  poster_url?: string | null;
  trailer_url?: string | null;
  average_rating?: number;
  rating_count?: number;
  popularity_score?: number;
  view_count?: number;
  score?: number;
  reason?: string;
  genres?: Array<string | { id: string; name: string }>;
  keywords?: Array<{ id: string; name: string }>;
  directors?: Array<{ id: string; name: string; profile_url?: string | null }>;
  cast?: Array<{
    person?: { id: string; name: string; profile_url?: string | null };
    character_name?: string | null;
    cast_order?: number | null;
  }>;
  created_at?: string;
  watchlist_id?: string;
};

export type Comment = {
  id: string;
  user_id: string;
  movie_id: string;
  content: string;
  created_at: string;
  updated_at: string;
};

export type HomeSections = {
  new_releases: Movie[];
  top_rated: Movie[];
  popular: Movie[];
  trending: Movie[];
};

export function getMovieId(movie: Movie) {
  return movie.id || movie.movie_id || "";
}

export function getToken() {
  if (typeof window === "undefined") return "";
  return localStorage.getItem("movieMindToken") || "";
}

export function setToken(token: string) {
  localStorage.setItem("movieMindToken", token);
}

export function clearToken() {
  localStorage.removeItem("movieMindToken");
}

export function decodeJwtRole(token: string) {
  try {
    const payload = JSON.parse(atob(token.split(".")[1] || ""));
    return Boolean(payload.is_superuser);
  } catch {
    return false;
  }
}

export async function api<T>(path: string, options: RequestInit = {}) {
  const headers = new Headers(options.headers);
  const token = getToken();

  if (options.body && !(options.body instanceof FormData)) {
    headers.set("Content-Type", "application/json");
  }

  if (token) {
    headers.set("Authorization", `Bearer ${token}`);
  }

  const response = await fetch(`${API_BASE}${path}`, {
    ...options,
    headers,
  });

  if (!response.ok) {
    let detail = response.statusText;

    try {
      const data = await response.json();
      detail = data.detail || detail;
    } catch {
      // Keep response status text.
    }

    throw new Error(detail);
  }

  if (response.status === 204) return undefined as T;
  return (await response.json()) as T;
}

export async function getCurrentUser() {
  const token = getToken();
  if (!token) return null;

  const status = await api<{
    is_authenticated: boolean;
    user: User | null;
  }>("/users/status");

  if (!status.is_authenticated || !status.user) {
    clearToken();
    return null;
  }

  return {
    ...status.user,
    is_superuser: status.user.is_superuser || decodeJwtRole(token),
  };
}

export function genreNames(movie: Movie) {
  return (movie.genres || []).map((genre) =>
    typeof genre === "string" ? genre : genre.name
  );
}

export function splitList(value: string) {
  return value
    .split(",")
    .map((item) => item.trim())
    .filter(Boolean);
}
