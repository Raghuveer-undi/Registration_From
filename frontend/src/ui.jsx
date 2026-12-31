import { useState } from "react";
import { Link } from "react-router";

const focusClass = "focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-blue-600";
const buttonClass =
  "inline-flex h-11 cursor-pointer items-center justify-center gap-2 rounded-lg bg-blue-700 px-6 "
  + `font-semibold text-white transition-colors hover:bg-blue-800 disabled:cursor-wait disabled:opacity-70 ${focusClass}`;
const smallClass =
  "cursor-pointer rounded-md border px-3 py-1.5 text-sm font-semibold transition-colors "
  + `disabled:cursor-wait disabled:opacity-70 ${focusClass}`;
const blueOutline = "border-blue-700 text-blue-700 hover:bg-blue-50";
const redOutline = "border-red-700 text-red-700 hover:bg-red-50";

// A page of its own, for visitors who are not signed in.
export function Page({ title, intro, width = "max-w-md", children }) {
  return (
    <div className="min-h-screen bg-slate-100 px-4 py-8 text-slate-900 sm:py-14">
      <title>{title}</title>
      <main className={`mx-auto overflow-hidden rounded-2xl bg-white shadow-lg ${width}`}>
        <header className="bg-blue-800 px-6 py-7 text-white sm:px-10">
          <h1 className="text-3xl font-bold">{title}</h1>
          {intro && <p className="mt-1 text-blue-100">{intro}</p>}
        </header>
        <div className="px-6 py-8 sm:px-10">{children}</div>
      </main>
    </div>
  );
}

// The heading and width of a page inside one of the signed-in areas.
export function Content({ title, intro, width = "", children }) {
  return (
    <div className={width}>
      <title>{title}</title>
      <h1 className="text-2xl font-bold">{title}</h1>
      {intro && <p className="mt-1 text-slate-600">{intro}</p>}
      <div className="mt-6 grid gap-6 *:min-w-0">{children}</div>
    </div>
  );
}

export function Card({ title, children }) {
  return (
    <section className="rounded-xl border border-slate-200 bg-white p-5 sm:p-6">
      {title && <h2 className="mb-4 text-lg font-bold">{title}</h2>}
      {children}
    </section>
  );
}

export function Button({ busy = false, busyText, className = "", children, ...props }) {
  return (
    <button {...props} disabled={busy} className={`${buttonClass} ${className}`}>
      {busy && (
        <span
          aria-hidden="true"
          className="size-4 rounded-full border-2 border-white border-t-transparent motion-safe:animate-spin"
        />
      )}
      {busy ? busyText : children}
    </button>
  );
}

export function ButtonLink(props) {
  return <Link {...props} className={buttonClass} />;
}

export function SmallLink(props) {
  return <Link {...props} className={`${smallClass} ${blueOutline}`} />;
}

// Asks once more in place before doing something that affects other people.
export function ConfirmButton({ question, danger = false, busy, onConfirm, children }) {
  const [asking, setAsking] = useState(false);
  const colour = danger ? redOutline : blueOutline;
  if (!asking) {
    return (
      <button type="button" disabled={busy} className={`${smallClass} ${colour}`} onClick={() => setAsking(true)}>
        {children}
      </button>
    );
  }
  return (
    <span role="group" aria-label={question} className="inline-flex flex-wrap items-center gap-2">
      <span className="text-sm">{question}</span>
      <button
        type="button"
        autoFocus
        className={`${smallClass} ${colour}`}
        onClick={() => {
          setAsking(false);
          onConfirm();
        }}
      >
        Yes
      </button>
      <button type="button" className={`${smallClass} border-slate-400 text-slate-700 hover:bg-slate-50`} onClick={() => setAsking(false)}>
        Cancel
      </button>
    </span>
  );
}

export function TextLink(props) {
  return <Link {...props} className={`rounded font-semibold text-blue-700 underline-offset-2 hover:underline ${focusClass}`} />;
}

export function ErrorMessage({ children, className = "" }) {
  return (
    <div role="alert" className={`empty:hidden ${className}`}>
      {children && <p className="rounded-lg bg-red-50 px-4 py-3 text-red-800">{children}</p>}
    </div>
  );
}

export function Notice({ children }) {
  return <p role="status" className="rounded-lg bg-green-50 px-4 py-3 text-green-900">{children}</p>;
}

const BADGES = {
  Open: "bg-amber-100 text-amber-900",
  "In progress": "bg-blue-100 text-blue-900",
  Resolved: "bg-green-100 text-green-900",
  Active: "bg-green-100 text-green-900",
  Blocked: "bg-red-100 text-red-900",
  "Super admin": "bg-slate-800 text-white",
  "End user": "bg-slate-200 text-slate-800"
};

export function Badge({ children }) {
  return <span className={`inline-block rounded-full px-2.5 py-0.5 text-sm font-semibold whitespace-nowrap ${BADGES[children]}`}>{children}</span>;
}

export function Details({ rows }) {
  return (
    <dl className="divide-y divide-slate-200">
      {rows.map(([term, value]) => (
        <div key={term} className="flex flex-col py-3 sm:flex-row">
          <dt className="w-32 shrink-0 font-semibold text-slate-600">{term}</dt>
          <dd className="min-w-0 break-words">{value}</dd>
        </div>
      ))}
    </dl>
  );
}

// columns are the headings; the last one stays visible while the rest scrolls sideways.
export function Table({ label, columns, children }) {
  return (
    <div className="overflow-x-auto rounded-lg border border-slate-200" tabIndex={0} role="region" aria-label={label}>
      <table className="w-full text-left whitespace-nowrap">
        <thead className="bg-slate-100 text-sm text-slate-700">
          <tr>
            {columns.map((name, index) => (
              <th
                key={name}
                scope="col"
                className={`px-4 py-3 font-semibold ${index === columns.length - 1 ? "sticky right-0 border-l border-slate-200 bg-slate-100" : ""}`}
              >
                {name}
              </th>
            ))}
          </tr>
        </thead>
        <tbody className="divide-y divide-slate-200">{children}</tbody>
      </table>
    </div>
  );
}

export function ActionsCell({ children }) {
  return (
    <td className="sticky right-0 border-l border-slate-200 bg-white px-4 py-3">
      <div className="flex gap-2">{children}</div>
    </td>
  );
}

// data is one page from the API. linkTo turns a page number into a link.
export function Pager({ data, linkTo }) {
  const pages = Math.max(1, Math.ceil(data.total / data.page_size));
  return (
    <nav aria-label="Pages" className="mt-4 flex flex-wrap items-center justify-end gap-3">
      <span className="text-slate-600">{data.total} found, page {data.page} of {pages}</span>
      {data.page > 1 && <SmallLink to={linkTo(Math.min(data.page - 1, pages))}>Previous</SmallLink>}
      {data.page < pages && <SmallLink to={linkTo(data.page + 1)}>Next</SmallLink>}
    </nav>
  );
}

export function pageFrom(params) {
  return Math.max(1, Number.parseInt(params.get("page"), 10) || 1);
}

export function formatDate(value) {
  return new Date(value).toLocaleDateString(undefined, { dateStyle: "medium" });
}

export function formatTime(value) {
  return new Date(value).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });
}
