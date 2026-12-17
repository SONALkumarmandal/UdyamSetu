import { useCallback, useEffect, useState } from "react";
import {
  ArrowUpRight,
  FileCheck2,
  FilePlus2,
  RefreshCw,
  Replace,
} from "lucide-react";
import {
  fetchCirculars,
  supersedeCircular,
  uploadCircular,
} from "../../services/api";

function statusLabel(status) {
  switch (status) {
    case "completed":
      return "Ready";
    case "processing":
      return "Processing";
    case "failed":
    case "dead_letter":
      return "Needs attention";
    case "queued":
      return "Getting ready";
    default:
      return "Not processed";
  }
}

function statusStyle(status) {
  if (status === "completed") return "bg-neutral-100 text-neutral-800";
  if (status === "failed" || status === "dead_letter") {
    return "bg-neutral-100 text-neutral-800";
  }
  return "bg-neutral-100 text-neutral-800";
}

export default function CircularManagement({ accessToken }) {
  const [file, setFile] = useState(null);
  const [fileInputKey, setFileInputKey] = useState(0);
  const [circularNo, setCircularNo] = useState("");
  const [title, setTitle] = useState("");
  const [authority, setAuthority] = useState("Ministry of MSME");
  const [schemeCode, setSchemeCode] = useState("");
  const [effectiveDate, setEffectiveDate] = useState("");
  const [circulars, setCirculars] = useState([]);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [superseding, setSuperseding] = useState(false);
  const [newCircularId, setNewCircularId] = useState("");
  const [oldCircularId, setOldCircularId] = useState("");
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const loadCirculars = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      setCirculars(await fetchCirculars(accessToken));
    } catch (loadError) {
      setError(loadError.message);
    } finally {
      setLoading(false);
    }
  }, [accessToken]);

  useEffect(() => {
    let active = true;
    fetchCirculars(accessToken)
      .then((items) => {
        if (active) setCirculars(items);
      })
      .catch((loadError) => {
        if (active) setError(loadError.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [accessToken]);

  async function handleUpload(event) {
    event.preventDefault();
    if (!file) return;
    setUploading(true);
    setError("");
    setNotice("");

    try {
      const formData = new FormData();
      formData.append("file", file);
      formData.append("circular_no", circularNo);
      formData.append("title", title);
      if (authority) formData.append("authority", authority);
      if (schemeCode) formData.append("scheme_code", schemeCode);
      if (effectiveDate) formData.append("effective_date", effectiveDate);

      await uploadCircular(formData, accessToken);
      setNotice("Circular uploaded. It will be available for assessments when processing is complete.");
      setFile(null);
      setFileInputKey((key) => key + 1);
      setCircularNo("");
      setTitle("");
      setSchemeCode("");
      setEffectiveDate("");
      await loadCirculars();
    } catch (uploadError) {
      setError(uploadError.message);
    } finally {
      setUploading(false);
    }
  }

  async function handleSupersede(event) {
    event.preventDefault();
    setSuperseding(true);
    setError("");
    setNotice("");
    try {
      await supersedeCircular(
        {
          new_circular_id: Number(newCircularId),
          old_circular_id: Number(oldCircularId),
        },
        accessToken
      );
      setNotice("The policy circular has been replaced with the newer version.");
      setNewCircularId("");
      setOldCircularId("");
      await loadCirculars();
    } catch (updateError) {
      setError(updateError.message);
    } finally {
      setSuperseding(false);
    }
  }

  const completedCirculars = circulars.filter(
    (item) => item.job_status === "completed" && !item.is_superseded
  );
  const activeCirculars = circulars.filter((item) => !item.is_superseded);

  return (
    <main className="mx-auto max-w-7xl px-5 py-10 sm:px-8 sm:py-14">
      <header className="max-w-3xl">
        <p className="text-xs font-bold uppercase tracking-[0.16em] text-[#555555]">
          Administrator workspace
        </p>
        <h1 className="mt-3 text-4xl font-semibold tracking-[-0.05em] text-[#171717] sm:text-5xl">
          Policy library
        </h1>
        <p className="mt-4 text-base leading-7 text-slate-600">
          Add and maintain the official circulars used to guide business
          assessments.
        </p>
      </header>

      {(error || notice) && (
        <div
          role={error ? "alert" : "status"}
          className={`mt-7 rounded-2xl border px-4 py-3 text-sm ${
            error
              ? "border-neutral-300 bg-neutral-100 text-neutral-800"
              : "border-neutral-300 bg-neutral-100 text-neutral-800"
          }`}
        >
          {error || notice}
        </div>
      )}

      <div className="mt-8 grid gap-6 lg:grid-cols-[0.85fr_1.15fr]">
        <section className="h-fit rounded-3xl border border-[#e5e5e5] bg-white p-6 shadow-sm sm:p-7">
          <div className="flex items-start gap-4">
            <span className="flex h-11 w-11 shrink-0 items-center justify-center rounded-2xl bg-[#f0f0f0] text-[#444444]">
              <FilePlus2 className="h-5 w-5" />
            </span>
            <div>
              <h2 className="text-lg font-semibold text-[#222222]">Add a circular</h2>
              <p className="mt-1 text-sm leading-5 text-slate-500">
                Upload a PDF or text file with its identifying details.
              </p>
            </div>
          </div>

          <form onSubmit={handleUpload} className="mt-6 space-y-4">
            <label className="block">
              <span className="text-sm font-semibold text-[#333333]">Circular file</span>
              <input
                key={fileInputKey}
                type="file"
                accept=".pdf,.txt,application/pdf,text/plain"
                onChange={(event) => setFile(event.target.files?.[0] || null)}
                required
                className="mt-2 block w-full rounded-xl border border-dashed border-[#d3d3d3] bg-[#fafafa] px-3 py-3 text-sm text-slate-600 file:mr-3 file:rounded-full file:border-0 file:bg-[#f0f0f0] file:px-3 file:py-1.5 file:text-xs file:font-semibold file:text-[#333333]"
              />
            </label>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="text-sm font-semibold text-[#333333]">Circular number</span>
                <input
                  value={circularNo}
                  onChange={(event) => setCircularNo(event.target.value)}
                  placeholder="e.g. MSME/2026/015"
                  required
                  className="form-field"
                />
              </label>
              <label className="block">
                <span className="text-sm font-semibold text-[#333333]">Program (optional)</span>
                <input
                  value={schemeCode}
                  onChange={(event) => setSchemeCode(event.target.value)}
                  placeholder="e.g. CGTMSE"
                  className="form-field"
                />
              </label>
            </div>

            <label className="block">
              <span className="text-sm font-semibold text-[#333333]">Circular title</span>
              <input
                value={title}
                onChange={(event) => setTitle(event.target.value)}
                placeholder="Enter the title as shown in the circular"
                required
                className="form-field"
              />
            </label>

            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="text-sm font-semibold text-[#333333]">Issuing authority</span>
                <input
                  value={authority}
                  onChange={(event) => setAuthority(event.target.value)}
                  className="form-field"
                />
              </label>
              <label className="block">
                <span className="text-sm font-semibold text-[#333333]">Effective date</span>
                <input
                  type="date"
                  value={effectiveDate}
                  onChange={(event) => setEffectiveDate(event.target.value)}
                  className="form-field"
                />
              </label>
            </div>

            <button
              type="submit"
              disabled={uploading}
              className="inline-flex w-full items-center justify-center gap-2 rounded-full bg-[#111111] px-5 py-3 text-sm font-semibold text-white transition hover:bg-[#303030] disabled:cursor-wait disabled:opacity-60"
            >
              <FilePlus2 className="h-4 w-4" />
              {uploading ? "Uploading…" : "Add circular"}
            </button>
          </form>
        </section>

        <section className="rounded-3xl border border-[#e5e5e5] bg-white p-6 shadow-sm sm:p-7">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-3">
              <span className="flex h-11 w-11 items-center justify-center rounded-2xl bg-[#f2f2f2] text-[#555555]">
                <FileCheck2 className="h-5 w-5" />
              </span>
              <div>
                <h2 className="text-lg font-semibold text-[#222222]">Published circulars</h2>
                <p className="mt-0.5 text-sm text-slate-500">
                  {circulars.length} {circulars.length === 1 ? "circular" : "circulars"}
                </p>
              </div>
            </div>
            <button
              type="button"
              onClick={loadCirculars}
              disabled={loading}
              className="inline-flex items-center gap-2 rounded-full border border-[#dddddd] px-3.5 py-2 text-xs font-semibold text-[#333333] transition hover:bg-[#f5f5f5] disabled:opacity-50"
            >
              <RefreshCw className={`h-3.5 w-3.5 ${loading ? "animate-spin" : ""}`} />
              Refresh
            </button>
          </div>

          {loading ? (
            <p className="py-12 text-center text-sm text-slate-500">Loading circulars…</p>
          ) : circulars.length === 0 ? (
            <div className="mt-6 rounded-2xl border border-dashed border-[#dddddd] bg-[#fafafa] px-5 py-10 text-center">
              <FileTextEmpty />
              <p className="mt-3 text-sm font-semibold text-[#333333]">
                Your policy library is empty
              </p>
              <p className="mt-1 text-xs text-slate-500">
                Add a circular to make it available for assessments.
              </p>
            </div>
          ) : (
            <div className="mt-5 space-y-3">
              {circulars.map((circular) => (
                <article
                  key={circular.id}
                  className={`rounded-2xl border p-4 ${
                    circular.is_superseded
                      ? "border-[#eeeeee] bg-[#fafafa] opacity-70"
                      : "border-[#e8e8e8] bg-[#ffffff]"
                  }`}
                >
                  <div className="flex flex-wrap items-start justify-between gap-3">
                    <div className="min-w-0">
                      <p className="text-xs font-semibold text-[#555555]">
                        {circular.circular_no}
                      </p>
                      <h3 className="mt-1 font-semibold text-[#222222]">{circular.title}</h3>
                    </div>
                    <span
                      className={`shrink-0 rounded-full px-2.5 py-1 text-[11px] font-semibold ${statusStyle(
                        circular.job_status
                      )}`}
                    >
                      {circular.is_superseded
                        ? "Replaced"
                        : statusLabel(circular.job_status)}
                    </span>
                  </div>
                  {circular.is_superseded && circular.superseded_by_id && (
                    <p className="mt-2 text-xs text-slate-500">
                      Replaced by a newer circular.
                    </p>
                  )}
                </article>
              ))}
            </div>
          )}

          {completedCirculars.length > 0 && activeCirculars.length > 1 && (
            <form
              onSubmit={handleSupersede}
              className="mt-7 border-t border-[#eeeeee] pt-6"
            >
              <div className="flex items-center gap-2">
                <Replace className="h-4 w-4 text-[#555555]" />
                <h3 className="text-sm font-semibold text-[#333333]">
                  Replace an older circular
                </h3>
              </div>
              <p className="mt-1 text-xs leading-5 text-slate-500">
                Choose the new version and the circular it replaces.
              </p>
              <div className="mt-4 grid gap-3 sm:grid-cols-2">
                <label className="text-xs font-semibold text-slate-600">
                  New version
                  <select
                    value={newCircularId}
                    onChange={(event) => setNewCircularId(event.target.value)}
                    required
                    className="form-field"
                  >
                    <option value="">Select a ready circular</option>
                    {completedCirculars.map((item) => (
                      <option key={item.id} value={item.id}>
                        {item.circular_no} — {item.title}
                      </option>
                    ))}
                  </select>
                </label>
                <label className="text-xs font-semibold text-slate-600">
                  Replaces
                  <select
                    value={oldCircularId}
                    onChange={(event) => setOldCircularId(event.target.value)}
                    required
                    className="form-field"
                  >
                    <option value="">Select an active circular</option>
                    {activeCirculars.map((item) => (
                      <option key={item.id} value={item.id}>
                        {item.circular_no} — {item.title}
                      </option>
                    ))}
                  </select>
                </label>
              </div>
              <button
                type="submit"
                disabled={
                  superseding ||
                  !newCircularId ||
                  !oldCircularId ||
                  newCircularId === oldCircularId
                }
                className="mt-4 inline-flex items-center gap-2 rounded-full border border-[#d8d8d8] px-4 py-2.5 text-sm font-semibold text-[#333333] transition hover:bg-[#f5f5f5] disabled:cursor-not-allowed disabled:opacity-50"
              >
                <ArrowUpRight className="h-4 w-4" />
                {superseding ? "Updating…" : "Replace circular"}
              </button>
            </form>
          )}
        </section>
      </div>
    </main>
  );
}

function FileTextEmpty() {
  return (
    <span className="mx-auto flex h-10 w-10 items-center justify-center rounded-xl bg-[#f0f0f0] text-[#555555]">
      <FileCheck2 className="h-5 w-5" />
    </span>
  );
}
