import { lazy, Suspense, useEffect, useState } from "react";
import { ArrowRight, BookOpenCheck, CircleHelp, Sparkles } from "lucide-react";
import { fetchBusinesses, streamEligibility } from "../../services/api";

const ReactMarkdown = lazy(() => import("react-markdown"));

const EMPTY_BUSINESS_PROFILE = {
  business_name: "",
  udyam_number: "",
  enterprise_category: "",
  nic_code: "",
  sector: "",
  state: "",
  district: "",
  investment_inr: "",
  annual_turnover_inr: "",
  employee_count: "",
  women_owned: "",
  sc_st_owned: "",
  export_oriented: "",
  active_gst_and_udyam: "",
};

const ANSWER_MARKDOWN_COMPONENTS = {
  h1: ({ children }) => (
    <h3 className="mb-2 mt-6 text-lg font-semibold text-[#222222] first:mt-0">
      {children}
    </h3>
  ),
  h2: ({ children }) => (
    <h3 className="mb-2 mt-6 text-lg font-semibold text-[#222222] first:mt-0">
      {children}
    </h3>
  ),
  h3: ({ children }) => (
    <h4 className="mb-2 mt-5 text-base font-semibold text-[#222222]">
      {children}
    </h4>
  ),
  p: ({ children }) => <p className="mb-3 last:mb-0">{children}</p>,
  ul: ({ children }) => (
    <ul className="mb-4 list-disc space-y-1.5 pl-5 last:mb-0">{children}</ul>
  ),
  ol: ({ children }) => (
    <ol className="mb-4 list-decimal space-y-1.5 pl-5 last:mb-0">{children}</ol>
  ),
  li: ({ children }) => <li className="pl-1">{children}</li>,
  strong: ({ children }) => (
    <strong className="font-semibold text-[#222222]">{children}</strong>
  ),
  a: ({ children, href }) => (
    <a
      href={href}
      target="_blank"
      rel="noreferrer"
      className="font-medium text-[#333333] underline underline-offset-2"
    >
      {children}
    </a>
  ),
};

function optionalNumber(value) {
  return value === "" ? null : Number(value);
}

function optionalBoolean(value) {
  return value === "" ? null : value === "true";
}

