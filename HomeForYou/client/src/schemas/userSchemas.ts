export interface LogUser {
  email: string;
  password: string;
}

export interface RegisterUser extends LogUser {
  username: string;
}
