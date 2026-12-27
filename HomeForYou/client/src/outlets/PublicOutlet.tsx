import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useCurrentUser } from "../contexts/CurrentUser";

export function PublicOutlet() {
  const user = useCurrentUser();
  const location = useLocation();

  if (user) {
    return <Navigate to={location.state?.location ?? "/"} replace />;
  }

  return <Outlet />;
}
