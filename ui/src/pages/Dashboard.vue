<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <div class="page-title">{{ t("dashboard_title") }}</div>
        <div class="page-subtitle">{{ t("dashboard_subtitle") }}</div>
      </div>
      <div class="flex items-center gap-2">
        <t-tag theme="primary" variant="light">{{ t("tag_env") }}</t-tag>
        <t-tag theme="success" variant="light">{{ t("tag_data_ready") }}</t-tag>
      </div>
    </div>


    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
      <t-card class="glass-card h-full w-full">
        <div class="flex items-center justify-between">
          <div>
            <div class="card-meta">{{ t("card_efficiency") }}</div>

            <div class="text-2xl font-semibold text-ink-900">{{ efficiencyRate }}%</div>
          </div>
          <t-progress :percentage="efficiencyRate" theme="circle" size="small" />
        </div>
      </t-card>
      <t-card class="glass-card h-full w-full">
        <div class="card-meta">{{ t("card_topk") }}</div>


        <div class="text-2xl font-semibold text-ink-900">{{ toPercent(metrics.topk_hit_rate) }}</div>
        <t-progress :percentage="metrics.topk_hit_rate * 100" />
      </t-card>

      <t-card class="glass-card h-full w-full">
        <div class="card-meta">{{ t("card_match") }}</div>


        <div class="text-2xl font-semibold text-ink-900">{{ matchRate }}%</div>
        <t-progress :percentage="matchRate" status="success" />
      </t-card>

      <t-card class="glass-card h-full w-full">
        <div class="card-meta">{{ t("card_graph_density") }}</div>


        <div class="text-2xl font-semibold text-ink-900">{{ toPercent(metrics.graph_density) }}</div>
        <div class="text-xs text-ink-600">{{ t("graph_nodes") }} {{ metrics.graph_nodes }} · {{ t("graph_edges") }} {{ metrics.graph_edges }}</div>

      </t-card>
    </div>



    <div class="grid grid-cols-1 gap-4 lg:grid-cols-3">
      <t-card :title="t('trend_title')" class="glass-card h-full w-full">
        <div class="flex items-center justify-between pb-3">
          <div class="muted">{{ t("trend_subtitle") }}</div>
          <t-select v-model="range" :options="rangeOptions" size="small" />
        </div>

        <v-chart class="h-64 w-full" :option="trendOption" autoresize />
      </t-card>
      <t-card :title="t('topk_compare')" class="glass-card h-full w-full">
        <div class="muted pb-3">Top1 / Top3 / Top5</div>
        <v-chart class="h-64 w-full" :option="topkOption" autoresize />
      </t-card>

      <t-card :title="t('data_scale')" class="glass-card h-full w-full">

        <div class="grid grid-cols-2 gap-4">
          <div class="data-tile">
            <div class="data-tile-label">{{ t("metric_issue_count") }}</div>

            <div class="data-tile-value">{{ metrics.issue_count }}</div>
          </div>
          <div class="data-tile">
            <div class="data-tile-label">{{ t("metric_code_count") }}</div>

            <div class="data-tile-value">{{ metrics.code_count }}</div>
          </div>
          <div class="data-tile">
            <div class="data-tile-label">{{ t("metric_doc_count") }}</div>

            <div class="data-tile-value">{{ metrics.doc_count }}</div>
          </div>
          <div class="data-tile">
            <div class="data-tile-label">{{ t("metric_graph_nodes") }}</div>

            <div class="data-tile-value">{{ metrics.graph_nodes }}</div>
          </div>
        </div>
      </t-card>
    </div>



    <t-card :title="t('pending_issues')" class="glass-card w-full">
      <div class="muted pb-3">{{ t("pending_issues_sub") }}</div>

      <t-table :data="issueRows" :columns="columns" row-key="id" size="small" stripe />
    </t-card>
  </div>
</template>


<script setup>
import { computed, onMounted, ref, h, inject } from "vue";
import { fetchMetrics } from "../api";


