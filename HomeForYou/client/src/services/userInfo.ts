import { jwtDecode } from "jwt-decode";
import { LocalStorageServer } from "./localStorage";
import { config } from "../config";
import { AuthError } from "../errors";
import { User } from "../types/user";

type AuthHandler = (user: Omit<User, "password" | "email"> | null) => void;

interface TokenPayload {
  sub: string;
  username: string;
  exp?: number;
}

export const LOCAL_STORAGE_USER = config.storage.user;

class UserInfoService {
  private handler: AuthHandler | null = null;
  private storage: LocalStorageServer<string>;

  constructor() {
    this.storage = new LocalStorageServer(LOCAL_STORAGE_USER);
  }

  setHandler(handler: AuthHandler | null) {
    this.handler = handler;
  }

  save(token: string) {
    const user = this.getUserFromToken(token);

    this.handler?.(user);

    this.storage.set(token);
  }

  clear() {
    this.handler?.(null);

    this.storage.clear();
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

  private getUserFromToken(token: string): Omit<User, "password" | "email"> {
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
