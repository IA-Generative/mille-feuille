import { computed, ref } from "vue";

import type { LabelExample } from "@/types/analyse";
import { API_BASE_URL, ApiError, apiFetch, userMessage } from "@/utils/api";

// Documents d'exemple d'un label (PDF ou image), conservés côté serveur : `GET|POST /api/analyses/{id}/classification/
// labels/{label}/examples`, `DELETE …/{example}`, `GET …/{example}/file` et `GET …/{example}/pages/{n}` (la capture
// d'une page : un PDF est découpé à l'envoi). Ils servent à reconnaître le label (classification visuelle) et à tracer,
// page par page, les zones où chercher une entité (EntityLocation). Le serveur les renvoie avec l'analyse : `seedExamples`
// remplit ce magasin à chaque chargement, qui fait foi pour l'affichage.

export const MAX_EXAMPLES_PER_LABEL = 10;
export const MAX_EXAMPLE_SIZE = 10 * 1024 * 1024;
export const EXAMPLE_ACCEPT = "image/png,image/jpeg,image/webp,application/pdf";
const ACCEPTED = EXAMPLE_ACCEPT.split(",");

const examplesByLabel = ref<Record<string, LabelExample[]>>({});

export function formatSize(bytes: number): string {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} Ko`;
  return `${(bytes / (1024 * 1024)).toFixed(1).replace(".", ",")} Mo`;
}

const baseOf = (analyseId: string, labelId: string) => `/api/analyses/${analyseId}/classification/labels/${labelId}/examples`;

function mapExample(analyseId: string, labelId: string, api: any): LabelExample {
  return {
    id: api.id,
    name: api.name,
    kind: api.kind,
    size: api.size,
    // Un exemple déposé avant le découpage en pages n'a pas encore de nombre : une image en a une, un PDF aucune
    // tant que le serveur ne l'a pas découpé.
    pageCount: api.page_count ?? (api.kind === "image" ? 1 : 0),
    previewUrl: null,
    pagePreviews: [],
    fileUrl: `${baseOf(analyseId, labelId)}/${api.id}/file`,
  };
}

const pageUrl = (example: LabelExample, pageNumber: number) => example.fileUrl.replace(/\/file$/, `/pages/${pageNumber}`);

/** Les aperçus des pages : servis avec la session, on les charge donc nous-mêmes (URL d'objet). */
async function loadPreview(labelId: string, example: LabelExample) {
  if (example.pagePreviews.length > 0) return;
  const urls = await Promise.all(
    Array.from({ length: example.pageCount }, async (_, index) => {
      try {
        const response = await fetch(`${API_BASE_URL}${pageUrl(example, index + 1)}`, { credentials: "include" });
        return response.ok ? URL.createObjectURL(await response.blob()) : null;
      } catch {
        return null; // Pas d'aperçu : l'exemple reste utilisable.
      }
    }),
  );
  const target = examplesByLabel.value[labelId]?.find((candidate) => candidate.id === example.id);
  if (!target) {
    for (const url of urls) if (url) URL.revokeObjectURL(url);
    return;
  }
  target.pagePreviews = urls;
  target.previewUrl = urls[0] ?? null;
}

function revokePreviews(example: LabelExample | undefined) {
  for (const url of example?.pagePreviews ?? []) if (url) URL.revokeObjectURL(url);
}

/** Remplit le magasin avec les exemples que le serveur vient de renvoyer (à chaque chargement d'une analyse). */
export function seedExamples(analyseId: string, apiLabels: any[]) {
  const next: Record<string, LabelExample[]> = { ...examplesByLabel.value };
  for (const label of apiLabels) {
    const previous = examplesByLabel.value[label.id] ?? [];
    next[label.id] = (label.examples ?? []).map((api: any) => {
      const example = mapExample(analyseId, label.id, api);
      // Un aperçu déjà chargé est gardé : rien à retélécharger.
      const loaded = previous.find((p) => p.id === example.id);
      return loaded && loaded.pageCount === example.pageCount
        ? { ...example, previewUrl: loaded.previewUrl, pagePreviews: loaded.pagePreviews }
        : example;
    });
  }
  examplesByLabel.value = next;
  for (const label of apiLabels) for (const example of examplesByLabel.value[label.id]) void loadPreview(label.id, example);
}

/** Cet exemple existe-t-il encore (dans l'un des labels chargés) ? */
export function examplesExist(exampleId: string): boolean {
  return Object.values(examplesByLabel.value).some((list) => list.some((example) => example.id === exampleId));
}

export function useLabelExamples() {
  const examplesOf = (labelId: string) => computed(() => examplesByLabel.value[labelId] ?? []);

  const listOf = (labelId: string) => examplesByLabel.value[labelId] ?? [];

  const countOf = (labelId: string) => (examplesByLabel.value[labelId] ?? []).length;

  /** Envoie les fichiers au serveur ; renvoie les messages d'erreur (un fichier refusé n'en laisse entrer aucun). */
  async function addFiles(analyseId: string, labelId: string, files: File[]): Promise<string[]> {
    const errors: string[] = [];
    const current = examplesByLabel.value[labelId] ?? [];
    for (const file of files) {
      if (!ACCEPTED.includes(file.type)) errors.push(`« ${file.name} » : format non pris en charge (PDF, PNG, JPEG ou WebP).`);
      else if (file.size > MAX_EXAMPLE_SIZE) errors.push(`« ${file.name} » : plus de ${formatSize(MAX_EXAMPLE_SIZE)}.`);
    }
    if (current.length + files.length > MAX_EXAMPLES_PER_LABEL) errors.push(`${MAX_EXAMPLES_PER_LABEL} exemples maximum par label.`);
    if (errors.length > 0) return errors;

    const body = new FormData();
    for (const file of files) body.append("files", file);
    try {
      const created = await apiFetch<any[]>(baseOf(analyseId, labelId), { method: "POST", body });
      const added = created.map((api) => mapExample(analyseId, labelId, api));
      examplesByLabel.value = { ...examplesByLabel.value, [labelId]: [...current, ...added] };
      for (const example of added) void loadPreview(labelId, example);
      return [];
    } catch (error) {
      return [userMessage(error, "Les exemples n'ont pas pu être envoyés.")];
    }
  }

  async function removeExample(analyseId: string, labelId: string, exampleId: string): Promise<string | null> {
    const list = examplesByLabel.value[labelId] ?? [];
    const target = list.find((example) => example.id === exampleId);
    try {
      await apiFetch<void>(`${baseOf(analyseId, labelId)}/${exampleId}`, { method: "DELETE" });
    } catch (error) {
      if (!(error instanceof ApiError && error.status === 404)) return userMessage(error, "L'exemple n'a pas pu être retiré.");
    }
    revokePreviews(target);
    examplesByLabel.value = { ...examplesByLabel.value, [labelId]: list.filter((example) => example.id !== exampleId) };
    return null;
  }

  return { examplesOf, listOf, countOf, addFiles, removeExample };
}
