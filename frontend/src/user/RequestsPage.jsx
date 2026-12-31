import { useState } from "react";
import { useNavigate, useSearchParams } from "react-router";
import { Field, textAreaClass } from "../Field";
import { Badge, Button, Card, Content, ErrorMessage, Notice, Pager, formatTime, pageFrom } from "../ui";
import { useForm } from "../useForm";
import { useLoad } from "../useLoad";

function validate({ subject, message }) {
  return {
    ...(!subject.trim() && { subject: "Enter a subject." }),
    ...(!message.trim() && { message: "Describe what you need." })
  };
}

export default function RequestsPage() {
  const navigate = useNavigate();
  const [params] = useSearchParams();
  const [sent, setSent] = useState(false);
  const { data, waiting, reload } = useLoad(`requests?page=${pageFrom(params)}`);
  const { errors, message, busy, formProps, bind } = useForm({
    initial: { subject: "", message: "" },
    validate,
    path: "requests",
    toBody: (values) => values,
    onSuccess: () => {
      setSent(true);
      navigate("/requests", { replace: true });
      reload();
    }
  });

  return (
    <Content title="My requests" intro="Ask the super admin for help and follow the answer here." width="max-w-4xl">
      <Card title="New request">
        <form {...formProps} onChange={() => setSent(false)} className="grid gap-5">
          <Field name="subject" label="Subject" error={errors.subject}>
            {(props) => <input {...props} {...bind("subject")} type="text" autoComplete="off" maxLength={150} />}
          </Field>
          <Field name="message" label="Message" error={errors.message}>
            {(props) => <textarea {...props} {...bind("message")} maxLength={2000} className={textAreaClass} />}
          </Field>
          <ErrorMessage>{message}</ErrorMessage>
          {sent && <Notice>Your request is sent.</Notice>}
          <div><Button type="submit" busy={busy} busyText="Sending...">Send request</Button></div>
        </form>
      </Card>
      <Card title="Sent requests">
        {waiting}
        {data && data.items.length === 0 && <p className="text-slate-600">There are no requests here.</p>}
        {data && data.items.length > 0 && (
          <ul className="divide-y divide-slate-200">
            {data.items.map((request) => (
              <li key={request.id} className="py-4 first:pt-0">
                <div className="flex flex-wrap items-start justify-between gap-2">
                  <h3 className="min-w-0 font-bold break-words">{request.subject}</h3>
                  <Badge>{request.status}</Badge>
                </div>
                <p className="text-sm text-slate-600">Request {request.id}, {formatTime(request.created_at)}</p>
                <p className="mt-2 break-words whitespace-pre-wrap">{request.message}</p>
                {request.reply && (
                  <div className="mt-3 rounded-lg bg-slate-100 px-4 py-3">
                    <p className="text-sm font-semibold text-slate-700">Reply, {formatTime(request.updated_at)}</p>
                    <p className="mt-1 break-words whitespace-pre-wrap">{request.reply}</p>
                  </div>
                )}
              </li>
            ))}
          </ul>
        )}
        {data && data.total > 0 && <Pager data={data} linkTo={(page) => `?page=${page}`} />}
      </Card>
    </Content>
  );
}
