import { Field } from "./Field";
import { emailError } from "./useForm";

// Keep in step with Department in backend/app/schemas.py.
const DEPARTMENTS = [
  "Emergency", "Cardiology", "Pharmacy", "Laboratory",
  "Radiology", "IT", "HR", "Facilities"
];

export function profileErrors(values) {
  const errors = {};
  if (values.full_name.trim().length < 2) {
    errors.full_name = "Enter the full name.";
  }
  if (!/^\+?[0-9]{10,15}$/.test(values.phone.replace(/[\s()-]/g, ""))) {
    errors.phone = "Enter a valid phone number (10-15 digits).";
  }
  return errors;
}

export function detailsErrors(values) {
  const errors = profileErrors(values);
  if (emailError(values.email)) {
    errors.email = emailError(values.email);
  }
  if (!values.department) {
    errors.department = "Select a department.";
  }
  return errors;
}

export function NameField({ errors, bind, autoComplete = "off" }) {
  return (
    <Field name="full_name" label="Full name" error={errors.full_name}>
      {(props) => <input {...props} {...bind("full_name")} type="text" autoComplete={autoComplete} maxLength={150} />}
    </Field>
  );
}

export function PhoneField({ errors, bind, autoComplete = "off" }) {
  return (
    <Field name="phone" label="Phone number" error={errors.phone}>
      {(props) => <input {...props} {...bind("phone")} type="tel" autoComplete={autoComplete} maxLength={25} />}
    </Field>
  );
}

// ownDetails lets the browser offer the visitor's own name, email and phone.
export function DetailsFields({ errors, bind, ownDetails = false }) {
  const fill = (value) => (ownDetails ? value : "off");
  return (
    <>
      <NameField errors={errors} bind={bind} autoComplete={fill("name")} />
      <Field name="email" label="Email" error={errors.email}>
        {(props) => <input {...props} {...bind("email")} type="email" autoComplete={fill("email")} maxLength={254} />}
      </Field>
      <PhoneField errors={errors} bind={bind} autoComplete={fill("tel")} />
      <Field name="department" label="Department" error={errors.department}>
        {(props) => (
          <select {...props} {...bind("department")}>
            <option value="" disabled>Select a department</option>
            {DEPARTMENTS.map((name) => <option key={name}>{name}</option>)}
          </select>
        )}
      </Field>
    </>
  );
}
