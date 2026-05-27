"use client";

import { FormEvent, useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import { AppShell } from "../components/AppShell";
import { api, setToken } from "../lib/api";

export default function RegisterPage() {
  const router = useRouter();
  const [form, setForm] = useState({
    username: "",
    email: "",
    password: "",
  });
  const [message, setMessage] = useState("");

  async function submit(event: FormEvent) {
    event.preventDefault();

    try {
      await api("/auth/register", {
        method: "POST",
        body: JSON.stringify(form),
      });
      const data = await api<{ access_token: string }>("/auth/login", {
        method: "POST",
        body: JSON.stringify({
          username_or_email: form.username,
          password: form.password,
        }),
      });
      setToken(data.access_token);
      router.push("/profile");
    } catch (err) {
      setMessage(err instanceof Error ? err.message : "Registration failed");
    }
  }

  return (
    <AppShell>
      <form className="auth-page stack" onSubmit={submit}>
        <h2>Create account</h2>
        {message && <div className="notice error">{message}</div>}
        <label className="field">
          <span>Username</span>
          <input
            value={form.username}
            onChange={(event) => setForm({ ...form, username: event.target.value })}
            required
          />
        </label>
        <label className="field">
          <span>Email</span>
          <input
            type="email"
            value={form.email}
            onChange={(event) => setForm({ ...form, email: event.target.value })}
            required
          />
        </label>
        <label className="field">
          <span>Password</span>
          <input
            type="password"
            value={form.password}
            onChange={(event) => setForm({ ...form, password: event.target.value })}
            required
          />
        </label>
        <button className="primary">Create account</button>
        <Link href="/login">Already have an account?</Link>
      </form>
    </AppShell>
  );
}
