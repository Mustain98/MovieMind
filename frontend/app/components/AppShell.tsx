"use client";

import Link from "next/link";
import { useRouter } from "next/navigation";
import { clearToken } from "../lib/api";
import { useAuth } from "../lib/useAuth";

export function AppShell({ children }: { children: React.ReactNode }) {
  const router = useRouter();
  const { user, isAdmin, ready } = useAuth();

  function signOut() {
    clearToken();
    router.push("/");
    router.refresh();
  }

  return (
    <main className="shell">
      <header className="topbar">
        <Link className="brand" href="/">
          <div className="mark">MM</div>
          <div>
            <h1>Movie Mind</h1>
            <p>AI-powered movie discovery</p>
          </div>
        </Link>

        <nav className="topnav">
          <Link href="/">Home</Link>
          <Link href="/movies">Movies</Link>
          {user && <Link href="/watchlist">Watchlist</Link>}
          {user && <Link href="/profile">Profile</Link>}
          {isAdmin && <Link href="/create-movie">Create Movie</Link>}
        </nav>

        <div className="userbar">
          {ready && user ? (
            <>
              <p>
                {user.username}
                {isAdmin ? " | Admin" : ""}
              </p>
              <button onClick={signOut}>Sign out</button>
            </>
          ) : (
            <Link className="button-link primary" href="/login">
              Sign in
            </Link>
          )}
        </div>
      </header>
      <div className="page">{children}</div>
    </main>
  );
}
