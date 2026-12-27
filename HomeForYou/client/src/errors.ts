export class HTTPError extends Error {}
export class AuthError extends HTTPError {}
export class NotFoundError extends HTTPError {}
export class ConflictError extends HTTPError {}
export class ServerError extends Error {}
