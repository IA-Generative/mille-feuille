import type { EntityDefinition } from "@/types/analyse";

/**
 * Liens entre entités : deux entités liées se ressemblent assez pour être confondues (nom du requérant et avocat). Le
 * lien vaut dans les deux sens : il est écrit sur les deux entités. À l'écran les liens désignent des identifiants ;
 * l'API les désigne par leur nom, une entité nouvelle n'ayant pas encore d'identifiant.
 */
export function linkEntities(entities: EntityDefinition[], firstId: string, secondId: string): void {
  const first = entities.find((entity) => entity.id === firstId);
  const second = entities.find((entity) => entity.id === secondId);
  if (!first || !second || first === second) return;
  first.linkedIds = [...new Set([...(first.linkedIds ?? []), second.id])];
  second.linkedIds = [...new Set([...(second.linkedIds ?? []), first.id])];
}

export function unlinkEntities(entities: EntityDefinition[], firstId: string, secondId: string): void {
  for (const entity of entities) {
    const other = entity.id === firstId ? secondId : entity.id === secondId ? firstId : null;
    if (other) entity.linkedIds = (entity.linkedIds ?? []).filter((id) => id !== other);
  }
}

/** Retire une entité des liens de toutes les autres (elle est supprimée). */
export function forgetEntity(entities: EntityDefinition[], removedId: string): void {
  for (const entity of entities) {
    if (entity.linkedIds?.includes(removedId)) entity.linkedIds = entity.linkedIds.filter((id) => id !== removedId);
  }
}

/** Les entités lues de l'API : les noms liés deviennent des identifiants (un nom inconnu est écarté). */
export function withLinkedIds(entities: EntityDefinition[], linkedNames: string[][]): EntityDefinition[] {
  return entities.map((entity, index) => {
    const names = linkedNames[index] ?? [];
    const linkedIds = entities.filter((other) => other !== entity && names.includes(other.name)).map((other) => other.id);
    return { ...entity, linkedIds };
  });
}

/** Les noms à envoyer pour les liens d'une entité, tels qu'ils sont dans la liste enregistrée. */
export function linkedNamesOf(entities: EntityDefinition[], entity: EntityDefinition): string[] {
  return [...new Set(linkedTo(entities, entity).map((other) => other.name))];
}

/** Les entités liées à `entity`, dans l'ordre de la liste. */
export function linkedTo(entities: EntityDefinition[], entity: EntityDefinition): EntityDefinition[] {
  return entities.filter((other) => entity.linkedIds?.includes(other.id));
}
