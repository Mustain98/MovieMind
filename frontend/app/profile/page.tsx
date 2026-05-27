"use client";

import Link from "next/link";
import { AppShell } from "../components/AppShell";
import { useAuth } from "../lib/useAuth";

export default function ProfilePage() {
  const { user, ready, isAdmin } = useAuth();

  return (
    <AppShell>
      <section className="section stack">
        <h2>User profile</h2>
        {!ready && <p className="empty">Loading profile...</p>}
        {ready && !user && (
          <p className="empty">
            You are browsing as a guest. <Link href="/login">Sign in</Link>
          </p>
        )}
        {user && (
          <>
            <div className="profile-grid">
              <div>
                <p className="meta">Username</p>
                <strong>{user.username}</strong>
              </div>
              <div>
                <p className="meta">Email</p>
                <strong>{user.email}</strong>
              </div>
              <div>
                <p className="meta">Role</p>
                <strong>{isAdmin ? "Admin" : "Regular user"}</strong>
              </div>
            </div>
            <div className="actions">
              <Link className="button-link" href="/watchlist">
                Watchlist
              </Link>
              <Link className="button-link" href="/movies?view=personalized">
                Recommendations
              </Link>
              {isAdmin && (
                <Link className="button-link primary" href="/create-movie">
                  Create movie
                </Link>
              )}
            </div>
          </>
        )}
      </section>
    </AppShell>
  );
}
