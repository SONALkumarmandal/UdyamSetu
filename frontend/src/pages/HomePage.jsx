import { motion } from "framer-motion";
import {
  ArrowRight,
  BookOpenCheck,
  FileText,
  ShieldCheck,
} from "lucide-react";
import growthIllustration from "../assets/udyam-growth.svg";

const BENEFITS = [
  {
    icon: BookOpenCheck,
    title: "Understand your options",
    description:
      "Explore support programs and see which ones may fit your business.",
  },
  {
    icon: ShieldCheck,
    title: "Get clear guidance",
    description:
      "Review the reasons behind an assessment, with references to the relevant policy.",
  },
  {
    icon: FileText,
    title: "Stay up to date",
    description:
      "Find guidance drawn from the latest circulars available in the policy library.",
  },
];

export default function HomePage({
  user,
  onCheckEligibility,
  onManageCirculars,
}) {
  return (
    <main>
      <section className="relative overflow-hidden px-5 pb-16 pt-12 sm:px-8 sm:pb-24 sm:pt-20">
        <div
          aria-hidden="true"
          className="pointer-events-none absolute -right-36 -top-40 h-[34rem] w-[34rem] rounded-full bg-[#eeeeee] blur-3xl"
        />
        <div className="relative mx-auto grid max-w-7xl items-center gap-14 lg:grid-cols-[1.05fr_0.95fr]">
          <motion.div
            initial={{ opacity: 0, y: 14 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.45 }}
          >
            <span className="inline-flex items-center gap-2 rounded-full border border-[#d8d8d8] bg-white/80 px-3.5 py-1.5 text-xs font-semibold text-[#444444]">
              <span className="h-1.5 w-1.5 rounded-full bg-[#666666]" />
              Practical support for growing businesses
            </span>
            <h1 className="mt-7 max-w-3xl text-5xl font-semibold leading-[1.04] tracking-[-0.055em] text-[#171717] sm:text-6xl lg:text-7xl">
              Find the support your business can grow with.
            </h1>
            <p className="mt-6 max-w-xl text-base leading-7 text-slate-600 sm:text-lg sm:leading-8">
              Explore government programs for MSMEs and get a clear, personalized
              view of the opportunities that may be right for you.
            </p>
            <div className="mt-9 flex flex-wrap gap-3">
              <button
                onClick={onCheckEligibility}
                className="inline-flex items-center gap-2 rounded-full bg-[#111111] px-6 py-3.5 text-sm font-semibold text-white shadow-lg shadow-[#111111]/10 transition hover:bg-[#303030] focus:outline-none focus:ring-4 focus:ring-[#111111]/15"
              >
                Check eligibility
                <ArrowRight className="h-4 w-4" />
              </button>
              {user?.role === "admin" ? (
                <button
                  onClick={onManageCirculars}
                  className="rounded-full border border-[#d8d8d8] bg-white px-6 py-3.5 text-sm font-semibold text-[#262626] transition hover:bg-[#f5f5f5]"
                >
                  Manage policy library
                </button>
              ) : (
                <a
                  href="#how-it-works"
                  className="rounded-full border border-[#d8d8d8] bg-white px-6 py-3.5 text-sm font-semibold text-[#262626] transition hover:bg-[#f5f5f5]"
                >
                  See how it helps
                </a>
              )}
            </div>
            <p className="mt-5 text-xs text-slate-500">
              Clear information to help you take the next step with confidence.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, scale: 0.97 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="relative mx-auto w-full max-w-xl"
          >
            <div className="absolute -left-5 top-12 h-24 w-24 rounded-3xl bg-[#e5e5e5] sm:-left-9" />
            <div className="absolute -bottom-5 right-5 h-28 w-28 rounded-full bg-[#ededed]" />
            <div className="relative rounded-[2rem] border border-white/80 bg-white/80 p-4 shadow-[0_30px_90px_-40px_rgba(0,0,0,0.18)] backdrop-blur sm:p-6">
              <div className="rounded-[1.5rem] bg-[#111111] p-6 text-white sm:p-8">
                <div className="flex items-start justify-between gap-4">
                  <div>
                    <p className="text-sm font-medium text-white/65">
                      Your next opportunity
                    </p>
                    <h2 className="mt-2 text-2xl font-semibold tracking-tight sm:text-3xl">
                      Support that fits your business
                    </h2>
                  </div>
                  <motion.img
                    src={growthIllustration}
                    alt="Illustration of a small business storefront and growth chart"
                    className="h-20 w-28 shrink-0 object-contain sm:h-24 sm:w-32"
                    animate={{ y: [0, -5, 0], rotate: [0, 1, 0] }}
                    transition={{
                      duration: 5,
                      repeat: Infinity,
                      ease: "easeInOut",
                    }}
                  />
                </div>
                <div className="mt-8 space-y-3">
                  {[
                    ["Credit & finance", "Explore suitable options"],
                    ["Business growth", "Discover available support"],
                    ["Quality & technology", "See programs for your goals"],
                  ].map(([title, detail], index) => (
                    <div
                      key={title}
                      className="flex items-center gap-4 rounded-2xl border border-white/10 bg-white/[0.07] p-4"
                    >
                      <span
                        className={`flex h-9 w-9 shrink-0 items-center justify-center rounded-xl text-sm font-bold text-[#171717] ${
                          index === 0
                            ? "bg-[#f2d37b]"
                            : index === 1
                              ? "bg-[#afcfe0]"
                              : "bg-[#f0b7a7]"
                        }`}
                      >
                        0{index + 1}
                      </span>
                      <div>
                        <p className="text-sm font-semibold">{title}</p>
                        <p className="mt-0.5 text-xs text-white/60">{detail}</p>
                      </div>
                    </div>
                  ))}
                </div>
                <div className="mt-6 flex items-center justify-between border-t border-white/10 pt-5 text-xs text-white/60">
                  <span>Guidance built around your business</span>
                  <ShieldCheck className="h-4 w-4" />
                </div>
              </div>
              <div className="flex items-center gap-3 px-2 pb-1 pt-5 sm:px-4">
                <span className="flex h-10 w-10 items-center justify-center rounded-full bg-[#f0f0f0] text-[#444444]">
                  <FileText className="h-4 w-4" />
                </span>
                <p className="text-sm leading-5 text-slate-600">
                  Recommendations are linked to official policy guidance.
                </p>
              </div>
            </div>
          </motion.div>
        </div>
      </section>

      <section id="how-it-works" className="border-t border-[#e6e6e6] bg-white px-5 py-16 sm:px-8 sm:py-20">
        <div className="mx-auto max-w-7xl">
          <div className="max-w-2xl">
            <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#555555]">
              A clearer way forward
            </p>
            <h2 className="mt-3 text-3xl font-semibold tracking-[-0.04em] text-[#171717] sm:text-4xl">
              Make informed decisions for your business.
            </h2>
          </div>
          <div className="mt-10 grid gap-4 md:grid-cols-3">
            {BENEFITS.map(({ icon: Icon, title, description }, index) => (
              <motion.article
                key={title}
                initial={{ opacity: 0, y: 12 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, amount: 0.2 }}
                transition={{ duration: 0.35, delay: index * 0.08 }}
                className="rounded-3xl border border-[#e8e8e8] bg-[#fafafa] p-6 sm:p-7"
              >
                <span
                  className={`flex h-11 w-11 items-center justify-center rounded-2xl text-[#171717] ${
                    index === 0
                      ? "bg-[#f2d37b]"
                      : index === 1
                        ? "bg-[#afcfe0]"
                        : "bg-[#f0b7a7]"
                  }`}
                >
                  <Icon className="h-5 w-5" />
                </span>
                <h3 className="mt-5 text-lg font-semibold text-[#222222]">
                  {title}
                </h3>
                <p className="mt-2 text-sm leading-6 text-slate-600">
                  {description}
                </p>
              </motion.article>
            ))}
          </div>
          <div className="mt-10 flex flex-col justify-between gap-5 rounded-3xl bg-[#f3f3f3] p-6 sm:flex-row sm:items-center sm:p-8">
            <div>
              <h3 className="text-xl font-semibold tracking-tight text-[#222222]">
                Ready to explore your options?
              </h3>
              <p className="mt-1 text-sm text-slate-600">
                Start with your business profile and a question about the support you need.
              </p>
            </div>
            <button
              onClick={onCheckEligibility}
              className="inline-flex shrink-0 items-center justify-center gap-2 rounded-full bg-[#111111] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#303030]"
            >
              Get started <ArrowRight className="h-4 w-4" />
            </button>
          </div>
        </div>
      </section>
      <footer className="border-t border-[#e6e6e6] bg-white px-5 py-6 text-center text-xs text-slate-500 sm:px-8">
        Information is provided for guidance. Please review official program terms before applying.
      </footer>
    </main>
  );
}
