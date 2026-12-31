import { Link } from "react-router";
import { Card, Content } from "../ui";
import { useLoad } from "../useLoad";

const TILES = [
  ["End users", "end_users", "/superadmin/users"],
  ["New in the last 7 days", "new_this_week", "/superadmin/users"],
  ["Open requests", "open_requests", "/superadmin/requests?status=Open"],
  ["Requests in progress", "requests_in_progress", "/superadmin/requests?status=In+progress"],
  ["Blocked accounts", "blocked", "/superadmin/users"],
  ["Super admins", "super_admins", "/superadmin/users?role=admin"]
];

export default function DashboardPage() {
  const { data, waiting } = useLoad("admin/summary");
  const most = Math.max(1, ...(data?.departments.map((entry) => entry.people) ?? []));

  return (
    <Content title="Dashboard" intro="An overview of accounts and requests.">
      {waiting}
      {data && (
        <>
          <ul className="grid grid-cols-2 gap-4 xl:grid-cols-3">
            {TILES.map(([label, key, to]) => (
              <li key={key}>
                <Link
                  to={to}
                  className="flex h-full flex-col justify-between rounded-xl border border-slate-200 bg-white p-5 transition-colors hover:border-blue-600 focus-visible:outline-2 focus-visible:outline-blue-600"
                >
                  <span className="text-slate-600">{label}</span>
                  <span className="mt-2 text-3xl font-bold">{data[key]}</span>
                </Link>
              </li>
            ))}
          </ul>
          <Card title="People by department">
            <ul className="grid gap-3">
              {data.departments.map(({ department, people }) => (
                <li key={department} className="grid grid-cols-[7rem_1fr_2.5rem] items-center gap-3">
                  <span>{department}</span>
                  <span aria-hidden="true" className="h-3 rounded-full bg-slate-100">
                    <span className="block h-3 rounded-full bg-blue-700" style={{ width: `${(people / most) * 100}%` }} />
                  </span>
                  <span className="text-right font-semibold">{people}</span>
                </li>
              ))}
            </ul>
          </Card>
        </>
      )}
    </Content>
  );
}