const i18n = inject("i18n");
const t = (key) => (i18n?.t ? i18n.t(key) : key);

const metrics = ref({

  topk_hit_rate: 0,
  avg_repair_time_reduction: 0,
  issue_count: 0,
  code_count: 0,
  doc_count: 0,
  graph_nodes: 0,
  graph_edges: 0,
  graph_density: 0,
  issue_trend: [],
  topk_bars: [],
  issue_samples: [],
});


const range = ref("6w");
const rangeOptions = computed(() => [
  { label: t("range_6w"), value: "6w" },
  { label: t("range_3m"), value: "3m" },
  { label: t("range_6m"), value: "6m" },
]);


const efficiencyRate = computed(() => Math.round(metrics.value.avg_repair_time_reduction * 100));
const matchRate = computed(() => Math.round(metrics.value.topk_hit_rate * 100));

const rangeLabels = computed(() => {
  if (range.value === "3m") {
    return ["M1", "M2", "M3"];
  }
  if (range.value === "6m") {
    return ["M1", "M2", "M3", "M4", "M5", "M6"];
  }
  return ["W1", "W2", "W3", "W4", "W5", "W6"];
});

const rangeData = computed(() => {
  const base = metrics.value.issue_trend || [];
  if (range.value === "3m") {
    if (base.length >= 6) {
      return [base[0] + base[1], base[2] + base[3], base[4] + base[5]];
    }
    return [base[0] || 0, base[1] || 0, base[2] || 0];
  }
  if (range.value === "6m") {
    if (base.length >= 6) {
      return base.slice(0, 6);
    }
    return Array.from({ length: 6 }).map((_, idx) => base[idx] || 0);
  }
  if (base.length >= 6) {
    return base.slice(0, 6);
  }
  return Array.from({ length: 6 }).map((_, idx) => base[idx] || 0);
});

const trendOption = computed(() => ({
  tooltip: { trigger: "axis" },
  xAxis: { type: "category", data: rangeLabels.value },
  yAxis: { type: "value" },
  series: [
    {
      data: rangeData.value,
      type: "line",
      smooth: true,
      areaStyle: { color: "rgba(37, 99, 235, 0.12)" },
      lineStyle: { color: "#2563EB" },
    },
  ],
}));


const topkOption = computed(() => ({
  tooltip: { trigger: "axis" },
  xAxis: { type: "category", data: (metrics.value.topk_bars || []).map((item) => item.label) },
  yAxis: { type: "value", max: 1 },
  series: [
    {
      data: (metrics.value.topk_bars || []).map((item) => item.value),
      type: "bar",
      itemStyle: { color: "#1E3A8A" },
      barWidth: "40%",
    },
  ],
}));

const priorityTheme = (value) => {
  const normalized = `${value || ""}`.toLowerCase();
  if (["p0", "p1", "high", "critical", "urgent"].includes(normalized)) {
    return "danger";
  }
  if (["p2", "medium", "mid"].includes(normalized)) {
    return "warning";
  }
  if (["p3", "low", "minor"].includes(normalized)) {
    return "success";
  }
  return "primary";
};

const columns = [
  { colKey: "id", title: t("column_issue_id"), width: 120 },
  { colKey: "title", title: t("column_title"), ellipsis: true },
  {
    colKey: "priority",
    title: t("column_priority"),
    width: 120,
    cell: (h, { row }) =>
      h(
        "t-tag",
        { theme: priorityTheme(row.priority), variant: "light" },
        () => row.priority || "-"
      ),
  },
  { colKey: "module", title: t("column_module"), width: 140 },
];



const issueRows = computed(() => metrics.value.issue_samples || []);

const toPercent = (value) => `${((value || 0) * 100).toFixed(1)}%`;

const loadMetrics = async () => {
  metrics.value = await fetchMetrics();
};

onMounted(loadMetrics);
</script>
