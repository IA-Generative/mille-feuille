import { computed, reactive, ref } from "vue";

import type { ExtractionGroup } from "@/types/extractionGroup";
import type { CustomField } from "@/types/tracking";
import { examplesExist, seedExamples } from "@/composables/useLabelExamples";
import { apiFetch } from "@/utils/api";
import type {
  Agent,
  Analyse,
  AnalyseSummary,
  EntityDefinition,
  EntityZone,
  LabelDefinition,
  Version,
  StatusDraft,
  ThemeRef,
  DueSettings,
  WorkflowStatus,
} from "@/types/analyse";

function mapVersion<TApi, T>(v: { id: string; content: TApi; created_at: string }, mapContent: (c: TApi) => T): Version<T> {
  return { id: v.id, content: mapContent(v.content), createdAt: v.created_at };
}

const identity = <T,>(value: T) => value;

function mapLabel(api: { id: string; name: string; definition: string }): LabelDefinition {
  return { id: api.id, name: api.name, definition: api.definition };
}

function mapEntity(api: {
  id: string;
  name: string;
  definition: string;
  type: EntityDefinition["type"];
  nature?: EntityDefinition["nature"];
  label_ids?: string[];
  group?: string | null;
  identifies?: boolean;
  multiple?: boolean;
  zones?: { example_id: string | null; page_number?: number | null; x0: number; y0: number; x1: number; y1: number }[];
}): EntityDefinition {
  return {
    id: api.id,
    name: api.name,
    definition: api.definition,
    type: api.type,
    nature: api.nature ?? "entité",
    labelIds: api.label_ids ?? [],
    zones: mapZones(api.zones),
    // Le groupe est désigné par son nom ; `mapExtraction` le remplace par son identifiant.
    ...(api.group ? { groupName: api.group, identifies: !!api.identifies, multiple: !!api.multiple } : {}),
  };
}

function mapZones(zones: any[] | undefined): EntityZone[] {
  return (zones ?? []).map(({ example_id, page_number, x0, y0, x1, y1 }) => ({
    exampleId: example_id,
    pageNumber: page_number ?? null,
    x0,
    y0,
    x1,
    y1,
  }));
}

function mapGroups(extraction: any): { entities: EntityDefinition[]; groups: ExtractionGroup[] } {
  const groups: ExtractionGroup[] = (extraction.groups ?? []).map((group: any) => ({
    id: group.id,
    name: group.name,
    instructions: group.instructions ?? "",
    cardinality: group.cardinality,
    labelIds: group.label_ids ?? [],
    zones: mapZones(group.zones),
  }));
  const entities = extraction.entities.map(mapEntity).map((entity: EntityDefinition) =>
    entity.groupName ? { ...entity, groupId: groups.find((group) => group.name === entity.groupName)?.id ?? null } : entity,
  );
  return { entities, groups };
}

/** Un identifiant fabriqué par l'interface (`label-…`, `entity-…`) n'existe pas encore côté serveur : on ne l'envoie pas. */
const serverId = (id: string) => (/^[0-9a-f]{8}-[0-9a-f]{4}-/.test(id) ? id : undefined);

function mapStatus(api: any): WorkflowStatus {
  return {
    id: api.id,
    name: api.name,
    color: api.color,
    position: api.position,
    isInitial: api.is_initial,
    isFinal: api.is_final,
  };
}

function mapDueSettings(api: any): DueSettings {
  return {
    defaultDueDays: api.default_due_days ?? null,
    thresholds: {
      farColor: api.thresholds.far_color,
      steps: api.thresholds.steps.map((s: any) => ({ days: s.days, color: s.color })),
      overdueColor: api.thresholds.overdue_color,
    },
  };
}

function mapCustomField(api: any): CustomField {
  return {
    id: api.id,
    name: api.name,
    definition: api.definition ?? "",
    type: api.type,
    required: api.required,
    defaultValue: api.default_value ?? null,
    choices: api.choices ?? [],
    currency: api.currency ?? "EUR",
  };
}

