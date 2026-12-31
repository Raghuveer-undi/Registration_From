import { useEffect } from "react";
import { Navigate, NavLink, Outlet, useLocation, useNavigate, useOutletContext } from "react-router";
import { ErrorMessage } from "./ui";
import { useAction } from "./useAction";
import { useLoad } from "./useLoad";

const AREAS = {
  admin: {
    name: "Super admin",
    bar: "bg-slate-900",
    active: "bg-slate-700",
    links: [
      ["/superadmin", "Dashboard"],
      ["/superadmin/users", "Users"],
      ["/superadmin/requests", "Requests"],
      ["/superadmin/announcements", "Announcements"],
      ["/superadmin/activity", "Activity log"],
      ["/superadmin/profile", "My profile"]
    ]
  },
  user: {
    name: "User portal",
    bar: "bg-blue-800",
    active: "bg-blue-950",
    links: [
      ["/", "Dashboard"],
      ["/requests", "My requests"],
      ["/profile", "My profile"]
    ]
  }
};

const itemClass =
  "block rounded-lg px-4 py-2.5 text-left font-semibold whitespace-nowrap text-white transition-colors "
  + "hover:bg-white/15 focus-visible:outline-2 focus-visible:outline-white";

// Navigation around every signed-in page. The API enforces access; this only
// sends people to the area that belongs to them.
export default function AreaLayout({ superadmin = false }) {
  const area = superadmin ? AREAS.admin : AREAS.user;
  const { data: user, waiting, reload } = useLoad("auth/me");
  const { run, busy, message } = useAction();
  const navigate = useNavigate();
  const { pathname } = useLocation();

  useEffect(() => {
    window.scrollTo(0, 0);
  }, [pathname]);

  if (!user) {
    return <div className="p-8">{waiting}</div>;
  }
  if (user.is_admin !== superadmin) {
    return <Navigate to={user.is_admin ? "/superadmin" : "/"} replace />;
  }

  async function logout() {
    if (await run("auth/logout", {})) {
      navigate("/login", { replace: true });
    }
  }

  return (
    <div className="min-h-screen bg-slate-100 text-slate-900 lg:flex">
      <header className={`${area.bar} text-white lg:sticky lg:top-0 lg:flex lg:h-screen lg:w-60 lg:shrink-0 lg:flex-col lg:p-4`}>
        <div className="px-4 pt-4 lg:pb-6">
          <p className="text-xl font-bold">{area.name}</p>
          <p className="truncate text-sm text-white/80" title={user.email}>{user.full_name}</p>
        </div>
        <nav aria-label="Main" className="flex gap-1 overflow-x-auto p-2 lg:flex-1 lg:flex-col lg:overflow-y-auto lg:p-0">
          {area.links.map(([to, label]) => (
            <NavLink
              key={to}
              to={to}
              end={to === "/" || to === "/superadmin"}
              className={({ isActive }) => `${itemClass} ${isActive ? area.active : ""}`}
            >
              {label}
            </NavLink>
          ))}
          <button type="button" onClick={logout} disabled={busy} className={`${itemClass} cursor-pointer lg:mt-auto`}>
            Log out
          </button>
        </nav>
      </header>
      <main className="min-w-0 flex-1 p-4 sm:p-8">
        <ErrorMessage className="mb-6">{message}</ErrorMessage>
        <Outlet context={{ user, reloadUser: reload }} />
      </main>
    </div>
  );
}

export function useUser() {
  return useOutletContext();
}
