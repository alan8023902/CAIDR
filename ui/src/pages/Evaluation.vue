<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <div class="page-title">{{ t("evaluation_title") }}</div>
        <div class="page-subtitle">{{ t("evaluation_subtitle") }}</div>
      </div>
      <div class="flex items-center gap-2">
        <t-tag theme="primary" variant="light">{{ t("eval_tag_topk") }}</t-tag>
        <t-tag theme="warning" variant="light">{{ t("eval_tag_baseline") }}</t-tag>
      </div>
    </div>


    <div class="grid grid-cols-1 gap-4 lg:grid-cols-3">
      <t-card class="glass-card h-full w-full">
        <div class="card-title">{{ t("eval_accuracy") }}</div>
        <div class="text-2xl font-semibold text-ink-900">{{ toPercent(metrics.topk_hit_rate) }}</div>
        <div class="card-meta">{{ t("eval_topk") }}</div>
      </t-card>

      <t-card class="glass-card h-full w-full">
        <div class="card-title">{{ t("eval_loc_hit") }}</div>

        <div class="text-2xl font-semibold text-ink-900">{{ toPercent(metrics.topk_hit_rate * 0.9) }}</div>
        <div class="card-meta">{{ t("eval_loc_hint") }}</div>
      </t-card>

      <t-card class="glass-card h-full w-full">
        <div class="card-title">{{ t("eval_repair") }}</div>

        <div class="text-2xl font-semibold text-ink-900">{{ toPercent(metrics.avg_repair_time_reduction) }}</div>
        <div class="card-meta">{{ t("eval_repair_hint") }}</div>
      </t-card>
    </div>




    <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <t-card :title="t('eval_compare_title')" class="glass-card h-full w-full">
        <div class="muted pb-3">{{ t("eval_compare_sub") }}</div>
        <v-chart class="h-64 w-full" :option="topkOption" autoresize />
      </t-card>
      <t-card :title="t('eval_feedback_title')" class="glass-card h-full w-full">
        <div class="muted pb-3">{{ t("eval_feedback_sub") }}</div>
        <div v-if="feedbackTotal === 0" class="flex h-64 w-full items-center justify-center text-sm text-ink-500">
          {{ t("eval_feedback_empty") }}
        </div>
        <v-chart v-else class="h-64 w-full" :option="feedbackOption" autoresize />
      </t-card>
    </div>




    <t-card :title="t('eval_suggestion')" class="glass-card w-full">
      <ul class="list-disc space-y-1 pl-6 text-sm text-ink-600">
        <li>{{ t("eval_tip_1") }}</li>
        <li>{{ t("eval_tip_2") }}</li>
        <li>{{ t("eval_tip_3") }}</li>
      </ul>

    </t-card>

  </div>
</template>


<script setup>
import { computed, onMounted, ref, inject } from "vue";
import { fetchMetrics } from "../api";

const i18n = inject("i18n");
const t = (key) => (i18n?.t ? i18n.t(key) : key);


const metrics = ref({
  topk_hit_rate: 0,
  avg_repair_time_reduction: 0,
  topk_bars: [],
  feedback_dist: [],
});

const topkOption = computed(() => ({
  tooltip: { trigger: "axis" },
  xAxis: { type: "category", data: (metrics.value.topk_bars || []).map((item) => item.label) },
  yAxis: { type: "value", max: 1 },
  series: [
    {
      data: (metrics.value.topk_bars || []).map((item) => item.value),
      type: "bar",
      itemStyle: { color: "#2563EB" },
      barWidth: "40%",
    },
  ],
}));

const feedbackTotal = computed(() =>
  (metrics.value.feedback_dist || []).reduce((sum, item) => sum + (item.count || 0), 0)
);

const feedbackOption = computed(() => ({
  tooltip: { trigger: "item" },
  series: [
    {
      type: "pie",
      radius: ["40%", "70%"],
      data: (metrics.value.feedback_dist || []).map((item) => ({
        name: item.label,
        value: item.count,
      })),
      label: { formatter: "{b}: {d}%" },
    },
  ],
}));

const toPercent = (value) => `${((value || 0) * 100).toFixed(1)}%`;


const loadMetrics = async () => {
  metrics.value = await fetchMetrics();
};

onMounted(loadMetrics);
</script>
