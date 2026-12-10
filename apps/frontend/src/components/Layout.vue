<script setup lang="ts">
import { computed } from 'vue';
import { RouterLink, RouterView, useRoute } from 'vue-router';

const route = useRoute();
const pageName = computed(() => {
  if (route.path.startsWith('/memories')) return 'Professional Memories';
  if (route.path.startsWith('/chat')) return 'Ask Memories';
  return 'Import Profile';
});
</script>

<template>
  <div class="app-layout">
    <aside class="app-sidebar">
      <RouterLink class="brand" to="/import" aria-label="Myndvault home">
        <span class="brand-mark" aria-hidden="true">
          <span></span><span></span><span></span>
        </span>
        <span>myndvault</span>
      </RouterLink>

      <div class="sidebar-label">Workspace</div>
      <nav class="sidebar-nav" aria-label="Workspace">
        <RouterLink class="sidebar-link" to="/import">
          <i class="pi pi-upload" aria-hidden="true"></i>
          <span>Import Profile</span>
        </RouterLink>
        <RouterLink class="sidebar-link" to="/memories">
          <i class="pi pi-database" aria-hidden="true"></i>
          <span>Professional Memories</span>
        </RouterLink>
        <RouterLink class="sidebar-link" to="/chat">
          <i class="pi pi-comment" aria-hidden="true"></i>
          <span>Ask Memories</span>
        </RouterLink>
      </nav>
    </aside>

    <main class="app-main">
      <header class="app-topbar">
        <div class="breadcrumbs">
          <span>Workspace</span>
          <i class="pi pi-angle-right" aria-hidden="true"></i>
          <strong>{{ pageName }}</strong>
        </div>
      </header>
      <section class="app-content">
        <RouterView />
      </section>
    </main>
  </div>
</template>
