import { useState } from "react";
import { useUser } from "./AreaLayout";
import { NameField, PhoneField, profileErrors } from "./DetailsFields";
import { Field } from "./Field";
import { NewPasswordFields } from "./NewPasswordFields";
import { PasswordInput } from "./PasswordInput";
import { Button, Card, Content, Details, ErrorMessage, Notice, formatDate } from "./ui";
import { newPasswordErrors, useForm } from "./useForm";

function ContactForm() {
  const { user, reloadUser } = useUser();
  const [saved, setSaved] = useState(false);
  const { errors, message, busy, formProps, bind } = useForm({
    initial: { full_name: user.full_name, phone: user.phone },
    validate: profileErrors,
    method: "PUT",
    path: "auth/profile",
    toBody: (values) => values,
    keepValues: true,
    onSuccess: () => {
      setSaved(true);
      reloadUser();
    }
  });

  return (
    <form {...formProps} onChange={() => setSaved(false)} className="grid gap-5 sm:grid-cols-2">
      <NameField errors={errors} bind={bind} autoComplete="name" />
      <PhoneField errors={errors} bind={bind} autoComplete="tel" />
      <div className="grid justify-items-start gap-4 sm:col-span-2">
        <ErrorMessage>{message}</ErrorMessage>
        {saved && <Notice>Your details are saved.</Notice>}
        <Button type="submit" busy={busy} busyText="Saving...">Save details</Button>
      </div>
    </form>
  );
}

function PasswordForm() {
  const [saved, setSaved] = useState(false);
  const { values, errors, message, busy, formProps, bind } = useForm({
    initial: { current_password: "", password: "", confirm_password: "" },
    validate: (current) => ({
      ...(!current.current_password && { current_password: "Enter your current password." }),
      ...newPasswordErrors(current)
    }),
    path: "auth/change-password",
    toBody: ({ current_password, password }) => ({ current_password, password }),
    onSuccess: () => setSaved(true)
  });

  return (
    <form {...formProps} onChange={() => setSaved(false)} className="grid gap-5 sm:grid-cols-2">
      <div className="sm:col-span-2 sm:w-1/2 sm:pr-2.5">
        <Field name="current_password" label="Current password" error={errors.current_password}>
          {(props) => (
            <PasswordInput {...props} {...bind("current_password")} label="current password" autoComplete="current-password" />
          )}
        </Field>
      </div>
      <NewPasswordFields label="New password" values={values} errors={errors} bind={bind} />
      <div className="grid justify-items-start gap-4 sm:col-span-2">
        <ErrorMessage>{message}</ErrorMessage>
        {saved && <Notice>Your password is changed. Other devices have been logged out.</Notice>}
        <Button type="submit" busy={busy} busyText="Saving...">Change password</Button>
      </div>
    </form>
  );
}

export default function ProfilePage() {
  const { user } = useUser();
  return (
    <Content title="My profile" width="max-w-3xl">
      <Card title="Account">
        <Details rows={[
          ["Email", user.email],
          ["Department", user.department],
          ["Registered", formatDate(user.created_at)]
        ]} />
        {!user.is_admin && <p className="mt-3 text-sm text-slate-600">To change these, send a request to the super admin.</p>}
      </Card>
      <Card title="Contact details"><ContactForm /></Card>
      <Card title="Change password"><PasswordForm /></Card>
    </Content>
  );
}
