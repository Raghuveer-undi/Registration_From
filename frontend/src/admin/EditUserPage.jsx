import { useNavigate, useParams } from "react-router";
import { useUser } from "../AreaLayout";
import { DetailsFields, detailsErrors } from "../DetailsFields";
import { Button, Card, Content, ErrorMessage, TextLink } from "../ui";
import { useForm } from "../useForm";
import { useLoad } from "../useLoad";

function EditForm({ person }) {
  const navigate = useNavigate();
  const { user, reloadUser } = useUser();
  const { full_name, email, phone, department } = person;
  const { errors, message, busy, formProps, bind } = useForm({
    initial: { full_name, email, phone, department },
    validate: detailsErrors,
    method: "PUT",
    path: `admin/registrations/${person.id}`,
    toBody: (values) => ({ ...values, email: values.email.trim() }),
    keepValues: true,
    onSuccess: () => {
      if (person.id === user.id) {
        reloadUser();
      }
      navigate(`/superadmin/users/${person.id}`, { replace: true, state: { saved: true } });
    }
  });

  return (
    <form {...formProps} className="grid gap-x-6 gap-y-5 sm:grid-cols-2">
      <DetailsFields errors={errors} bind={bind} />
      <ErrorMessage className="sm:col-span-2">{message}</ErrorMessage>
      <div className="flex flex-wrap items-center gap-6 sm:col-span-2">
        <Button type="submit" busy={busy} busyText="Saving...">Save changes</Button>
        <TextLink to={`/superadmin/users/${person.id}`}>Cancel</TextLink>
      </div>
    </form>
  );
}

export default function EditUserPage() {
  const { id } = useParams();
  const { data, waiting } = useLoad(`admin/registrations/${encodeURIComponent(id)}`);
  return (
    <Content title="Edit user" intro={data?.full_name} width="max-w-3xl">
      {waiting}
      {data && <Card><EditForm key={data.id} person={data} /></Card>}
      {!data && <p><TextLink to="/superadmin/users">Back to all users</TextLink></p>}
    </Content>
  );
}