function mapAgent(api: any): Agent {
  return {
    id: api.id,
    name: api.name,
    prompt: api.prompt,
    promptVersions: api.prompt_versions.map((v: any) => mapVersion(v, identity<string>)),
    tools: api.tools,
    toolsVersions: api.tools_versions.map((v: any) => mapVersion(v, identity<string[]>)),
    output: api.output,
    outputVersions: api.output_versions.map((v: any) => mapVersion(v, identity<boolean>)),
    model: api.model,
    modelVersions: api.model_versions.map((v: any) => mapVersion(v, identity<string | null>)),
  };
}

function mapAnalyse(api: any): Analyse {
  seedExamples(api.id, api.classification.labels);
  return {
    themeId: api.theme_id ?? null,
    themeVersions: (api.theme_versions ?? []).map((v: any) => mapVersion(v, identity<ThemeRef>)),
    id: api.id,
    name: api.name,
    description: api.description,
    createdBy: api.created_by ?? null,
    nameVersions: (api.name_versions ?? []).map((v: any) => mapVersion(v, identity<string>)),
    descriptionVersions: (api.description_versions ?? []).map((v: any) => mapVersion(v, identity<string>)),
    createdAt: api.created_at,
    version: api.version,
    classification: {
      prompt: api.classification.prompt,
      promptVersions: api.classification.prompt_versions.map((v: any) => mapVersion(v, identity<string>)),
      labels: api.classification.labels.map(mapLabel),
      labelsVersions: api.classification.labels_versions.map((v: any) =>
        mapVersion(v, (content: any[]) => content.map(mapLabel)),
      ),
    },
    extraction: {
      prompt: api.extraction.prompt,
      promptVersions: api.extraction.prompt_versions.map((v: any) => mapVersion(v, identity<string>)),
      ...mapGroups(api.extraction),
      entitiesVersions: api.extraction.entities_versions.map((v: any) =>
        mapVersion(v, (content: any[]) => content.map(mapEntity)),
      ),
    },
    statuses: (api.statuses ?? []).map(mapStatus),
    statusesVersions: (api.statuses_versions ?? []).map((v: any) =>
      mapVersion(v, (content: any[]) => content.map(mapStatus)),
    ),
    customFields: (api.custom_fields ?? []).map(mapCustomField),
    customFieldsVersions: (api.custom_fields_versions ?? []).map((v: any) =>
      mapVersion(v, (content: any[]) => content.map(mapCustomField)),
    ),
    dueSettings: mapDueSettings(api.due_settings),
    dueSettingsVersions: (api.due_settings_versions ?? []).map((v: any) => mapVersion(v, mapDueSettings)),
    agents: api.agents.map(mapAgent),
  };
}

function mapSummary(api: any): AnalyseSummary {
  return {
    themeId: api.theme_id ?? null,
    id: api.id,
    name: api.name,
    description: api.description,
    createdBy: api.created_by ?? null,
    createdAt: api.created_at,
    agentCount: api.agent_count,
    statuses: (api.statuses ?? []).map(mapStatus),
  };
}

// Store partagé par toute l'application : `summaries` contient la page
// actuellement chargée (pagination côté serveur, voir fetchList), `cache`
// les analyses complètes une fois ouvertes (GET /analyses/:id ou réponse
// d'une mutation).
const summaries = reactive<AnalyseSummary[]>([]);
const cache = reactive<Record<string, Analyse>>({});
const total = ref(0);
const pageCount = ref(1);
const currentPage = ref(1);
const pageSize = ref(20);

async function fetchList(page = currentPage.value, size = pageSize.value) {
  const data = await apiFetch<{ items: any[]; total: number; page: number; page_size: number; pages: number }>(
    `/api/analyses?page=${page}&page_size=${size}`,
  );
  summaries.splice(0, summaries.length, ...data.items.map(mapSummary));
  total.value = data.total;
  pageCount.value = data.pages;
  currentPage.value = data.page;
  pageSize.value = data.page_size;
}

