import { AnnouncementList, useAnnouncements } from "../Announcements";
import { Field, textAreaClass } from "../Field";
import { Button, Card, ConfirmButton, Content, ErrorMessage } from "../ui";
import { useAction } from "../useAction";
import { useForm } from "../useForm";

function validate({ title, body }) {
  return {
    ...(!title.trim() && { title: "Enter a title." }),
    ...(!body.trim() && { body: "Enter the announcement." })
  };
}

export default function AnnouncementsPage() {
  const { data, waiting, reload } = useAnnouncements();
  const remove = useAction();
  const { errors, message, busy, formProps, bind } = useForm({
    initial: { title: "", body: "" },
    validate,
    path: "announcements",
    toBody: (values) => values,
    onSuccess: reload
  });

  async function deleteItem(item) {
    if (await remove.run(`announcements/${item.id}`, null, "DELETE")) {
      reload();
    }
  }

  return (
    <Content title="Announcements" intro="End users see these on their dashboard." width="max-w-4xl">
      <Card title="New announcement">
        <form {...formProps} className="grid gap-5">
          <Field name="title" label="Title" error={errors.title}>
            {(props) => <input {...props} {...bind("title")} type="text" autoComplete="off" maxLength={150} />}
          </Field>
          <Field name="body" label="Announcement" error={errors.body}>
            {(props) => <textarea {...props} {...bind("body")} maxLength={2000} className={textAreaClass} />}
          </Field>
          <ErrorMessage>{message}</ErrorMessage>
          <div><Button type="submit" busy={busy} busyText="Publishing...">Publish</Button></div>
        </form>
      </Card>
      <Card title="Published">
        <ErrorMessage className="mb-4">{remove.message}</ErrorMessage>
        {waiting}
        {data && (
          <AnnouncementList
            data={data}
            actions={(item) => (
              <ConfirmButton danger busy={remove.busy} question="Delete this for everyone?" onConfirm={() => deleteItem(item)}>
                Delete
              </ConfirmButton>
            )}
          />
        )}
      </Card>
    </Content>
  );
}
