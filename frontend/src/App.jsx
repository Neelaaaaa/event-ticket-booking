
import { Navigate, Route, Routes } from "react-router-dom";
import Navbar from "./components/Navbar";
import ProtectedRoute from "./components/ProtectedRoute";
import { useAuth } from "./context/AuthContext";
import AdminPage from "./pages/AdminPage";
import AuthPage from "./pages/AuthPage";
import EventsPage from "./pages/EventsPage";
import MyBookingsPage from "./pages/MyBookingsPage";

export default function App() {
  const { isLoggedIn } = useAuth();

  return (
    <div className="min-h-screen bg-ink text-paper">
      {isLoggedIn && <Navbar />}
      <main className="mx-auto max-w-6xl px-4 py-8 sm:py-12">
        <Routes>
          <Route path="/" element={<Navigate to={isLoggedIn ? "/events" : "/login"} replace />} />
          <Route
            path="/login"
            element={isLoggedIn ? <Navigate to="/events" replace /> : <AuthPage key="login" mode="login" />}
          />
          <Route
            path="/register"
            element={isLoggedIn ? <Navigate to="/events" replace /> : <AuthPage key="register" mode="register" />}
          />
          <Route path="/events" element={<ProtectedRoute><EventsPage /></ProtectedRoute>} />
          <Route path="/my-bookings" element={<ProtectedRoute><MyBookingsPage /></ProtectedRoute>} />
          <Route path="/admin" element={<ProtectedRoute adminOnly><AdminPage /></ProtectedRoute>} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Routes>
      </main>
    </div>
  );
}
