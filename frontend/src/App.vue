<script setup>
import { useRoute } from 'vue-router'

const route = useRoute()
</script>

<template>
  <header>
    <RouterLink to="/">BlindTally</RouterLink>
  </header>
  <main>
    <RouterView :key="route.fullPath" />
  </main>
</template>
