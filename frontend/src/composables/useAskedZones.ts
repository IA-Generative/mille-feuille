import { ref } from "vue";

import { apiFetch } from "@/utils/api";

// Où les entités à zones ont été demandées, page par page, à la dernière extraction. Un complément de la liseuse : s'il
// manque, la page s'affiche sans.

export interface AskedZone {
  pageId: string;
  name: string;
  /** Recalée sur la page reconnue ; sinon telle que tracée sur l'exemple. */
  carried: boolean;
  boxes: { xMin: number; yMin: number; xMax: number; yMax: number }[];
}

export function useAskedZones(dossierId: string) {
  const zones = ref<AskedZone[]>([]);

  async function load() {
    try {
      const data = await apiFetch<any[]>(`/api/dossiers/${dossierId}/asked-zones`);
      zones.value = data.map((z) => ({
        pageId: z.page_id,
        name: z.definition_name,
        carried: z.carried,
        boxes: z.rects.map((r: any) => ({ xMin: r.x0, yMin: r.y0, xMax: r.x1, yMax: r.y1 })),
      }));
    } catch {
      zones.value = [];
    }
  }

  return { zones, load };
}
