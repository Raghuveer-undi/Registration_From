import { useSearchParams } from "react-router";
import { controlClass } from "../Field";
import { ActionsCell, Badge, Card, Content, Pager, SmallLink, Table, formatTime, pageFrom } from "../ui";
import { useLoad } from "../useLoad";

export const STATUSES = ["Open", "In progress", "Resolved"];

export default function RequestsPage() {
  const [params, setParams] = useSearchParams();
  const status = STATUSES.includes(params.get("status")) ? params.get("status") : "";
  const filter = status ? { status } : {};
  const { data, waiting } = useLoad(`admin/requests?${new URLSearchParams({ ...filter, page: pageFrom(params) })}`);

  return (
    <Content title="Requests" intro="Support requests from end users, newest first.">
      <Card>
        <div className="mb-6 flex max-w-60 flex-col gap-1.5">
          <label htmlFor="status" className="font-semibold text-slate-700">Status</label>
          <select
            id="status"
            value={status}
            onChange={(event) => setParams(event.target.value ? { status: event.target.value } : {})}
            className={controlClass}
          >
            <option value="">All</option>
            {STATUSES.map((name) => <option key={name}>{name}</option>)}
          </select>
        </div>
        {waiting}
        {data && data.items.length === 0 && <p className="py-4 text-slate-600">There are no requests here.</p>}
        {data && data.items.length > 0 && (
          <Table label="Requests table" columns={["ID", "Subject", "From", "Department", "Status", "Sent", "Actions"]}>
            {data.items.map((request) => (
              <tr key={request.id}>
                <td className="px-4 py-3 text-slate-600">{request.id}</td>
                <td className="max-w-72 truncate px-4 py-3 font-semibold" title={request.subject}>{request.subject}</td>
                <td className="max-w-48 truncate px-4 py-3" title={request.person.email}>{request.person.full_name}</td>
                <td className="px-4 py-3">{request.person.department}</td>
                <td className="px-4 py-3"><Badge>{request.status}</Badge></td>
                <td className="px-4 py-3">{formatTime(request.created_at)}</td>
                <ActionsCell>
                  <SmallLink to={`/superadmin/requests/${request.id}`} aria-label={`Open request ${request.id}`}>Open</SmallLink>
                </ActionsCell>
              </tr>
            ))}
          </Table>
        )}
        {data && <Pager data={data} linkTo={(page) => `?${new URLSearchParams({ ...filter, page })}`} />}
      </Card>
    </Content>
  );
}