export default function EligibilityAssessment({ accessToken }) {
  const [businesses, setBusinesses] = useState([]);
  const [businessesLoading, setBusinessesLoading] = useState(true);
  const [profileChoice, setProfileChoice] = useState("custom");
  const [customProfile, setCustomProfile] = useState(EMPTY_BUSINESS_PROFILE);
  const [question, setQuestion] = useState("");
  const [program, setProgram] = useState("");
  const [assessing, setAssessing] = useState(false);
  const [profile, setProfile] = useState(null);
  const [answer, setAnswer] = useState("");
  const [citations, setCitations] = useState([]);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;
    fetchBusinesses(accessToken)
      .then((items) => {
        if (!active) return;
        setBusinesses(items);
      })
      .catch((loadError) => {
        if (active) setError(loadError.message);
      })
      .finally(() => {
        if (active) setBusinessesLoading(false);
      });

    return () => {
      active = false;
    };
  }, [accessToken]);

  async function handleSubmit(event) {
    event.preventDefault();
    if (!question.trim()) return;

    setAssessing(true);
    setProfile(null);
    setAnswer("");
    setCitations([]);
    setError("");

    try {
      await streamEligibility(
        {
          ...(profileChoice === "custom"
            ? {
                business_profile: {
                  ...customProfile,
                  business_name: customProfile.business_name.trim(),
                  udyam_number: customProfile.udyam_number.trim() || null,
                  nic_code: customProfile.nic_code.trim() || null,
                  sector: customProfile.sector.trim(),
                  state: customProfile.state.trim(),
                  district: customProfile.district.trim() || null,
                  investment_inr: optionalNumber(customProfile.investment_inr),
                  annual_turnover_inr: optionalNumber(
                    customProfile.annual_turnover_inr
                  ),
                  employee_count: optionalNumber(customProfile.employee_count),
                  women_owned: optionalBoolean(customProfile.women_owned),
                  sc_st_owned: optionalBoolean(customProfile.sc_st_owned),
                  export_oriented: optionalBoolean(customProfile.export_oriented),
                  active_gst_and_udyam: optionalBoolean(
                    customProfile.active_gst_and_udyam
                  ),
                },
              }
            : { udyam_number: profileChoice }),
          question: question.trim(),
          scheme_code: program.trim() || null,
          top_k: 6,
        },
        {
          onProfile: setProfile,
          onCitations: setCitations,
          onToken: (text) => setAnswer((previous) => previous + text),
          onError: setError,
        },
        accessToken
      );
    } catch (assessmentError) {
      setError(assessmentError.message);
    } finally {
      setAssessing(false);
    }
  }

  return (
    <main className="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14">
      <header className="max-w-3xl">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#555555]">
          Personalized business guidance
        </p>
        <h1 className="mt-3 text-4xl font-semibold tracking-[-0.05em] text-[#171717] sm:text-5xl">
          Check your eligibility
        </h1>
        <p className="mt-4 text-base leading-7 text-slate-600">
          Tell us what support you are looking for. We’ll review your business
          details against relevant government programs.
        </p>
      </header>

      <div className="mt-8 grid gap-6 lg:grid-cols-[0.78fr_1.22fr]">
        <form
          onSubmit={handleSubmit}
          className="h-fit rounded-3xl border border-[#e5e5e5] bg-white p-6 shadow-sm sm:p-7"
        >
          <div className="flex items-start gap-4">
            <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[#f0f0f0] text-[#444444]">
              <Sparkles className="h-5 w-5" />
            </span>
            <div>
              <h2 className="text-lg font-semibold text-[#222222]">About your request</h2>
              <p className="mt-1 text-sm leading-5 text-slate-500">
                Select your business and tell us what you’d like to know.
              </p>
            </div>
          </div>

          <div className="mt-6 space-y-5">
            <label className="block">
              <span className="text-sm font-semibold text-[#333333]">Business profile</span>
              <select
                value={profileChoice}
                onChange={(event) => setProfileChoice(event.target.value)}
                required
                disabled={businessesLoading}
                className="form-field"
              >
                <option value="custom">Enter your business details</option>
                {businesses.map((business) => (
                  <option key={business.udyam_number} value={business.udyam_number}>
                    {business.business_name} — {business.enterprise_category},{" "}
                    {business.state}
                  </option>
                ))}
              </select>
              <span className="mt-1.5 block text-xs leading-5 text-slate-500">
                The listed businesses are samples. Custom details are not saved as
                reusable profiles or verified against Udyam.
              </span>
            </label>

            {profileChoice === "custom" && (
              <section className="space-y-4 rounded-2xl bg-[#fafafa] p-4">
                <div>
                  <h3 className="text-sm font-semibold text-[#333333]">
                    Your business details
                  </h3>
                  <p className="mt-1 text-xs leading-5 text-slate-500">
                    Required fields are marked. Leave unknown financial or ownership
                    details blank; they will be treated as unknown.
                  </p>
                </div>

                <label className="block">
                  <span className="text-sm font-semibold text-[#333333]">
                    Business name
                  </span>
                  <input
                    value={customProfile.business_name}
                    onChange={(event) =>
                      setCustomProfile((current) => ({
                        ...current,
                        business_name: event.target.value,
                      }))
                    }
                    required
                    maxLength={200}
                    className="form-field"
                  />
                </label>

                <div className="grid gap-4 sm:grid-cols-2">
                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      Enterprise size
                    </span>
                    <select
                      value={customProfile.enterprise_category}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          enterprise_category: event.target.value,
                        }))
                      }
                      required
                      className="form-field"
                    >
                      <option value="">Select size</option>
                      <option value="Micro">Micro</option>
                      <option value="Small">Small</option>
                      <option value="Medium">Medium</option>
                    </select>
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      Sector
                    </span>
                    <input
                      value={customProfile.sector}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          sector: event.target.value,
                        }))
                      }
                      placeholder="e.g. manufacturing"
                      required
                      maxLength={120}
                      className="form-field"
                    />
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      State
                    </span>
                    <input
                      value={customProfile.state}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          state: event.target.value,
                        }))
                      }
                      required
                      maxLength={100}
                      className="form-field"
                    />
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      District <span className="font-normal text-slate-400">(optional)</span>
                    </span>
                    <input
                      value={customProfile.district}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          district: event.target.value,
                        }))
                      }
                      maxLength={100}
                      className="form-field"
                    />
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      Udyam number <span className="font-normal text-slate-400">(optional)</span>
                    </span>
                    <input
                      value={customProfile.udyam_number}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          udyam_number: event.target.value,
                        }))
                      }
                      maxLength={40}
                      className="form-field"
                    />
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      NIC code <span className="font-normal text-slate-400">(optional)</span>
                    </span>
                    <input
                      value={customProfile.nic_code}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          nic_code: event.target.value,
                        }))
                      }
                      maxLength={20}
                      className="form-field"
                    />
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      Investment in plant/equipment (₹)
                    </span>
                    <input
                      type="number"
                      min="0"
                      step="any"
                      value={customProfile.investment_inr}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          investment_inr: event.target.value,
                        }))
                      }
                      className="form-field"
                    />
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      Annual turnover (₹)
                    </span>
                    <input
                      type="number"
                      min="0"
                      step="any"
                      value={customProfile.annual_turnover_inr}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          annual_turnover_inr: event.target.value,
                        }))
                      }
                      className="form-field"
                    />
                  </label>

                  <label className="block">
                    <span className="text-sm font-semibold text-[#333333]">
                      Number of employees
                    </span>
                    <input
                      type="number"
                      min="0"
                      step="1"
                      value={customProfile.employee_count}
                      onChange={(event) =>
                        setCustomProfile((current) => ({
                          ...current,
                          employee_count: event.target.value,
                        }))
                      }
                      className="form-field"
                    />
                  </label>
                </div>

                <div className="grid gap-4 sm:grid-cols-2">
                  {[
                    ["women_owned", "Women-owned"],
                    ["sc_st_owned", "SC/ST-owned"],
                    ["export_oriented", "Export-oriented"],
                    ["active_gst_and_udyam", "Active GST and Udyam"],
                  ].map(([field, label]) => (
                    <label className="block" key={field}>
                      <span className="text-sm font-semibold text-[#333333]">
                        {label}
                      </span>
                      <select
                        value={customProfile[field]}
                        onChange={(event) =>
                          setCustomProfile((current) => ({
                            ...current,
                            [field]: event.target.value,
                          }))
                        }
                        className="form-field"
                      >
                        <option value="">Unknown / prefer not to say</option>
                        <option value="true">Yes</option>
                        <option value="false">No</option>
                      </select>
                    </label>
                  ))}
                </div>
              </section>
            )}

            <label className="block">
              <span className="text-sm font-semibold text-[#333333]">
                Program of interest <span className="font-normal text-slate-400">(optional)</span>
              </span>
              <input
                value={program}
                onChange={(event) => setProgram(event.target.value)}
                placeholder="e.g. credit support, PMEGP"
                className="form-field"
              />
            </label>

            <label className="block">
              <span className="text-sm font-semibold text-[#333333]">
                What would you like to know?
              </span>
              <textarea
                rows={5}
                value={question}
                onChange={(event) => setQuestion(event.target.value)}
                placeholder="For example: What credit support could my business apply for?"
                required
                className="form-field resize-y"
              />
            </label>

            <button
              type="submit"
              disabled={assessing}
              className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-[#111111] px-5 py-3.5 text-sm font-semibold text-white transition hover:bg-[#303030] disabled:cursor-not-allowed disabled:opacity-55"
            >
              {assessing ? "Reviewing your options…" : "Review my options"}
              {!assessing && <ArrowRight className="h-4 w-4" />}
            </button>
          </div>
        </form>

        <section className="space-y-5">
          {error && (
            <div
              role="alert"
              className="rounded-2xl border border-neutral-300 bg-neutral-100 p-4 text-sm text-neutral-800"
            >
              {error}
            </div>
          )}

          {profile && (
            <div className="rounded-2xl border border-[#e5e5e5] bg-white px-5 py-4">
              <h2 className="text-sm font-semibold text-[#222222]">
                {profile.business_name}
              </h2>
              <div className="mt-2 flex flex-wrap gap-x-5 gap-y-1.5 text-xs text-slate-600">
                <span>{profile.enterprise_category} enterprise</span>
                <span>
                  {[profile.district, profile.state].filter(Boolean).join(", ")}
                </span>
                {profile.sector && <span>{profile.sector}</span>}
                {profile.nic_code && <span>NIC {profile.nic_code}</span>}
                {profile.udyam_number && <span>Udyam {profile.udyam_number}</span>}
                {profile.employee_count != null && (
                  <span>{profile.employee_count} employees</span>
                )}
                {profile.annual_turnover_inr != null && (
                  <span>
                    Annual turnover: ₹
                    {Number(profile.annual_turnover_inr).toLocaleString("en-IN")}
                  </span>
                )}
                {profile.investment_inr != null && (
                  <span>
                    Investment: ₹
                    {Number(profile.investment_inr).toLocaleString("en-IN")}
                  </span>
                )}
                {profile.women_owned != null && (
                  <span>{profile.women_owned ? "Women-owned" : "Not women-owned"}</span>
                )}
                {profile.sc_st_owned != null && (
                  <span>{profile.sc_st_owned ? "SC/ST-owned" : "Not SC/ST-owned"}</span>
                )}
                {profile.export_oriented != null && (
                  <span>
                    {profile.export_oriented ? "Export-oriented" : "Not export-oriented"}
                  </span>
                )}
                {profile.active_gst_and_udyam != null && (
                  <span>
                    {profile.active_gst_and_udyam
                      ? "Active GST and Udyam"
                      : "GST/Udyam inactive"}
                  </span>
                )}
              </div>
            </div>
          )}

          <div className="min-h-[280px] rounded-3xl border border-[#e5e5e5] bg-white p-6 shadow-sm sm:p-8">
            <div className="flex items-center gap-3 border-b border-[#eeeeee] pb-5">
              <span className="flex h-10 w-10 items-center justify-center rounded-xl bg-[#f2f2f2] text-[#555555]">
                <BookOpenCheck className="h-5 w-5" />
              </span>
              <div>
                <h2 className="font-semibold text-[#222222]">Your assessment</h2>
                <p className="mt-0.5 text-xs text-slate-500">
                  Guidance based on your business and relevant policies
                </p>
              </div>
            </div>

            {answer ? (
              <div className="pt-5 text-sm leading-7 text-slate-700">
                <Suspense fallback={<p>Formatting your assessment…</p>}>
                  <ReactMarkdown components={ANSWER_MARKDOWN_COMPONENTS}>
                    {answer}
                  </ReactMarkdown>
                </Suspense>
              </div>
            ) : (
              <div className="flex min-h-[190px] flex-col items-center justify-center text-center">
                <span className="flex h-12 w-12 items-center justify-center rounded-2xl bg-[#f3f3f3] text-[#666666]">
                  <CircleHelp className="h-5 w-5" />
                </span>
                <p className="mt-4 text-sm font-semibold text-[#333333]">
                  Your guidance will appear here
                </p>
                <p className="mt-1 max-w-sm text-xs leading-5 text-slate-500">
                  Enter your business details or choose a sample profile, then ask
                  a question to get started.
                </p>
              </div>
            )}
          </div>

          {citations.length > 0 && (
            <section className="rounded-3xl border border-[#e5e5e5] bg-white p-6 shadow-sm sm:p-7">
              <h2 className="text-base font-semibold text-[#222222]">
                Relevant policy references
              </h2>
              <p className="mt-1 text-sm text-slate-500">
                Review the official circulars behind this guidance.
              </p>
              <div className="mt-4 space-y-3">
                {citations.map((citation) => (
                  <article
                    key={citation.chunk_id}
                    className="rounded-2xl border border-[#e8e8e8] bg-[#ffffff] p-4"
                  >
                    <p className="text-sm font-semibold text-[#333333]">
                      {citation.circular_no}
                      {citation.clause_ref && (
                        <span className="font-normal text-slate-500">
                          {" "}· {citation.clause_ref}
                        </span>
                      )}
                    </p>
                    <p className="mt-1 text-xs text-slate-500">
                      {citation.circular_title}
                    </p>
                  </article>
                ))}
              </div>
            </section>
          )}
        </section>
      </div>

      <p className="mt-8 flex items-start gap-2 text-xs leading-5 text-slate-500">
        <CircleHelp className="mt-0.5 h-3.5 w-3.5 shrink-0" />
        This assessment is for guidance only. Program rules and final approval are
        determined by the relevant authorities.
      </p>
    </main>
  );
}
