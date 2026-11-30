import { afterEach, beforeEach, describe, expect, it, vi } from "vitest";
import { effectScope, nextTick, ref } from "vue";

import { LIVE_REFRESH_MS, useLiveRefresh } from "./useLiveRefresh";

describe("useLiveRefresh", () => {
  beforeEach(() => vi.useFakeTimers());
  afterEach(() => vi.useRealTimers());

  function setup() {
    const running = ref(false);
    const paused = ref(false);
    const refresh = vi.fn(async () => undefined);
    const scope = effectScope();
    scope.run(() => useLiveRefresh(() => running.value, refresh, () => paused.value));
    const wait = (ticks: number) => vi.advanceTimersByTimeAsync(ticks * LIVE_REFRESH_MS);
    return { running, paused, refresh, scope, wait };
  }

  it("ne relit rien sans traitement en cours", async () => {
    const { refresh, wait } = setup();
    await wait(3);
    expect(refresh).not.toHaveBeenCalled();
  });

  it("relit pendant le traitement, puis une dernière fois à sa fin", async () => {
    const { running, refresh, wait } = setup();
    running.value = true;
    await nextTick();
    await wait(2);
    expect(refresh).toHaveBeenCalledTimes(2);
    running.value = false;
    await wait(3);
    expect(refresh).toHaveBeenCalledTimes(3);
  });

  it("attend la fin d'une saisie, y compris pour la dernière relecture", async () => {
    const { running, paused, refresh, wait } = setup();
    running.value = true;
    paused.value = true;
    await nextTick();
    running.value = false;
    await wait(3);
    expect(refresh).not.toHaveBeenCalled();
    paused.value = false;
    await wait(3);
    expect(refresh).toHaveBeenCalledTimes(1);
  });

  it("s'arrête avec le composant", async () => {
    const { running, refresh, scope, wait } = setup();
    running.value = true;
    await nextTick();
    scope.stop();
    await wait(3);
    expect(refresh).not.toHaveBeenCalled();
  });
});
