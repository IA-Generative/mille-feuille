<script setup lang="ts">
// Navigation principale : les pages courantes en accès direct, les autres sous « Plus ».
import { computed, ref, watch } from "vue";
import { RouterLink, useRoute } from "vue-router";

export interface SidebarNavItem {
  to: string;
  label: string;
  icon: string;
  badge?: boolean;
  /** Rangée sous « Plus » plutôt qu'en accès direct. */
  secondary?: boolean;
}

const props = defineProps<{
  items: SidebarNavItem[];
  collapsed: boolean;
  unreadCount: number;
  badgeLabel: string;
}>();

const route = useRoute();
const isActive = (item: SidebarNavItem) => route.path.startsWith(item.to);

const primaryItems = computed(() => props.items.filter((item) => !item.secondary));
const secondaryItems = computed(() => props.items.filter((item) => item.secondary));
const secondaryActive = computed(() => secondaryItems.value.some(isActive));

const STORAGE_KEY = "millefeuille-sidebar-more-open";
const isOpen = ref(false);
try {
  isOpen.value = localStorage.getItem(STORAGE_KEY) === "true";
} catch {
  // Stockage bloqué : replié par défaut.
}

function toggle() {
  isOpen.value = !isOpen.value;
  try {
    localStorage.setItem(STORAGE_KEY, String(isOpen.value));
  } catch {
    // Au pire, la préférence ne survit pas à un rechargement.
  }
}

// La page courante reste visible : arriver sur une page rangée sous « Plus » le déplie, sans changer la préférence.
watch(
  () => route.path,
  () => {
    if (secondaryActive.value) isOpen.value = true;
  },
  { immediate: true },
);

const visibleItems = computed(() => (isOpen.value ? [...primaryItems.value, ...secondaryItems.value] : primaryItems.value));
</script>

<template>
  <nav class="sidebar-nav" :class="{ 'sidebar-nav--collapsed': collapsed }" aria-label="Navigation principale">
    <ul id="sidebar-nav-list" class="sidebar-nav__list">
      <li v-for="item in visibleItems" :key="item.to">
        <RouterLink
          :to="item.to"
          class="sidebar-nav__item"
          :class="{ 'sidebar-nav__item--active': isActive(item) }"
          :aria-current="isActive(item) ? 'page' : undefined"
          :title="collapsed ? item.label : undefined"
        >
          <VIcon :name="item.icon" />
          <span :class="{ 'fr-sr-only': collapsed }">{{ item.label }}</span>
          <!-- Pastille : le nombre est annoncé (sr-only), pas seulement affiché -->
          <span v-if="item.badge && unreadCount > 0" class="sidebar-nav__badge">
            <span aria-hidden="true">{{ badgeLabel }}</span>
            <span class="fr-sr-only">{{ unreadCount }} notification{{ unreadCount > 1 ? "s" : "" }} non lue{{ unreadCount > 1 ? "s" : "" }}</span>
          </span>
        </RouterLink>
      </li>
    </ul>
    <button
      v-if="secondaryItems.length > 0"
      type="button"
      class="sidebar-nav__item sidebar-nav__toggle"
      :class="{ 'sidebar-nav__item--active': !isOpen && secondaryActive }"
      :aria-expanded="isOpen"
      aria-controls="sidebar-nav-list"
      :title="collapsed ? (isOpen ? 'Moins' : 'Plus') : undefined"
      @click="toggle"
    >
      <VIcon :name="isOpen ? 'ri-arrow-up-s-line' : 'ri-arrow-down-s-line'" />
      <span :class="{ 'fr-sr-only': collapsed }">{{ isOpen ? "Moins" : "Plus" }}</span>
    </button>
  </nav>
</template>

<style scoped>
.sidebar-nav {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  padding-bottom: 0.75rem;
  border-bottom: 1px solid var(--border-default-grey);
}

.sidebar-nav__list {
  display: flex;
  flex-direction: column;
  gap: 0.125rem;
  margin: 0;
  padding: 0;
  list-style: none;
}

.sidebar-nav__list li {
  padding: 0;
}

.sidebar-nav__item {
  display: flex;
  align-items: center;
  gap: 0.625rem;
  width: 100%;
  text-align: left;
  padding: 0.625rem 0.75rem;
  border-radius: 0.5rem;
  border: none;
  background: transparent;
  color: var(--text-default-grey);
  cursor: pointer;
  font-size: 0.875rem;
  font-family: inherit;
  text-decoration: none;
  transition: background-color 0.15s ease;
}

.sidebar-nav__item:hover {
  background: var(--background-alt-grey-hover);
}

.sidebar-nav__item--active {
  background: var(--background-action-low-blue-france);
  color: var(--text-active-blue-france);
  font-weight: 600;
}

.sidebar-nav__toggle {
  color: var(--text-mention-grey);
}

.sidebar-nav--collapsed .sidebar-nav__item {
  justify-content: center;
  position: relative;
}

.sidebar-nav__badge {
  margin-left: auto;
  min-width: 1.25rem;
  padding: 0 0.375rem;
  border-radius: 0.625rem;
  background: var(--background-flat-error);
  color: var(--text-inverted-grey);
  font-size: 0.6875rem;
  font-weight: 700;
  line-height: 1.25rem;
  text-align: center;
}

.sidebar-nav--collapsed .sidebar-nav__badge {
  position: absolute;
  top: 0.125rem;
  right: 0.375rem;
  margin-left: 0;
}
</style>
