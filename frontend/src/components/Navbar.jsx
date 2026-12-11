
import { Link, NavLink, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const linkClass = ({ isActive }) =>
  `rounded-full px-3 py-1.5 text-sm font-medium transition ${
    isActive ? "bg-gold text-white" : "text-gold-light hover:text-paper"
  }`;

export default function Navbar() {
  const { user, isAdmin, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <header className="sticky top-0 z-40 border-b border-ink-border bg-ink/90 backdrop-blur">
      <nav className="mx-auto flex max-w-6xl flex-wrap items-center justify-between gap-3 px-4 py-3">
        <Link to="/events" className="font-display text-xl font-bold tracking-wide text-paper">
          Event<span className="text-gold">Hub</span>
        </Link>

        <div className="flex flex-wrap items-center gap-1">
          <NavLink to="/events" className={linkClass}>Events</NavLink>
          <NavLink to="/my-bookings" className={linkClass}>My bookings</NavLink>
          {isAdmin && <NavLink to="/admin" className={linkClass}>Admin</NavLink>}
        </div>

        <div className="flex items-center gap-3">
          <span className="hidden text-xs text-stone-400 sm:inline">{user?.email}</span>
          <button type="button" onClick={handleLogout} className="text-sm font-semibold text-gold-light hover:text-paper">
            Log out
          </button>
        </div>
      </nav>
    </header>
  );
}