function replaceAgent(analyseId: string, agent: Agent) {
  const analyse = cache[analyseId];
  if (!analyse) return;
  const index = analyse.agents.findIndex((a) => a.id === agent.id);
  if (index === -1) analyse.agents.push(agent);
  else analyse.agents[index] = agent;
}

export function useAnalyses() {
  const list = computed(() => summaries);

  const getById = (id: string) => cache[id];

  const fetchAnalyse = async (id: string) => {
    const data = await apiFetch<any>(`/api/analyses/${id}`);
    cache[id] = mapAnalyse(data);
    return cache[id];
  };

  /** `groupIds` vide : le serveur associe les groupes de la personne. */
  const create = async (name: string, description: string, groupIds: string[] = []) => {
    const data = await apiFetch<any>("/api/analyses", {
      method: "POST",
      body: JSON.stringify({ name, description, ...(groupIds.length ? { group_ids: groupIds } : {}) }),
    });
    const analyse = mapAnalyse(data);
    cache[analyse.id] = analyse;
    await fetchList(1, pageSize.value);
    return analyse;
  };

  /** Une page d'analyses d'un thème (null : sans thème), sans toucher à la liste partagée. */
  const fetchPage = async (params: { page: number; size: number; q: string; themeId: string | null }) => {
    const query = new URLSearchParams({ page: String(params.page), page_size: String(params.size) });
    if (params.q) query.set("q", params.q);
    if (params.themeId) query.set("theme_id", params.themeId);
    else query.set("unthemed", "true");
    const data = await apiFetch<{ items: any[]; pages: number }>(`/api/analyses?${query}`);
    return { items: data.items.map(mapSummary), pages: data.pages };
  };

  const setTheme = async (analyseId: string, themeId: string | null) => {
    const body = JSON.stringify({ theme_id: themeId });
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/theme`, { method: "PUT", body });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreThemeAssignment = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/theme/restore/${versionId}`, { method: "POST" });
    cache[analyseId] = mapAnalyse(data);
  };

  // --- Nom, description, suppression (le créateur et les administrateurs) ---

  const updateIdentity = async (analyseId: string, name: string, description: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}`, {
      method: "PUT",
      body: JSON.stringify({ name, description }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreNameVersion = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/name/restore/${versionId}`, { method: "POST" });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreDescriptionVersion = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/description/restore/${versionId}`, { method: "POST" });
    cache[analyseId] = mapAnalyse(data);
  };

  /**
   * Lève ApiError (409) tant que l'analyse a des dossiers : le message dit pourquoi. L'analyse reste en cache jusqu'à
   * `forget` : la page qui l'affiche ne doit pas disparaître avant d'avoir navigué ailleurs.
   */
  const remove = async (analyseId: string) => {
    await apiFetch<void>(`/api/analyses/${analyseId}`, { method: "DELETE" });
    await fetchList(1, pageSize.value);
  };

  const forget = (analyseId: string) => {
    delete cache[analyseId];
  };

  // --- Classification ---

  const updateClassificationPrompt = async (analyseId: string, prompt: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/classification/prompt`, {
      method: "PUT",
      body: JSON.stringify({ prompt }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreClassificationPromptVersion = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/classification/prompt/restore/${versionId}`, {
      method: "POST",
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const updateClassificationLabels = async (analyseId: string, labels: LabelDefinition[]) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/classification/labels`, {
      method: "PUT",
      body: JSON.stringify({ labels: labels.map(({ id, name, definition }) => ({ id: serverId(id), name, definition })) }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreClassificationLabelsVersion = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/classification/labels/restore/${versionId}`, {
      method: "POST",
    });
    cache[analyseId] = mapAnalyse(data);
  };

  // --- Extraction ---

  const updateExtractionPrompt = async (analyseId: string, prompt: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/extraction/prompt`, {
      method: "PUT",
      body: JSON.stringify({ prompt }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreExtractionPromptVersion = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/extraction/prompt/restore/${versionId}`, {
      method: "POST",
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const updateExtractionEntities = async (analyseId: string, entities: EntityDefinition[], groups: ExtractionGroup[] = []) => {
    const where = (labelIds: string[], zones: EntityZone[]) => ({
      label_ids: labelIds.filter((labelId) => serverId(labelId)),
      // Une zone tracée sur un exemple retiré depuis garde son rectangle, sans exemple.
      zones: zones.map(({ exampleId, pageNumber, x0, y0, x1, y1 }) => ({
        example_id: exampleId && examplesExist(exampleId) ? exampleId : null,
        page_number: exampleId && examplesExist(exampleId) ? pageNumber : null,
        x0,
        y0,
        x1,
        y1,
      })),
    });
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/extraction/entities`, {
      method: "PUT",
      body: JSON.stringify({
        entities: entities.map(({ id, name, definition, type, nature, labelIds, zones, groupId, identifies, multiple }) => ({
          id: serverId(id),
          name,
          definition,
          type,
          nature,
          ...where(labelIds, zones),
          group: groups.find((group) => group.id === groupId)?.name.trim() ?? null,
          identifies: !!identifies,
          multiple: !!multiple,
        })),
        groups: groups.map(({ id, name, instructions, cardinality, labelIds, zones }) => ({
          id: serverId(id),
          name: name.trim(),
          instructions,
          cardinality,
          ...where(labelIds, zones),
        })),
      }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreExtractionEntitiesVersion = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/extraction/entities/restore/${versionId}`, {
      method: "POST",
    });
    cache[analyseId] = mapAnalyse(data);
  };

  // --- Statuts de dossier (issue #168) ---

  /**
   * Remplace la liste des statuts. Un statut qui a un `id` est conservé (les dossiers y font référence) ;
   * sans `id`, il est créé. `replacements` : pour chaque statut supprimé encore utilisé, le statut qui reprend
   * ses dossiers. Sans remplaçant, le serveur répond 409 (ApiError, `detail.statuses` liste les statuts
   * concernés et leur nombre de dossiers).
   */
  const updateStatuses = async (
    analyseId: string,
    statuses: StatusDraft[],
    replacements: Record<string, string> = {},
  ) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/statuses`, {
      method: "PUT",
      body: JSON.stringify({
        statuses: statuses.map(({ id, name, color, isInitial, isFinal }) => ({
          id: id ?? undefined,
          name,
          color,
          is_initial: isInitial,
          is_final: isFinal,
        })),
        replacements,
      }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreStatusesVersion = async (
    analyseId: string,
    versionId: string,
    replacements: Record<string, string> = {},
  ) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/statuses/restore/${versionId}`, {
      method: "POST",
      body: JSON.stringify({ replacements }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  /** Enregistre la durée par défaut et les seuils de couleur de l'échéance ; l'ancien état entre dans l'historique. */
  const updateDueSettings = async (analyseId: string, settings: DueSettings) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/due-settings`, {
      method: "PUT",
      body: JSON.stringify({
        default_due_days: settings.defaultDueDays,
        thresholds: {
          far_color: settings.thresholds.farColor,
          steps: settings.thresholds.steps,
          overdue_color: settings.thresholds.overdueColor,
        },
      }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  /**
   * Remplace les colonnes personnalisées du suivi (administrateurs). Un champ sans `id` est nouveau ; un champ supprimé
   * garde ses valeurs sauf `purgeRemoved` ; un champ dont le type change perd ses valeurs.
   */
  const updateCustomFields = async (analyseId: string, fields: CustomField[], purgeRemoved: boolean, newIds: Set<string>) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/custom-fields`, {
      method: "PUT",
      body: JSON.stringify({
        fields: fields.map((f) => ({
          id: newIds.has(f.id) ? null : f.id,
          name: f.name,
          definition: f.definition,
          type: f.type,
          required: f.required,
          default_value: f.defaultValue,
          choices: f.choices,
          currency: f.currency,
        })),
        purge_removed: purgeRemoved,
      }),
    });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreCustomFieldsVersion = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/custom-fields/restore/${versionId}`, { method: "POST" });
    cache[analyseId] = mapAnalyse(data);
  };

  const restoreDueSettingsVersion = async (analyseId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/due-settings/restore/${versionId}`, { method: "POST" });
    cache[analyseId] = mapAnalyse(data);
  };

  // --- Agents (créés librement par l'utilisateur pour un but métier) ---

  const addAgent = async (
    analyseId: string,
    name: string,
    prompt: string,
    tools: string[] = [],
    output = true,
    model: string | null = null,
  ) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents`, {
      method: "POST",
      body: JSON.stringify({ name, prompt, tools, output, model }),
    });
    const agent = mapAgent(data);
    replaceAgent(analyseId, agent);
    const summary = summaries.find((s) => s.id === analyseId);
    if (summary) summary.agentCount += 1;
    return agent;
  };

  const updateAgentPrompt = async (analyseId: string, agentId: string, newPrompt: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents/${agentId}/prompt`, {
      method: "PUT",
      body: JSON.stringify({ prompt: newPrompt }),
    });
    replaceAgent(analyseId, mapAgent(data));
  };

  const restoreAgentPromptVersion = async (analyseId: string, agentId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents/${agentId}/prompt/restore/${versionId}`, {
      method: "POST",
    });
    replaceAgent(analyseId, mapAgent(data));
  };

  const updateAgentTools = async (analyseId: string, agentId: string, tools: string[]) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents/${agentId}/tools`, {
      method: "PUT",
      body: JSON.stringify({ tools }),
    });
    replaceAgent(analyseId, mapAgent(data));
  };

  const restoreAgentToolsVersion = async (analyseId: string, agentId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents/${agentId}/tools/restore/${versionId}`, {
      method: "POST",
    });
    replaceAgent(analyseId, mapAgent(data));
  };

  const updateAgentOutput = async (analyseId: string, agentId: string, output: boolean) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents/${agentId}/output`, {
      method: "PUT",
      body: JSON.stringify({ output }),
    });
    replaceAgent(analyseId, mapAgent(data));
  };

  const restoreAgentOutputVersion = async (analyseId: string, agentId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents/${agentId}/output/restore/${versionId}`, {
      method: "POST",
    });
    replaceAgent(analyseId, mapAgent(data));
  };

  const updateAgentModel = async (analyseId: string, agentId: string, model: string | null) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents/${agentId}/model`, {
      method: "PUT",
      body: JSON.stringify({ model }),
    });
    replaceAgent(analyseId, mapAgent(data));
  };

  const restoreAgentModelVersion = async (analyseId: string, agentId: string, versionId: string) => {
    const data = await apiFetch<any>(`/api/analyses/${analyseId}/agents/${agentId}/model/restore/${versionId}`, {
      method: "POST",
    });
    replaceAgent(analyseId, mapAgent(data));
  };

  return {
    list,
    total,
    pageCount,
    currentPage,
    pageSize,
    getById,
    fetchAnalyse,
    fetchList,
    create,
    updateIdentity,
    restoreNameVersion,
    restoreDescriptionVersion,
    fetchPage,
    setTheme,
    restoreThemeAssignment,
    remove,
    forget,
    updateClassificationPrompt,
    restoreClassificationPromptVersion,
    updateClassificationLabels,
    restoreClassificationLabelsVersion,
    updateExtractionPrompt,
    restoreExtractionPromptVersion,
    updateExtractionEntities,
    restoreExtractionEntitiesVersion,
    updateStatuses,
    restoreStatusesVersion,
    updateDueSettings,
    updateCustomFields,
    restoreCustomFieldsVersion,
    restoreDueSettingsVersion,
    addAgent,
    updateAgentPrompt,
    restoreAgentPromptVersion,
    updateAgentTools,
    restoreAgentToolsVersion,
    updateAgentOutput,
    restoreAgentOutputVersion,
    updateAgentModel,
    restoreAgentModelVersion,
  };
}
