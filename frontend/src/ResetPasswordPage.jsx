import { useState } from "react";
import { useLocation } from "react-router";
import { NewPasswordFields } from "./NewPasswordFields";
import { Button, ButtonLink, ErrorMessage, Notice, Page, TextLink } from "./ui";
import { newPasswordErrors, useForm } from "./useForm";

export default function ResetPasswordPage() {
  const token = new URLSearchParams(useLocation().hash.slice(1)).get("token");
  const [changed, setChanged] = useState(false);
  const { values, errors, message, busy, formProps, bind } = useForm({
    initial: { password: "", confirm_password: "" },
    validate: newPasswordErrors,
    path: "auth/reset-password",
    toBody: ({ password }) => ({ token, password }),
    onSuccess: () => setChanged(true)
  });

  if (changed) {
    return (
      <Page title="Password changed">
        <div className="grid gap-6">
          <Notice>You can now log in with your new password.</Notice>
          <ButtonLink to="/login">Go to login</ButtonLink>
        </div>
      </Page>
    );
  }

  return (
    <Page title="Choose a new password">
      {token ? (
        <form {...formProps} className="grid gap-5">
          <NewPasswordFields label="New password" values={values} errors={errors} bind={bind} />
          <ErrorMessage>{message}</ErrorMessage>
          <Button type="submit" busy={busy} busyText="Saving...">Change password</Button>
        </form>
      ) : (
        <ErrorMessage>This reset link is incomplete. Open the full link or request a new one.</ErrorMessage>
      )}
      <p className="mt-6 text-center"><TextLink to="/forgot-password">Request a new link</TextLink></p>
    </Page>
  );
}
