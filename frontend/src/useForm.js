import { useRef, useState } from "react";
import { api } from "./api";

// Values, errors and submission shared by every form. validate returns errors by field name.
export function useForm({ initial, validate, path, method, toBody, keepValues = false, onSuccess }) {
  const form = useRef(null);
  const [values, setValues] = useState(initial);
  const [errors, setErrors] = useState({});
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);

  function change(event) {
    const { name, value } = event.target;
    setValues((current) => ({ ...current, [name]: value }));
    setErrors((current) => ({ ...current, [name]: undefined }));
  }

  function showErrors(found) {
    setErrors(found);
    const first = Object.keys(initial).find((name) => found[name]);
    form.current?.elements[first]?.focus();
  }

  async function submit(event) {
    event.preventDefault();
    if (busy) {
      return;
    }
    setMessage("");
    const found = validate(values);
    if (Object.keys(found).length) {
      showErrors(found);
      return;
    }

    setBusy(true);
    const result = await api(path, toBody(values), method);
    setBusy(false);
    if (result.ok) {
      if (!keepValues) {
        setValues(initial);
      }
      setErrors({});
      onSuccess(result.data);
    } else {
      setMessage(result.data.message);
      showErrors(result.data.errors || {});
    }
  }

  return {
    values,
    errors,
    message,
    busy,
    formProps: { ref: form, onSubmit: submit, noValidate: true },
    bind: (name) => ({ value: values[name], onChange: change })
  };
}

export function emailError(email) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email.trim()) ? undefined : "Enter a valid email address.";
}

export function newPasswordErrors({ password, confirm_password }) {
  const errors = {};
  if (password.length < 6) {
    errors.password = "Password must be at least 6 characters.";
  }
  if (!confirm_password) {
    errors.confirm_password = "Enter the password again.";
  } else if (confirm_password !== password) {
    errors.confirm_password = "Passwords do not match.";
  }
  return errors;
}
