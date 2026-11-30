import type { Rect } from "@/composables/useViewerValidation";

// La géométrie d'une zone tracée sur une page, en fractions de la page (0 à 1).

const MIN = 0.01;
const clamp = (value: number, low = 0, high = 1) => Math.min(high, Math.max(low, value));
const round = (value: number) => Math.round(value * 10000) / 10000;

/** Le rectangle entre deux points tracés, dans quelque sens que ce soit ; `null` s'il est trop petit pour être voulu. */
export function fromPoints(ax: number, ay: number, bx: number, by: number): Rect | null {
  const rect = {
    xMin: round(clamp(Math.min(ax, bx))),
    yMin: round(clamp(Math.min(ay, by))),
    xMax: round(clamp(Math.max(ax, bx))),
    yMax: round(clamp(Math.max(ay, by))),
  };
  return rect.xMax - rect.xMin >= MIN && rect.yMax - rect.yMin >= MIN ? rect : null;
}

/** Flèches : déplacer ; avec Maj : redimensionner (bord droit et bas). La zone reste dans la page. */
export function nudge(rect: Rect, key: string, resize: boolean, step = 0.005): Rect {
  const dx = key === "ArrowLeft" ? -step : key === "ArrowRight" ? step : 0;
  const dy = key === "ArrowUp" ? -step : key === "ArrowDown" ? step : 0;
  if (!dx && !dy) return rect;
  if (resize) {
    return { ...rect, xMax: round(clamp(rect.xMax + dx, rect.xMin + MIN)), yMax: round(clamp(rect.yMax + dy, rect.yMin + MIN)) };
  }
  const x = clamp(dx, -rect.xMin, 1 - rect.xMax);
  const y = clamp(dy, -rect.yMin, 1 - rect.yMax);
  return { xMin: round(rect.xMin + x), yMin: round(rect.yMin + y), xMax: round(rect.xMax + x), yMax: round(rect.yMax + y) };
}
