import { useNavigate } from "react-router";
import { Field } from "./Field";
import { PasswordInput } from "./PasswordInput";
import { Button, ErrorMessage, Page, TextLink } from "./ui";
import { emailError, useForm } from "./useForm";

function validate({ email, password }) {
  const errors = {};
  if (emailError(email)) {
    errors.email = emailError(email);
  }
  if (!password) {
    errors.password = "Enter your password.";
  }
  return errors;
}

export default function LoginPage() {
  const navigate = useNavigate();
  const { errors, message, busy, formProps, bind } = useForm({
    initial: { email: "", password: "" },
    validate,
    path: "auth/login",
    toBody: ({ email, password }) => ({ email: email.trim(), password }),
    onSuccess: (user) => navigate(user.is_admin ? "/superadmin" : "/", { replace: true })
  });

  return (
    <Page title="Login" intro="Use the email you registered with.">
      <form {...formProps} className="grid gap-5">
        <Field name="email" label="Email" error={errors.email}>
          {(props) => <input {...props} {...bind("email")} type="email" autoComplete="username" maxLength={254} />}
        </Field>
        <Field name="password" label="Password" error={errors.password}>
          {(props) => (
            <PasswordInput {...props} {...bind("password")} label="password" autoComplete="current-password" />
          )}
        </Field>
        <p className="text-right"><TextLink to="/forgot-password">Forgot password?</TextLink></p>
        <ErrorMessage>{message}</ErrorMessage>
        <Button type="submit" busy={busy} busyText="Logging in...">Log in</Button>
      </form>
      <p className="mt-6 text-center">New here? <TextLink to="/register">Create an account</TextLink></p>
    </Page>
  );
}
