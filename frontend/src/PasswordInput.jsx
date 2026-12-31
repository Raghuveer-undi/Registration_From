import { useState } from "react";

export function PasswordInput({ className, label, autoComplete = "new-password", ...props }) {
  const [visible, setVisible] = useState(false);
  return (
    <div className="relative">
      <input
        {...props}
        type={visible ? "text" : "password"}
        autoComplete={autoComplete}
        maxLength={128}
        className={`${className} pr-16`}
      />
      <button
        type="button"
        onClick={() => setVisible((current) => !current)}
        aria-label={`${visible ? "Hide" : "Show"} ${label}`}
        className="absolute inset-y-1 right-1 cursor-pointer rounded-md px-3 text-sm font-semibold text-blue-700 hover:bg-blue-50 focus-visible:outline-2 focus-visible:outline-blue-600"
      >
        {visible ? "Hide" : "Show"}
      </button>
    </div>
  );
}

const LEVELS = [
  { text: "Too short", bar: "bg-red-600" },
  { text: "Weak", bar: "bg-red-600" },
  { text: "Fair", bar: "bg-amber-500" },
  { text: "Strong", bar: "bg-green-600" }
];

// A rough guide only: longer and more varied passwords score higher.
function strength(password) {
  if (password.length < 6) {
    return 0;
  }
  const kinds = [/[a-z]/, /[A-Z]/, /[0-9]/, /[^a-zA-Z0-9]/].filter((kind) => kind.test(password)).length;
  if (kinds < 2 || password.length < 8 || new Set(password).size < 5) {
    return 1;
  }
  return password.length >= 12 && kinds >= 3 ? 3 : 2;
}

export function PasswordStrength({ password }) {
  if (!password) {
    return null;
  }
  const level = strength(password);
  return (
    <div className="flex items-center gap-3">
      <div className="grid flex-1 grid-cols-3 gap-1" aria-hidden="true">
        {[1, 2, 3].map((step) => (
          <span
            key={step}
            className={`h-1.5 rounded-full transition-colors ${step <= level ? LEVELS[level].bar : "bg-slate-200"}`}
          />
        ))}
      </div>
      <p className="text-sm text-slate-600" role="status">
        <span className="sr-only">Password strength: </span>{LEVELS[level].text}
      </p>
    </div>
  );
}
