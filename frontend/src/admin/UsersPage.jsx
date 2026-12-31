import { Link, useSearchParams } from "react-router";
import { controlClass } from "../Field";
import { ActionsCell, Badge, Button, Card, Content, Pager, SmallLink, Table, TextLink, formatDate, pageFrom } from "../ui";
import { useLoad } from "../useLoad";

const ROLES = [["user", "End users"], ["admin", "Super admins"]];
const COLUMNS = ["ID", "Full name", "Email", "Phone", "Department", "Status", "Registered", "Actions"];

export default function UsersPage() {
  const [params, setParams] = useSearchParams();
  const search = params.get("search") || "";
  const role = params.get("role") === "admin" ? "admin" : "user";
  const page = pageFrom(params);
  const { data, waiting } = useLoad(`admin/registrations?${new URLSearchParams({ role, search, page })}`);

  function submit(event) {
    event.preventDefault();
    const value = new FormData(event.currentTarget).get("search").trim();
    setParams({ role, ...(value && { search: value }) });
  }

  return (
    <Content title="Users" intro="Everyone who has registered, newest first.">
      <Card>
        <nav aria-label="Kind of account" className="mb-6 flex gap-2">
          {ROLES.map(([value, label]) => (
            <Link
              key={value}
              to={`?role=${value}`}
              aria-current={role === value ? "page" : undefined}
              className={`rounded-lg px-4 py-2 font-semibold focus-visible:outline-2 focus-visible:outline-blue-600 ${role === value ? "bg-blue-700 text-white" : "bg-slate-100 text-slate-700 hover:bg-slate-200"}`}
            >
              {label}
            </Link>
          ))}
        </nav>
        <form onSubmit={submit} role="search" className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex flex-1 flex-col gap-1.5">
            <label htmlFor="search" className="font-semibold text-slate-700">Search</label>
            <input
              key={`${role} ${search}`}
              id="search"
              name="search"
              type="search"
              defaultValue={search}
              maxLength={150}
              placeholder="Name, email, phone or department"
              className={controlClass}
            />
          </div>
          <Button type="submit">Search</Button>
        </form>
        {waiting}
        {data && data.items.length === 0 && (
          <p className="py-4 text-slate-600">
            {search ? `Nobody matches "${search}". ` : "There is nobody here yet. "}
            <TextLink to={`?role=${role}`}>Show all</TextLink>
          </p>
        )}
        {data && data.items.length > 0 && (
          <Table label="Users table" columns={COLUMNS}>
            {data.items.map((person) => (
              <tr key={person.id}>
                <td className="px-4 py-3 text-slate-600">{person.id}</td>
                <td className="max-w-56 truncate px-4 py-3 font-semibold" title={person.full_name}>{person.full_name}</td>
                <td className="max-w-64 truncate px-4 py-3" title={person.email}>{person.email}</td>
                <td className="px-4 py-3">{person.phone}</td>
                <td className="px-4 py-3">{person.department}</td>
                <td className="px-4 py-3"><Badge>{person.is_active ? "Active" : "Blocked"}</Badge></td>
                <td className="px-4 py-3">{formatDate(person.created_at)}</td>
                <ActionsCell>
                  <SmallLink to={`/superadmin/users/${person.id}`} aria-label={`View ${person.full_name}`}>View</SmallLink>
                  <SmallLink to={`/superadmin/users/${person.id}/edit`} aria-label={`Edit ${person.full_name}`}>Edit</SmallLink>
                </ActionsCell>
              </tr>
            ))}
          </Table>
        )}
        {data && <Pager data={data} linkTo={(number) => `?${new URLSearchParams({ role, ...(search && { search }), page: number })}`} />}
      </Card>
    </Content>
  );
}
