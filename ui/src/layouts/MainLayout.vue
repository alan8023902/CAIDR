<template>
  <t-layout class="min-h-screen bg-surface-100">
    <div class="fixed top-0 left-0 right-0 z-20 bg-white shadow-sm">
      <t-head-menu :value="activeMenu" theme="light" @change="onMenuChange" class="w-full px-4 md:px-[50px]">




        <template #logo>
          <div class="flex items-center gap-3">
            <div class="flex h-9 w-9 items-center justify-center rounded-xl bg-brand-600 text-white">C</div>
            <div>
              <div class="text-base font-semibold text-ink-900">{{ t("app_title") }}</div>
              <div class="text-xs text-ink-600">{{ t("app_subtitle") }}</div>

            </div>
          </div>
        </template>

        <t-menu-item value="dashboard">{{ t("nav_dashboard") }}</t-menu-item>

        <t-menu-item value="defect">{{ t("nav_defect") }}</t-menu-item>

        <t-menu-item value="graph">{{ t("nav_graph") }}</t-menu-item>

        <t-menu-item value="evaluation">{{ t("nav_evaluation") }}</t-menu-item>

        <t-menu-item value="settings">{{ t("nav_settings") }}</t-menu-item>


        <template #operations>
          <div class="flex items-center gap-4">
            <div class="hidden w-[320px] md:block">
              <t-input v-model="keyword" :placeholder="t('search_placeholder')" clearable />
            </div>
            <t-select v-model="locale" :options="localeOptions" size="small" class="w-28" />
            <t-button theme="primary" variant="outline" @click="goSettings">{{ t("integration_config") }}</t-button>
            <t-avatar size="36px" shape="circle">R</t-avatar>
          </div>
        </template>

      </t-head-menu>
    </div>

    <div class="mx-auto w-full max-w-none px-4 md:px-[300px] pt-24 pb-20">
      <router-view />
    </div>


    <div class="fixed bottom-0 left-0 right-0 bg-white/95 border-t border-slate-100">
      <div class="mx-auto flex h-12 max-w-none items-center justify-between px-4 md:px-[300px] text-xs text-ink-600">




        <span>{{ t("footer_shortcuts") }}</span>
        <span>{{ t("footer_copy") }}</span>

      </div>
    </div>

  </t-layout>
</template>


<script setup>
import { computed, ref, inject } from "vue";
import { useRoute, useRouter } from "vue-router";

const route = useRoute();
const router = useRouter();
const keyword = ref("");
const i18n = inject("i18n");
const t = (key) => (i18n?.t ? i18n.t(key) : key);
const locale = computed({
  get: () => i18n?.state?.locale || "zh",
  set: (value) => i18n?.setLocale && i18n.setLocale(value),
});
const localeOptions = computed(() => [
  { label: t("lang_zh"), value: "zh" },
  { label: t("lang_en"), value: "en" },
]);


const activeMenu = computed(() => {
  if (route.name === "defect") {
    return "defect";
  }
  return route.name || "dashboard";
});

const onMenuChange = (value) => {
  if (value === "defect") {
    router.push({ name: "defect" });
    return;
  }
  router.push({ name: value });
};

const goSettings = () => {
  router.push({ name: "settings" });
};
</script>
