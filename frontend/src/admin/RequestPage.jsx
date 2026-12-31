import { useState } from "react";
import { useParams } from "react-router";
import { Field, textAreaClass } from "../Field";
import { Badge, Button, Card, Content, Details, ErrorMessage, Notice, TextLink, formatTime } from "../ui";
import { useForm } from "../useForm";
import { useLoad } from "../useLoad";
import { STATUSES } from "./RequestsPage";

function ReplyForm({ request, onSaved }) {
  const [saved, setSaved] = useState(false);
  const { errors, message, busy, formProps, bind } = useForm({
    initial: { status: request.status, reply: request.reply || "" },
    validate: () => ({}),
    method: "PUT",
    path: `admin/requests/${request.id}`,
    toBody: (values) => values,
    keepValues: true,
    onSuccess: () => {
      setSaved(true);
      onSaved();
    }
  });

  return (
    <form {...formProps} onChange={() => setSaved(false)} className="grid gap-5">
      <div className="max-w-60">
        <Field name="status" label="Status" error={errors.status}>
          {(props) => (
            <select {...props} {...bind("status")}>
              {STATUSES.map((name) => <option key={name}>{name}</option>)}
            </select>
          )}
        </Field>
      </div>
      <Field name="reply" label="Reply (optional)" error={errors.reply} hint="The user sees this on their requests page.">
        {(props) => <textarea {...props} {...bind("reply")} required={false} maxLength={2000} className={textAreaClass} />}
      </Field>
      <ErrorMessage>{message}</ErrorMessage>
      {saved && <Notice>Request updated.</Notice>}
      <div><Button type="submit" busy={busy} busyText="Saving...">Save</Button></div>
    </form>
  );
}

export default function RequestPage() {
  const { id } = useParams();
  const { data, waiting, reload } = useLoad(`admin/requests/${encodeURIComponent(id)}`);

  return (
    <Content title={data ? `Request ${data.id}` : "Request"} intro={data?.subject} width="max-w-3xl">
      {waiting}
      {data && (
        <>
          <Card>
            <Details rows={[
              ["From", <TextLink key="from" to={`/superadmin/users/${data.person.id}`}>{data.person.full_name}</TextLink>],
              ["Email", data.person.email],
              ["Phone", data.person.phone],
              ["Department", data.person.department],
              ["Status", <Badge key="status">{data.status}</Badge>],
              ["Sent", formatTime(data.created_at)],
              ["Message", <span key="message" className="whitespace-pre-wrap">{data.message}</span>]
            ]} />
          </Card>
          <Card title="Answer"><ReplyForm key={data.id} request={data} onSaved={reload} /></Card>
        </>
      )}
      <p><TextLink to="/superadmin/requests">Back to all requests</TextLink></p>
    </Content>
  );
}
