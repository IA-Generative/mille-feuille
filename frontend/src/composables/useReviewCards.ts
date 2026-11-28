/**
 * Maquette (#100) : les cartes de relecture déposées dans la conversation à la fin de chaque étape d'une analyse.
 * Données FICTIVES. L'API rattachera chaque carte à l'étape réelle et lira l'état des jugements à l'affichage.
 */
import { seedColleagueVerdict } from "@/composables/useElementVerdicts";

export interface ReviewItem {
  elementId: string;
  versionId: string;
  name: string;
  value: string;
  documentName: string;
  page: number | null;
  confidence: number | null;
}

export interface ReviewCard {
  id: string;
  step: "classification" | "extraction";
  finishedAt: string;
  items: ReviewItem[];
}

const item = (id: string, name: string, value: string, documentName: string, page: number, confidence: number): ReviewItem => ({
  elementId: id,
  versionId: `v-${id}`,
  name,
  value,
  documentName,
  page,
  confidence,
});

const CARDS: ReviewCard[] = [
  {
    id: "card-classification",
    step: "classification",
    finishedAt: "2026-11-28T09:12:00Z",
    items: [
      item("r1", "Classification", "Justificatif de domicile", "facture.pdf", 1, 0.48),
      item("r2", "Classification", "Pièce d'identité", "cni.pdf", 1, 0.97),
      item("r3", "Classification", "Avis d'imposition", "impots.pdf", 1, 0.91),
    ],
  },
  {
    id: "card-extraction",
    step: "extraction",
    finishedAt: "2026-11-28T09:14:00Z",
    items: [
      item("r4", "Adresse", "12 rue des Lilas", "facture.pdf", 1, 0.52),
      item("r5", "Nom du demandeur", "Camille Exemple", "cni.pdf", 1, 0.95),
      item("r6", "Date de naissance", "03/03/1990", "cni.pdf", 1, 0.62),
      item("r7", "Numéro fiscal", "1234567890123", "impots.pdf", 1, 0.88),
      item("r8", "Revenu fiscal", "24 300 €", "impots.pdf", 2, 0.71),
      item("r9", "Employeur", "Transports Exemple", "contrat.pdf", 1, 0.66),
    ],
  },
];

export function useReviewCards() {
  seedColleagueVerdict("r1", "incorrect", "wrong_class");
  seedColleagueVerdict("r5", "correct");
  return { cards: CARDS };
}
