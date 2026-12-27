import z from "zod";

export const registerUser = z.object({
  username: z.string(),
  email: z.email(),
  password: z.string(),
});

export type RegisterUser = z.infer<typeof registerUser>;

export const logUser = z.object({
  email: z.email(),
  password: z.string(),
});

export type LogUser = z.infer<typeof logUser>;
