import type { ExtractionGroup } from "@/types/extractionGroup";
import type { CustomField } from "@/types/tracking";
export type EntityType = "texte" | "date" | "nombre" | "booléen" | "identifiant";

/**
 * Quelle extraction traite la définition : « entité » (valeur littéralement présente dans le texte, extraite par
 * agent de recherche RAG) ou « sémantique » (valeur à comprendre ou à déduire, extraite par un LLM).
 */
export type EntityNature = "entité" | "sémantique";

/** Un instantané d'une valeur passée, horodaté, pour permettre une restauration. */
export interface Version<T> {
  id: string;
  content: T;
  createdAt: string;
}

export type PromptVersion = Version<string>;

export interface LabelDefinition {
  id: string;
  name: string;
  definition: string;
}

/** Document d'exemple d'un label (PDF ou image), conservé côté serveur. */
export interface LabelExample {
  id: string;
  name: string;
  kind: "image" | "pdf";
  size: number;
  /** Où le serveur sert le fichier (avec la session). */
  fileUrl: string;
  /** Nombre de pages : un PDF est découpé en une capture par page, une image est sa seule page. */
  pageCount: number;
  /** Aperçu de la première page (URL d'objet) chargé depuis le serveur. */
  previewUrl: string | null;
  /** Aperçu de chaque page (URL d'objet, `null` tant qu'il n'est pas chargé) : on y trace les zones. */
  pagePreviews: (string | null)[];
}

/** Un rectangle, en fractions (0 à 1) de la page. */
export interface ZoneRect {
  x0: number;
  y0: number;
  x1: number;
  y1: number;
}

/** Zone où chercher une entité, tracée sur une page d'un exemple d'un label (absent : valable pour toutes les pages
 * lues). Sur une page du dossier reconnue comme cette page d'exemple, la zone y est reportée. */
export interface EntityZone extends ZoneRect {
  exampleId: string | null;
  /** La page de l'exemple (un PDF en a plusieurs) ; `null` : la première. */
  pageNumber: number | null;
}

export interface EntityDefinition {
  id: string;
  name: string;
  definition: string;
  type: EntityType;
  nature: EntityNature;
  /** Labels dans lesquels chercher l'entité : seules les pages classées dans l'un d'eux sont lues (aucun : tout le dossier). */
  labelIds: string[];
  /** Zones où chercher (facultatif, aucune : la page entière). */
  zones: EntityZone[];
  /** Champ d'un groupe d'extraction : le groupe ; s'il identifie l'objet ; s'il y prend plusieurs valeurs. */
  groupId?: string | null;
  identifies?: boolean;
  multiple?: boolean;
  /** Nom du groupe tel que lu : sert à décrire une version de l'historique. */
  groupName?: string;
}

/**
 * Classification documentaire : une analyse simple (un prompt appliqué
 * systématiquement à tous les documents du dossier, pas un agent) qui
 * retourne un label parmi ceux définis ici, avec un score de confiance.
 * Un seul jeu de labels par analyse.
 */
export interface Classification {
  prompt: string;
  promptVersions: PromptVersion[];
  labels: LabelDefinition[];
  labelsVersions: Version<LabelDefinition[]>[];
}

/**
 * Extraction : entités nommées (agent RAG) et valeurs sémantiques (LLM), même principe que la classification,
 * un seul jeu d'entités à extraire par analyse.
 */
export interface Extraction {
  prompt: string;
  promptVersions: PromptVersion[];
  entities: EntityDefinition[];
  entitiesVersions: Version<EntityDefinition[]>[];
  groups: ExtractionGroup[];
}

/**
 * Un agent est créé librement par l'utilisateur pour un but métier propre
 * à l'analyse (contrôle de cohérence, rédaction, construction d'une
 * timeline...) : nom, prompt et outils, sans capacité prédéfinie.
 */
export interface Agent {
  id: string;
  name: string;
  prompt: string;
  promptVersions: PromptVersion[];
  /** Identifiants d'outils : un tool interne (`calculatrice`) ou un tool d'un serveur MCP (voir useTools). */
  tools: string[];
  toolsVersions: Version<string[]>[];
  /** Si vrai, le résultat de cet agent est présenté comme une sortie visible dans la page de résultat du dossier. */
  output: boolean;
  outputVersions: Version<boolean>[];
  /** Identifiant de modèle (voir GET /api/models) ; null = pas de préférence, le hub par défaut sera utilisé. */
  model: string | null;
  modelVersions: Version<string | null>[];
}

/**
 * Statut de dossier défini par une analyse (issue #168). Distinct du statut
 * d'exécution d'un dossier : c'est l'avancement du traitement (À instruire,
 * En instruction…). Un statut garde son identifiant quand on modifie la liste.
 */
export interface WorkflowStatus {
  id: string;
  name: string;
  /** Couleur d'affichage, au format #RRGGBB. */
  color: string;
  position: number;
  /** Statut reçu à la création du dossier (un seul par analyse). */
  isInitial: boolean;
  /** Le dossier est clos dans ce statut (il reçoit une date de clôture). */
  isFinal: boolean;
}

/** Statut en cours d'édition : `id` absent tant qu'il n'a pas été enregistré. */
export type StatusDraft = Omit<WorkflowStatus, "id" | "position"> & { id: string | null };

/** Échéance des dossiers d'une analyse (#172) : durée par défaut et couleurs selon le temps restant. */
export interface DueSettings {
  /** Durée par défaut en jours depuis la création ; null = pas d'échéance automatique. */
  defaultDueDays: number | null;
  thresholds: DueThresholds;
}

export interface DueThresholds {
  /** Couleur quand l'échéance est loin. */
  farColor: string;
  /** « N jours restants ou moins » prend la couleur du seuil ; du plus large au plus serré. */
  steps: { days: number; color: string }[];
  overdueColor: string;
}

/** Thème qu'avait une analyse ; le nom reste lisible si le thème a été supprimé depuis. */
export interface ThemeRef {
  theme_id: string | null;
  name: string | null;
}

export interface Analyse {
  themeId: string | null;
  themeVersions: Version<ThemeRef>[];
  id: string;
  name: string;
  description: string;
  /** Qui a créé l'analyse (sub Keycloak) ; null si inconnu. Seuls lui et les admins peuvent la modifier/supprimer. */
  createdBy: string | null;
  /** Anciens noms et anciennes descriptions (historique restaurable). */
  nameVersions: Version<string>[];
  descriptionVersions: Version<string>[];
  createdAt: string;
  /** Version courante (v1, v2...) ; un dossier garde celle de son dernier lancement. */
  version: string;
  classification: Classification;
  extraction: Extraction;
  statuses: WorkflowStatus[];
  statusesVersions: Version<WorkflowStatus[]>[];
  dueSettings: DueSettings;
  dueSettingsVersions: Version<DueSettings>[];
  /** Colonnes personnalisées du suivi (#173) et leur historique. */
  customFields: CustomField[];
  customFieldsVersions: Version<CustomField[]>[];
  agents: Agent[];
}

/** Version allégée renvoyée par la liste des analyses (GET /api/analyses). */
export interface AnalyseSummary {
  themeId: string | null;
  id: string;
  name: string;
  description: string;
  createdBy: string | null;
  createdAt: string;
  agentCount: number;
  /** Statuts de dossier de l'analyse : la liste des dossiers s'en sert pour son filtre (#170). */
  statuses: WorkflowStatus[];
}
