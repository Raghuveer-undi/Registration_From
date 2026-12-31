import { useSearchParams } from "react-router";
import { Card, Content, Pager, formatTime, pageFrom } from "../ui";
import { useLoad } from "../useLoad";

export default function ActivityPage() {
  const [params] = useSearchParams();
  const { data, waiting } = useLoad(`admin/activity?page=${pageFrom(params)}`);

  return (
    <Content title="Activity log" intro="Changes made by super admins, newest first." width="max-w-4xl">
      <Card>
        {waiting}
        {data && data.items.length === 0 && <p className="text-slate-600">Nothing has been changed yet.</p>}
        {data && data.items.length > 0 && (
          <ul className="divide-y divide-slate-200">
            {data.items.map((entry) => (
              <li key={entry.id} className="py-3 first:pt-0">
                <p className="break-words">{entry.action}</p>
                <p className="text-sm break-words text-slate-600">{entry.actor_email}, {formatTime(entry.created_at)}</p>
              </li>
            ))}
          </ul>
        )}
        {data && <Pager data={data} linkTo={(page) => `?page=${page}`} />}
      </Card>
    </Content>
  );
}
