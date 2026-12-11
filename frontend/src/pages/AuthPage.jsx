
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import { getErrorMessage } from "../utils/errors";
import { Field, Message, goldButton, lightInput } from "../components/ui";

export default function AuthPage({ mode }) {
  const isRegister = mode === "register";
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [form, setForm] = useState({ name: "", email: "", password: "" });
  const [error, setError] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const update = (field) => (e) => setForm({ ...form, [field]: e.target.value });

  async function handleSubmit(e) {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      if (isRegister) await register(form.name, form.email, form.password);
      else await login(form.email, form.password);
      navigate("/events");
    } catch (err) {
      setError(getErrorMessage(err));
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <div className="grid min-h-[80vh] place-items-center">
      <div className="flex w-full max-w-md overflow-hidden rounded-2xl bg-paper text-ink shadow-2xl shadow-black/50">
        <div className="hidden w-16 items-center justify-center border-r-2 border-dashed border-gold-light bg-gold sm:flex">
          <span className="-rotate-90 whitespace-nowrap font-display text-sm font-bold tracking-[0.3em] text-white">
            ADMIT ONE
          </span>
        </div>

        <form onSubmit={handleSubmit} className="flex-1 space-y-4 p-8">
          <div>
            <p className="font-display text-sm font-bold tracking-[0.3em] text-gold-dark">EVENTHUB</p>
            <h1 className="mt-1 font-display text-3xl font-bold">
              {isRegister ? "Get your pass" : "Welcome back"}
            </h1>
            <p className="mt-1 text-sm text-stone-600">
              {isRegister ? "Create an account to start booking." : "Log in to book your next event."}
            </p>
          </div>

          {isRegister && (
            <Field label="Name">
              <input className={lightInput} value={form.name} onChange={update("name")} autoComplete="name" required />
            </Field>
          )}
          <Field label="Email">
            <input type="email" className={lightInput} value={form.email} onChange={update("email")} autoComplete="email" required />
          </Field>
          <Field label="Password">
            <input
              type="password"
              className={lightInput}
              value={form.password}
              onChange={update("password")}
              minLength={isRegister ? 6 : undefined}
              autoComplete={isRegister ? "new-password" : "current-password"}
              required
            />
          </Field>

          <Message>{error}</Message>

          <button type="submit" disabled={submitting} className={`${goldButton} w-full py-3`}>
            {submitting ? "Please wait…" : isRegister ? "Create account" : "Log in"}
          </button>

          <p className="text-center text-sm text-stone-600">
            {isRegister ? "Already have an account? " : "New here? "}
            <Link to={isRegister ? "/login" : "/register"} className="font-semibold text-gold-dark hover:underline">
              {isRegister ? "Log in" : "Create an account"}
            </Link>
          </p>
        </form>
      </div>
    </div>
  );
}
