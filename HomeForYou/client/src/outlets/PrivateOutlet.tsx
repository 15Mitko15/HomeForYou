import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useCurrentUser } from "../contexts/CurrentUser";

function NavigateToLogin() {
  const location = useLocation();

  return (
    <Navigate to="/login" state={{ location: location.pathname }} replace />
  );
}

export function PrivateOutlet() {
  const user = useCurrentUser();

  return user ? <Outlet /> : <NavigateToLogin />;
}
