import { jwtDecode } from "jwt-decode";
import { LocalStorageServer } from "./localStorage";
import { config } from "../config";
import { AuthError } from "../errors";
import { CurrentUser } from "../types/user";

type AuthHandler = (user: CurrentUser | null) => void;

interface TokenPayload {
  sub: string;
  username: string;
  exp?: number;
}

class UserInfoService {
  private handler: AuthHandler | null = null;
  private storage = new LocalStorageServer<string>(config.storage.user);

  setHandler(handler: AuthHandler | null) {
    this.handler = handler;
  }

  save(token: string) {
    const user = this.getUserFromToken(token);

    this.storage.set(token);
    this.handler?.(user);
  }

  clear() {
    this.storage.clear();
    this.handler?.(null);
  }

  get initialUser() {
    const token = this.storage.get();

    if (!token) {
      return null;
    }

    try {
      if (!this.isExpired(token)) {
        return this.getUserFromToken(token);
      }
    } catch {
      // The stored token is unreadable, so treat the user as logged out.
    }

    this.storage.clear();
    return null;
  }

  get authToken() {
    return this.storage.get();
  }

  private getUserFromToken(token: string): CurrentUser {
    const { sub, username } = jwtDecode<TokenPayload>(token);
    const userId = Number(sub);

    if (!Number.isInteger(userId) || userId <= 0 || !username) {
      throw new AuthError("The token does not identify a user");
    }

    return { userId, username };
  }

  private isExpired(token: string) {
    const { exp } = jwtDecode<TokenPayload>(token);

    return exp !== undefined && exp * 1000 <= Date.now();
  }
}

export const userInfoService = new UserInfoService();
