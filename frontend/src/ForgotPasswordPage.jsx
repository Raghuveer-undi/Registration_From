import { useState } from "react";
import { Field } from "./Field";
import { Button, ErrorMessage, Notice, Page, TextLink } from "./ui";
import { emailError, useForm } from "./useForm";

export default function ForgotPasswordPage() {
  const [sent, setSent] = useState("");
  const { errors, message, busy, formProps, bind } = useForm({
    initial: { email: "" },
    validate: ({ email }) => (emailError(email) ? { email: emailError(email) } : {}),
    path: "auth/forgot-password",
    toBody: ({ email }) => ({ email: email.trim() }),
    onSuccess: (data) => setSent(data.message)
  });

  return (
    <Page title="Forgot password" intro={sent ? undefined : "We will email you a link to choose a new one."}>
      {sent ? (
        <Notice>{sent} It works for 30 minutes. Check your spam folder too.</Notice>
      ) : (
        <form {...formProps} className="grid gap-5">
          <Field name="email" label="Email" error={errors.email}>
            {(props) => <input {...props} {...bind("email")} type="email" autoComplete="email" maxLength={254} />}
          </Field>
          <ErrorMessage>{message}</ErrorMessage>
          <Button type="submit" busy={busy} busyText="Sending...">Send reset link</Button>
        </form>
      )}
      <p className="mt-6 text-center"><TextLink to="/login">Back to login</TextLink></p>
    </Page>
  );
}
