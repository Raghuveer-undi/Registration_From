export const controlClass =
  "h-11 w-full rounded-lg border border-slate-400 bg-white px-3 text-slate-900 transition-colors "
  + "hover:border-slate-500 focus:border-blue-600 focus:outline-2 focus:outline-blue-600 "
  + "aria-invalid:border-red-700 aria-invalid:bg-red-50";

export const textAreaClass = `${controlClass.replace("h-11", "min-h-32")} py-2`;

// Label, control and note. The children function receives the control's props.
export function Field({ name, label, error, hint, children }) {
  const note = error || hint;
  return (
    <div className="flex min-w-0 flex-col gap-1.5">
      <label htmlFor={name} className="font-semibold text-slate-700">{label}</label>
      {children({
        id: name,
        name,
        required: true,
        className: controlClass,
        "aria-invalid": Boolean(error),
        "aria-describedby": note ? `${name}-note` : undefined
      })}
      {note && (
        <p id={`${name}-note`} className={`text-sm ${error ? "text-red-700" : "text-slate-600"}`}>
          {note}
        </p>
      )}
    </div>
  );
}
