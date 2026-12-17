import { ArrowRight, Leaf } from "lucide-react";

export default function Navbar({ activePage, onNavigate, user, onSignOut }) {
  const links = [
    ...(user?.role === "admin"
      ? [{ id: "circulars", label: "Policy library" }]
      : []),
    ...(user ? [{ id: "eligibility", label: "Eligibility check" }] : []),
  ];

  return (
    <header className="sticky top-0 z-50 border-b border-[#e6e6e6] bg-[#fafafa]/90 backdrop-blur-xl">
      <div className="mx-auto flex min-h-16 max-w-7xl items-center justify-between gap-4 px-5 sm:px-8">
        <button
          onClick={() => onNavigate("home")}
          className="flex shrink-0 cursor-pointer items-center gap-2.5 text-left"
          aria-label="UdyamSetu home"
        >
          <span className="flex h-9 w-9 items-center justify-center rounded-xl bg-[#111111] text-white">
            <Leaf className="h-4 w-4" />
          </span>
          <span>
            <span className="block text-sm font-bold tracking-tight text-[#202020]">
              UdyamSetu
            </span>
            <span className="hidden text-[10px] font-medium tracking-wide text-slate-500 sm:block">
              SUPPORT, MADE CLEARER
            </span>
          </span>
        </button>

        <nav className="hidden items-center gap-1 md:flex" aria-label="Main navigation">
          {links.map(({ id, label }) => (
            <button
              key={id}
              onClick={() => onNavigate(id)}
              aria-current={activePage === id ? "page" : undefined}
              className={`rounded-full px-4 py-2 text-sm font-medium transition ${
                activePage === id
                  ? "bg-[#f0f0f0] text-[#262626]"
                  : "text-slate-600 hover:bg-[#f5f5f5] hover:text-[#222222]"
              }`}
            >
              {label}
            </button>
          ))}
        </nav>

        <div className="flex shrink-0 items-center gap-2">
          {user ? (
            <>
              <span className="hidden max-w-40 truncate text-xs text-slate-500 lg:block">
                {user.email}
              </span>
              <button
                onClick={onSignOut}
                className="rounded-full border border-[#d8d8d8] px-4 py-2 text-sm font-semibold text-[#333333] transition hover:bg-white"
              >
                Sign out
              </button>
              <button
                onClick={() => onNavigate("eligibility")}
                className="hidden items-center gap-2 rounded-full bg-[#111111] px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-[#303030] sm:inline-flex"
              >
                Check eligibility <ArrowRight className="h-3.5 w-3.5" />
              </button>
            </>
          ) : (
            <button
              onClick={() => onNavigate("auth")}
              className="inline-flex items-center gap-2 rounded-full bg-[#111111] px-4 py-2.5 text-sm font-semibold text-white transition hover:bg-[#303030]"
            >
              Sign in <ArrowRight className="h-3.5 w-3.5" />
            </button>
          )}
        </div>
      </div>

      {links.length > 0 && (
        <nav
          className="flex gap-2 overflow-x-auto border-t border-[#eeeeee] px-5 py-2 md:hidden"
          aria-label="Mobile navigation"
        >
          {links.map(({ id, label }) => (
            <button
              key={id}
              onClick={() => onNavigate(id)}
              aria-current={activePage === id ? "page" : undefined}
              className={`shrink-0 rounded-full px-3.5 py-1.5 text-xs font-semibold ${
                activePage === id
                  ? "bg-[#f0f0f0] text-[#262626]"
                  : "text-slate-600 hover:bg-[#f5f5f5]"
              }`}
            >
              {label}
            </button>
          ))}
        </nav>
      )}
    </header>
  );
}
