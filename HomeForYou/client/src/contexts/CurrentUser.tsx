import {
  createContext,
  ReactNode,
  useContext,
  useEffect,
  useState,
} from "react";
import { userInfoService } from "../services/userInfo";
import { CurrentUser } from "../types/user";

const UserContext = createContext<CurrentUser | null | undefined>(undefined);

interface CurrentUserProviderProps {
  children: ReactNode;
}

export function useCurrentUser() {
  const user = useContext(UserContext);

  if (user === undefined) {
    throw new Error("useCurrentUser must be used within a CurrentUserProvider");
  }

  return user;
}

export function CurrentUserProvider({ children }: CurrentUserProviderProps) {
  const [user, setUser] = useState<CurrentUser | null>(
    () => userInfoService.initialUser
  );

  useEffect(() => {
    userInfoService.setHandler(setUser);

    return () => userInfoService.setHandler(null);
  }, []);

  return <UserContext.Provider value={user}>{children}</UserContext.Provider>;
}
