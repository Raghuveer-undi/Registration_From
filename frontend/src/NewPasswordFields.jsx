import { Field } from "./Field";
import { PasswordInput, PasswordStrength } from "./PasswordInput";

export function NewPasswordFields({ label, values, errors, bind }) {
  const matches = values.confirm_password && values.confirm_password === values.password;
  return (
    <>
      <div className="flex min-w-0 flex-col gap-2">
        <Field name="password" label={label} error={errors.password} hint="At least 6 characters.">
          {(props) => <PasswordInput {...props} {...bind("password")} label="password" />}
        </Field>
        <PasswordStrength password={values.password} />
      </div>
      <Field
        name="confirm_password"
        label="Confirm password"
        error={errors.confirm_password}
        hint={matches ? "Passwords match." : undefined}
      >
        {(props) => <PasswordInput {...props} {...bind("confirm_password")} label="confirmed password" />}
      </Field>
    </>
  );
}
