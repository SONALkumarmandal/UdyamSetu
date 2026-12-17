import { useCallback, useEffect, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import AuthPanel from "../features/auth/AuthPanel";
import CircularManagement from "../features/circulars/CircularManagement";
import EligibilityAssessment from "../features/eligibility/EligibilityAssessment";
import HomePage from "../pages/HomePage";
import Navbar from "../shared/Navbar";
import { fetchCurrentUser, logout } from "../services/api";

export default function App() {
  const [activePage, setActivePage] = useState("home");
  const [accessToken, setAccessToken] = useState(() =>
    sessionStorage.getItem("access_token")
  );
  const [user, setUser] = useState(null);
  const [authLoading, setAuthLoading] = useState(() =>
    Boolean(sessionStorage.getItem("access_token"))
  );
  const [message, setMessage] = useState("");

  useEffect(() => {
    let active = true;
    if (!accessToken) return undefined;

    fetchCurrentUser(accessToken)
      .then((currentUser) => {
        if (active) setUser(currentUser);
      })
      .catch((error) => {
        if (!active) return;
        sessionStorage.removeItem("access_token");
        setAccessToken(null);
        setUser(null);
        setMessage(error.message);
      })
      .finally(() => {
        if (active) setAuthLoading(false);
      });

    return () => {
      active = false;
    };
  }, [accessToken]);

  const handleAuthenticated = useCallback((result) => {
    sessionStorage.setItem("access_token", result.access_token);
    setAccessToken(result.access_token);
    setUser(result.user);
    setMessage("");
    setActivePage("home");
  }, []);

  function navigateTo(page) {
    if (page === "home" || page === "auth") {
      setMessage("");
      setActivePage(page);
      return;
    }

    if (!user || !accessToken) {
      setMessage("Sign in to continue.");
      setActivePage("auth");
      return;
    }

    if (page === "circulars" && user.role !== "admin") {
      setMessage("Circular management is available to administrators.");
      return;
    }

    setMessage("");
    setActivePage(page);
  }

  async function handleSignOut() {
    try {
      if (accessToken) await logout(accessToken);
    } catch (error) {
      setMessage(`You have been signed out, but your session could not be closed: ${error.message}`);
    } finally {
      sessionStorage.removeItem("access_token");
      setAccessToken(null);
      setUser(null);
      setActivePage("home");
    }
  }

  const page = activePage === "auth" && user ? "home" : activePage;

  return (
    <div className="min-h-screen bg-[#fafafa] text-[#171717]">
      <Navbar
        activePage={page}
        onNavigate={navigateTo}
        user={user}
        onSignOut={handleSignOut}
      />

      {message && (
        <div
          role="alert"
          className="mx-auto mt-4 max-w-7xl px-5 text-sm text-neutral-800 sm:px-8"
        >
          {message}
        </div>
      )}

      {authLoading && (
        <p className="mx-auto max-w-7xl px-5 py-4 text-sm text-slate-500 sm:px-8">
          Restoring your account…
        </p>
      )}

      <AnimatePresence mode="wait">
        {page === "home" && (
          <motion.div
            key="home"
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            exit={{ opacity: 0 }}
            transition={{ duration: 0.18 }}
          >
            <HomePage
              user={user}
              onCheckEligibility={() => navigateTo("eligibility")}
              onManageCirculars={() => navigateTo("circulars")}
            />
          </motion.div>
        )}

        {page === "auth" && !user && (
          <motion.div
            key="auth"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
          >
            <AuthPanel onAuthenticated={handleAuthenticated} />
          </motion.div>
        )}

        {page === "circulars" && user?.role === "admin" && accessToken && (
          <motion.div
            key="circulars"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
          >
            <CircularManagement accessToken={accessToken} />
          </motion.div>
        )}

        {page === "eligibility" && user && accessToken && (
          <motion.div
            key="eligibility"
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -8 }}
          >
            <EligibilityAssessment accessToken={accessToken} />
          </motion.div>
        )}
      </AnimatePresence>
    </div>
  );
}
