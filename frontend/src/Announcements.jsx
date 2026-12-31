import { useSearchParams } from "react-router";
import { Pager, formatTime, pageFrom } from "./ui";
import { useLoad } from "./useLoad";

export function useAnnouncements() {
  const [params] = useSearchParams();
  return useLoad(`announcements?page=${pageFrom(params)}`);
}

// actions receives an announcement and returns buttons for it.
export function AnnouncementList({ data, actions }) {
  if (data.total === 0) {
    return <p className="text-slate-600">There are no announcements yet.</p>;
  }
  return (
    <>
      <ul className="divide-y divide-slate-200">
        {data.items.map((item) => (
          <li key={item.id} className="py-4 first:pt-0">
            <h3 className="font-bold break-words">{item.title}</h3>
            <p className="text-sm text-slate-600">{formatTime(item.created_at)}</p>
            <p className="mt-2 break-words whitespace-pre-wrap">{item.body}</p>
            {actions && <div className="mt-3">{actions(item)}</div>}
          </li>
        ))}
      </ul>
      {(data.total > data.page_size || data.page > 1) && <Pager data={data} linkTo={(page) => `?page=${page}`} />}
    </>
  );
}
