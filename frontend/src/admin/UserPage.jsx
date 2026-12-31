import { useLocation, useParams } from "react-router";
import { useUser } from "../AreaLayout";
import { Badge, ButtonLink, Card, ConfirmButton, Content, Details, ErrorMessage, Notice, TextLink, formatTime } from "../ui";
import { useAction } from "../useAction";
import { useLoad } from "../useLoad";

function AccessControls({ person, onChange }) {
  const { run, busy, message } = useAction();
  const { is_admin, is_active } = person;

  async function change(changes) {
    const body = { is_admin, is_active, ...changes };
    if (await run(`admin/registrations/${person.id}/access`, body, "PUT")) {
      onChange();
    }
  }

  return (
    <div className="grid gap-4">
      <div className="flex flex-wrap gap-3">
        <ConfirmButton
          key={`active-${is_active}`}
          danger={is_active}
          busy={busy}
          question={is_active ? "Log them out and stop them logging in?" : "Let them log in again?"}
          onConfirm={() => change({ is_active: !is_active })}
        >
          {is_active ? "Block account" : "Unblock account"}
        </ConfirmButton>
        <ConfirmButton
          key={`admin-${is_admin}`}
          danger={!is_admin}
          busy={busy}
          question={is_admin ? "Remove their super admin access? They must log in again." : "Let them see and change everyone's details? They must log in again."}
          onConfirm={() => change({ is_admin: !is_admin })}
        >
          {is_admin ? "Make end user" : "Make super admin"}
        </ConfirmButton>
      </div>
      <ErrorMessage>{message}</ErrorMessage>
    </div>
  );
}

export default function UserPage() {
  const { id } = useParams();
  const { user } = useUser();
  const saved = useLocation().state?.saved;
  const { data, waiting, reload } = useLoad(`admin/registrations/${encodeURIComponent(id)}`);

  return (
    <Content title="User details" intro={data?.full_name} width="max-w-3xl">
      {waiting}
      {saved && data && <Notice>Changes saved.</Notice>}
      {data && (
        <>
          <Card>
            <Details rows={[
              ["ID", data.id],
              ["Full name", data.full_name],
              ["Email", data.email],
              ["Phone", data.phone],
              ["Department", data.department],
              ["Role", <Badge key="role">{data.is_admin ? "Super admin" : "End user"}</Badge>],
              ["Status", <Badge key="status">{data.is_active ? "Active" : "Blocked"}</Badge>],
              ["Registered", formatTime(data.created_at)]
            ]} />
            <div className="mt-5"><ButtonLink to={`/superadmin/users/${data.id}/edit`}>Edit details</ButtonLink></div>
          </Card>
          <Card title="Access">
            {data.id === user.id
              ? <p className="text-slate-600">This is your own account. Another super admin must change its access.</p>
              : <AccessControls person={data} onChange={reload} />}
          </Card>
        </>
      )}
      <p><TextLink to="/superadmin/users">Back to all users</TextLink></p>
    </Content>
  );
}
