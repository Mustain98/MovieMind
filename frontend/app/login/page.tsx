"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AppShell } from "../components/AppShell";
import { api, setToken } from "../lib/api";

export default function LoginPage() {
  const router = useRouter();
  const [usernameOrEmail, setUsernameOrEmail] = useState("");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();

    try {
      const data = await api<{ access_token: string }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({
          username_or_email: usernameOrEmail,
          password,
        }),
      });
      setToken(data.access_token);
      router.push("/profile");
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Login failed");
    }
  }

  return (
    <AppShell>
      <form className="auth-page stack" onSubmit={submit}>
        <h2>Sign in</h2>
        <p className="meta">Login is only needed for ratings, comments, watchlist, and recommendations.</p>
        {message && <div className="notice error">{message}</div>}
        <label className="field">
          <span>Username or email</span>
          <input
            value={usernameOrEmail}
            onChange={(event) => setUsernameOrEmail(event.target.value)}
            required
          />
        </label>
        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={password}
            onChange={(event) => setPassword(event.target.value)}
            required
          />
        </label>
        <button className="primary">Sign in</button>
        <Link href="/register">Create an account</Link>
      </form>
    </AppShell>
  );
}
