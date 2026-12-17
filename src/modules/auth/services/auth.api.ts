import type { AuthCredentials, AuthSession } from "../types/auth.types";

// Browser-side client for the BFF auth endpoints. The browser never talks
// to NORA and never sees tokens: the session lives in an HttpOnly cookie.

const BASE_URL = "/api/auth";

const UNAVAILABLE_MESSAGE = "El servicio de autenticación no está disponible.";
const INVALID_CREDENTIALS_MESSAGE = "Credenciales inválidas.";
const TOO_MANY_ATTEMPTS_MESSAGE =
  "Demasiados intentos. Espera unos minutos e inténtalo de nuevo.";

/**
 * Error raised when an auth request cannot be completed.
 */
export class AuthError extends Error {
  constructor(
    message: string,
    readonly status: number | null,
  ) {
    super(message);
    this.name = "AuthError";
  }
}

async function request(
  path: string,
  init: RequestInit = {},
): Promise<Response> {
  try {
    return await fetch(`${BASE_URL}${path}`, {
      ...init,
      credentials: "same-origin",
      headers: { Accept: "application/json", ...init.headers },
    });
  } catch {
    // Network failure or server unreachable.
    throw new AuthError(UNAVAILABLE_MESSAGE, null);
  }
}

async function readSession(response: Response): Promise<AuthSession> {
  try {
    const body = (await response.json()) as Partial<AuthSession>;

    if (body.user && typeof body.user.displayName === "string") {
      return { user: body.user };
    }
  } catch {
    // Non-JSON body: handled as an unavailable service below.
  }

  throw new AuthError(UNAVAILABLE_MESSAGE, response.status);
}

/**
 * Starts a session with the given credentials.
 */
export async function login(
  credentials: AuthCredentials,
): Promise<AuthSession> {
  const response = await request("/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(credentials),
  });

  if (response.status === 401) {
    throw new AuthError(INVALID_CREDENTIALS_MESSAGE, 401);
  }

  if (response.status === 429) {
    throw new AuthError(TOO_MANY_ATTEMPTS_MESSAGE, 429);
  }

  if (!response.ok) {
    throw new AuthError(UNAVAILABLE_MESSAGE, response.status);
  }

  return readSession(response);
}

/**
 * Returns the current session, or null when there is none.
 */
export async function getSession(): Promise<AuthSession | null> {
  const response = await request("/session");

  if (response.status === 401) {
    return null;
  }

  if (!response.ok) {
    throw new AuthError(UNAVAILABLE_MESSAGE, response.status);
  }

  return readSession(response);
}

/**
 * Ends the current session.
 */
export async function logout(): Promise<void> {
  const response = await request("/logout", {
    method: "POST",
    // The BFF accepts only JSON writes.
    headers: { "Content-Type": "application/json" },
  });

  if (!response.ok) {
    throw new AuthError(UNAVAILABLE_MESSAGE, response.status);
  }
}
