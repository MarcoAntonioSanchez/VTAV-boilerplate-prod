import { computed, onMounted, readonly, ref } from "vue";

import * as authApi from "../services/auth.api";
import type { AuthCredentials, AuthSession } from "../types/auth.types";

function toMessage(err: unknown, fallback: string): string {
  return err instanceof Error ? err.message : fallback;
}

/**
 * Session state and operations for the island that uses it.
 *
 * Each Vue island is an independent app, so this state is local to
 * the island. Route protection lives on the server (middleware).
 */
export function useSession() {
  const session = ref<AuthSession | null>(null);
  const isLoading = ref(false);
  const error = ref<string | null>(null);

  const isAuthenticated = computed(() => session.value !== null);
  const user = computed(() => session.value?.user ?? null);

  async function login(credentials: AuthCredentials): Promise<void> {
    isLoading.value = true;
    error.value = null;

    try {
      session.value = await authApi.login(credentials);
    } catch (err) {
      session.value = null;
      error.value = toMessage(err, "No fue posible iniciar sesión.");
    } finally {
      isLoading.value = false;
    }
  }

  async function logout(): Promise<void> {
    isLoading.value = true;
    error.value = null;

    try {
      await authApi.logout();
      session.value = null;
    } catch (err) {
      error.value = toMessage(err, "No fue posible cerrar la sesión.");
    } finally {
      isLoading.value = false;
    }
  }

  async function refresh(): Promise<void> {
    isLoading.value = true;

    try {
      session.value = await authApi.getSession();
    } catch {
      // Without a reachable session service, show the signed-out state.
      session.value = null;
    } finally {
      isLoading.value = false;
    }
  }

  onMounted(() => {
    void refresh();
  });

  return {
    session: readonly(session),
    user,
    isAuthenticated,
    isLoading: readonly(isLoading),
    error: readonly(error),
    login,
    logout,
    refresh,
  };
}
