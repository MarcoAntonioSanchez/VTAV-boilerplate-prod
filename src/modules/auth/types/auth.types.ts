/**
 * Credentials sent to the BFF to start a session.
 */
export interface AuthCredentials {
  username: string;
  password: string;
}

/**
 * Authenticated user as exposed to the browser.
 *
 * NORA is the authority for users and roles; the BFF derives this
 * shape from the session. It never includes tokens.
 */
export interface AuthUser {
  displayName: string;
  role: string;
}

/**
 * Active session as seen by the browser.
 */
export interface AuthSession {
  user: AuthUser;
}
