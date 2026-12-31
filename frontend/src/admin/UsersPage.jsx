import { useSearchParams } from "react-router";
import { controlClass } from "../Field";
import { ActionsCell, Badge, Button, Card, Content, Pager, SmallLink, Table, TextLink, formatDate, pageFrom } from "../ui";
import { useLoad } from "../useLoad";

const COLUMNS = ["ID", "Full name", "Email", "Phone", "Department", "Role", "Status", "Registered", "Actions"];

export default function UsersPage() {
  const [params, setParams] = useSearchParams();
  const search = params.get("search") || "";
  const page = pageFrom(params);
  const { data, waiting } = useLoad(`admin/registrations?${new URLSearchParams({ search, page })}`);

  function submit(event) {
    event.preventDefault();
    const value = new FormData(event.currentTarget).get("search").trim();
    setParams(value ? { search: value } : {});
  }

  return (
    <Content title="Users" intro="Everyone who has registered, newest first.">
      <Card>
        <form onSubmit={submit} role="search" className="mb-6 flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex flex-1 flex-col gap-1.5">
            <label htmlFor="search" className="font-semibold text-slate-700">Search</label>
            <input
              key={search}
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
            {search ? `Nobody matches "${search}". ` : "There is nobody on this page. "}
            <TextLink to="/superadmin/users">Show all</TextLink>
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
                <td className="px-4 py-3"><Badge>{person.is_admin ? "Super admin" : "End user"}</Badge></td>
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
        {data && <Pager data={data} linkTo={(number) => `?${new URLSearchParams({ ...(search && { search }), page: number })}`} />}
      </Card>
    </Content>
  );
}
