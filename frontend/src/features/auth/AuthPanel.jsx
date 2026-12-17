import { useEffect, useRef, useState } from "react";
import { ArrowRight, Leaf, ShieldCheck } from "lucide-react";
import { motion } from "framer-motion";
import { login, loginWithGoogle, register } from "../../services/api";
import growthIllustration from "../../assets/udyam-growth.svg";

const GOOGLE_CLIENT_ID_KEY = "__udyamSetuGoogleClientId";

export default function AuthPanel({ onAuthenticated }) {
  const [mode, setMode] = useState("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [pending, setPending] = useState(false);
  const [error, setError] = useState("");
  const [googleReady, setGoogleReady] = useState(false);
  const googleButton = useRef(null);
  const googleInitialized = useRef(false);
  const onAuthenticatedRef = useRef(onAuthenticated);
  const googleClientId = import.meta.env.VITE_GOOGLE_CLIENT_ID;

  useEffect(() => {
    onAuthenticatedRef.current = onAuthenticated;
  }, [onAuthenticated]);

  useEffect(() => {
    if (!googleClientId || !googleButton.current) return undefined;
    let active = true;

    const initializeGoogle = () => {
      if (
        !active ||
        !window.google?.accounts?.id ||
        googleInitialized.current
      ) {
        return;
      }

      if (window[GOOGLE_CLIENT_ID_KEY] === googleClientId) {
        googleInitialized.current = true;
        setGoogleReady(true);
        return;
      }

      window.google.accounts.id.initialize({
        client_id: googleClientId,
        callback: async ({ credential }) => {
          setPending(true);
          setError("");
          try {
            const result = await loginWithGoogle(credential);
            onAuthenticatedRef.current(result);
          } catch (signInError) {
            setError(signInError.message);
          } finally {
            setPending(false);
          }
        },
      });
      googleInitialized.current = true;
      window[GOOGLE_CLIENT_ID_KEY] = googleClientId;
      setGoogleReady(true);
    };

    if (window.google?.accounts?.id) {
      initializeGoogle();
    } else {
      let script = document.querySelector('script[data-google-identity="true"]');
      if (!script) {
        script = document.createElement("script");
        script.src = "https://accounts.google.com/gsi/client";
        script.async = true;
        script.defer = true;
        script.dataset.googleIdentity = "true";
        document.head.appendChild(script);
      }
      script.addEventListener("load", initializeGoogle, { once: true });
      script.addEventListener(
        "error",
        () => setError("Google sign-in is temporarily unavailable. Please try again later."),
        { once: true }
      );
    }

    return () => {
      active = false;
    };
  }, [googleClientId]);

  useEffect(() => {
    if (!googleReady || !window.google?.accounts?.id || !googleButton.current) {
      return;
    }

    googleButton.current.replaceChildren();
    window.google.accounts.id.renderButton(googleButton.current, {
      theme: "outline",
      size: "large",
      shape: "pill",
      width: 300,
      text: mode === "register" ? "signup_with" : "signin_with",
    });
  }, [googleReady, mode]);

  async function handleSubmit(event) {
    event.preventDefault();
    setPending(true);
    setError("");
    try {
      const result =
        mode === "register"
          ? await register(email, password)
          : await login(email, password);
      onAuthenticated(result);
    } catch (submitError) {
      setError(submitError.message);
    } finally {
      setPending(false);
    }
  }

  return (
    <main className="mx-auto grid min-h-[calc(100vh-7rem)] max-w-6xl items-center gap-10 px-5 py-12 sm:px-8 lg:grid-cols-2">
      <section className="hidden overflow-hidden rounded-[2rem] bg-[#111111] p-10 text-white lg:block">
        <div className="flex items-center justify-between">
          <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-white/10">
            <Leaf className="h-5 w-5" />
          </span>
          <motion.img
            src={growthIllustration}
            alt="Small business storefront illustration"
            className="h-32 w-44 rounded-2xl bg-white p-2"
            animate={{ y: [0, -6, 0] }}
            transition={{ duration: 4.5, repeat: Infinity, ease: "easeInOut" }}
          />
        </div>
        <p className="mt-10 text-sm font-semibold text-[#d0d0d0]">
          A clearer path to support
        </p>
        <h1 className="mt-3 max-w-md text-4xl font-semibold leading-tight tracking-[-0.04em]">
          Make your next business decision with confidence.
        </h1>
        <p className="mt-5 max-w-md text-sm leading-6 text-white/70">
          Join UdyamSetu to explore support options for your business and keep
          your eligibility assessments in one place.
        </p>
        <div className="mt-10 flex items-center gap-3 border-t border-white/15 pt-5 text-sm text-white/75">
          <ShieldCheck className="h-4 w-4 text-[#d0d0d0]" />
          Your account keeps your business information protected.
        </div>
      </section>

      <section className="mx-auto w-full max-w-md rounded-[2rem] border border-[#e6e6e6] bg-white p-7 shadow-[0_24px_70px_-45px_rgba(0,0,0,0.12)] sm:p-9">
        <span className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#f0f0f0] text-[#444444] lg:hidden">
          <Leaf className="h-5 w-5" />
        </span>
        <p className="mt-5 text-xs font-bold uppercase tracking-[0.16em] text-[#555555]">
          Welcome to UdyamSetu
        </p>
        <h2 className="mt-2 text-3xl font-semibold tracking-[-0.04em] text-[#171717]">
          {mode === "register" ? "Create your account" : "Welcome back"}
        </h2>
        <p className="mt-2 text-sm leading-6 text-slate-600">
          {mode === "register"
            ? "Create an account to explore support options for your business."
            : "Sign in to continue exploring support for your business."}
        </p>

        <form onSubmit={handleSubmit} className="mt-7 space-y-4">
          <label className="block">
            <span className="text-sm font-semibold text-[#333333]">Email address</span>
            <input
              type="email"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              autoComplete="email"
              required
              className="mt-2 w-full rounded-xl border border-[#dddddd] bg-[#ffffff] px-4 py-3 text-sm outline-none transition focus:border-[#555555] focus:ring-4 focus:ring-[#555555]/10"
            />
          </label>
          <label className="block">
            <span className="text-sm font-semibold text-[#333333]">Password</span>
            <input
              type="password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              autoComplete={mode === "register" ? "new-password" : "current-password"}
              minLength={mode === "register" ? 12 : 1}
              maxLength={128}
              required
              className="mt-2 w-full rounded-xl border border-[#dddddd] bg-[#ffffff] px-4 py-3 text-sm outline-none transition focus:border-[#555555] focus:ring-4 focus:ring-[#555555]/10"
            />
            {mode === "register" && (
              <span className="mt-1.5 block text-xs text-slate-500">
                Use at least 12 characters.
              </span>
            )}
          </label>
          <button
            type="submit"
            disabled={pending}
            className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-[#111111] px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-[#303030] disabled:cursor-wait disabled:opacity-60"
          >
            {pending
              ? "Please wait…"
              : mode === "register"
                ? "Create account"
                : "Sign in"}
            {!pending && <ArrowRight className="h-4 w-4" />}
          </button>
        </form>

        {error && (
          <p
            role="alert"
            className="mt-4 rounded-xl border border-neutral-300 bg-neutral-100 p-3 text-sm text-neutral-800"
          >
            {error}
          </p>
        )}

        {googleClientId && (
          <div className="mt-6">
            <div className="relative flex items-center">
              <span className="h-px flex-1 bg-[#e8e8e8]" />
              <span className="px-3 text-xs text-slate-400">
                {mode === "register" ? "or sign up with" : "or sign in with"}
              </span>
              <span className="h-px flex-1 bg-[#e8e8e8]" />
            </div>
            <div className="mt-4 flex justify-center" ref={googleButton} />
          </div>
        )}

        <p className="mt-6 text-center text-sm text-slate-600">
          {mode === "register" ? "Already have an account?" : "New to UdyamSetu?"}{" "}
          <button
            type="button"
            onClick={() => {
              setMode(mode === "register" ? "login" : "register");
              setError("");
            }}
            className="font-semibold text-[#333333] underline decoration-[#cccccc] underline-offset-4 hover:text-[#111111]"
          >
            {mode === "register" ? "Sign in" : "Create an account"}
          </button>
        </p>
      </section>
    </main>
  );
}
