import { useState } from "react";
import { DetailsFields, detailsErrors } from "./DetailsFields";
import { NewPasswordFields } from "./NewPasswordFields";
import { Button, ButtonLink, Details, ErrorMessage, Page, TextLink } from "./ui";
import { newPasswordErrors, useForm } from "./useForm";

const EMPTY = {
  full_name: "",
  email: "",
  phone: "",
  department: "",
  password: "",
  confirm_password: ""
};

export default function RegistrationForm() {
  const [registered, setRegistered] = useState(null);
  const { values, errors, message, busy, formProps, bind } = useForm({
    initial: EMPTY,
    validate: (current) => ({ ...detailsErrors(current), ...newPasswordErrors(current) }),
    path: "registrations",
    toBody: ({ confirm_password, ...data }) => ({ ...data, email: data.email.trim() }),
    onSuccess: setRegistered
  });

  if (registered) {
    return (
      <Page title="Registration complete" intro={`Thank you, ${registered.full_name}.`}>
        <Details rows={[
          ["Email", registered.email],
          ["Phone", registered.phone],
          ["Department", registered.department]
        ]} />
        <div className="h-6" />
        <ButtonLink to="/login">Go to login</ButtonLink>
      </Page>
    );
  }

  return (
    <Page title="Registration" intro="All fields are required." width="max-w-3xl">
      <form {...formProps} className="grid gap-x-6 gap-y-5 sm:grid-cols-2">
        <DetailsFields errors={errors} bind={bind} ownDetails />
        <NewPasswordFields label="Password" values={values} errors={errors} bind={bind} />
        <ErrorMessage className="sm:col-span-2">{message}</ErrorMessage>
        <Button type="submit" busy={busy} busyText="Registering..." className="sm:col-span-2">Register</Button>
      </form>
      <p className="mt-6 text-center">Already registered? <TextLink to="/login">Log in</TextLink></p>
    </Page>
  );
}
