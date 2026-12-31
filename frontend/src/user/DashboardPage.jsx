import { AnnouncementList, useAnnouncements } from "../Announcements";
import { useUser } from "../AreaLayout";
import { Badge, ButtonLink, Card, Content, TextLink } from "../ui";
import { useLoad } from "../useLoad";

export default function DashboardPage() {
  const { user } = useUser();
  const announcements = useAnnouncements();
  const requests = useLoad("requests");

  return (
    <Content title={`Welcome, ${user.full_name}`} intro={`${user.department} department`} width="max-w-4xl">
      <Card title="Announcements">
        {announcements.waiting}
        {announcements.data && <AnnouncementList data={announcements.data} />}
      </Card>
      <Card title="My latest requests">
        {requests.waiting}
        {requests.data && (
          <>
            {requests.data.total === 0 && <p className="text-slate-600">You have not sent any requests yet.</p>}
            <ul className="divide-y divide-slate-200">
              {requests.data.items.slice(0, 3).map((request) => (
                <li key={request.id} className="flex items-center justify-between gap-4 py-3">
                  <span className="min-w-0 truncate">{request.subject}</span>
                  <Badge>{request.status}</Badge>
                </li>
              ))}
            </ul>
            <div className="mt-5 flex flex-wrap items-center gap-6">
              <ButtonLink to="/requests">Send a request</ButtonLink>
              {requests.data.total > 0 && <TextLink to="/requests">See all my requests</TextLink>}
            </div>
          </>
        )}
      </Card>
    </Content>
  );
}
