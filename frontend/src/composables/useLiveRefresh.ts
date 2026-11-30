import { onScopeDispose, watch } from "vue";

export const LIVE_REFRESH_MS = 4_000;

/**
 * Relit des données tant qu'un traitement tourne (`running`), puis une dernière fois à sa fin. `paused` suspend les
 * relectures (une saisie en cours ne doit pas changer sous les doigts) ; la dernière attend la reprise.
 */
export function useLiveRefresh(running: () => boolean, refresh: () => Promise<unknown>, paused: () => boolean = () => false) {
  let timer: ReturnType<typeof setInterval> | undefined;
  let busy = false;

  function stop() {
    clearInterval(timer);
    timer = undefined;
  }

  async function tick() {
    if (busy || paused()) return;
    const last = !running();
    busy = true;
    try {
      await refresh();
    } catch {
      // Une relecture ratée laisse l'affichage en place ; la suivante rattrape.
    } finally {
      busy = false;
    }
    if (last && !running()) stop();
  }

  watch(
    running,
    (now) => {
      if (now && !timer) timer = setInterval(() => void tick(), LIVE_REFRESH_MS);
    },
    { immediate: true },
  );
  onScopeDispose(stop);
}
