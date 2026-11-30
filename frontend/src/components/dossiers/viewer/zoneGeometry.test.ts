import { describe, expect, it } from "vitest";

import { fromPoints, nudge } from "./zoneGeometry";

const rect = { xMin: 0.1, yMin: 0.2, xMax: 0.4, yMax: 0.3 };

describe("géométrie d'une zone", () => {
  it("accepte un tracé dans n'importe quel sens, borné à la page", () => {
    expect(fromPoints(0.4, 0.3, 0.1, 0.2)).toEqual(rect);
    expect(fromPoints(-0.5, 0.2, 1.5, 0.3)).toEqual({ xMin: 0, yMin: 0.2, xMax: 1, yMax: 0.3 });
    expect(fromPoints(0.1, 0.2, 0.101, 0.3)).toBeNull(); // un simple clic n'est pas une zone
  });

  it("déplace et redimensionne au clavier sans sortir de la page", () => {
    expect(nudge(rect, "ArrowRight", false)).toEqual({ ...rect, xMin: 0.105, xMax: 0.405 });
    expect(nudge(rect, "ArrowDown", true)).toEqual({ ...rect, yMax: 0.305 });
    expect(nudge({ ...rect, xMin: 0, xMax: 0.3 }, "ArrowLeft", false)).toEqual({ ...rect, xMin: 0, xMax: 0.3 });
    expect(nudge(rect, "a", false)).toBe(rect);
  });
});
