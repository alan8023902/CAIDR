<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <div class="page-title">{{ t("graph_title") }}</div>
        <div class="page-subtitle">{{ t("graph_subtitle") }}</div>
      </div>
      <div class="flex flex-wrap items-center gap-3">
        <t-radio-group v-model="graphMode" :options="modeOptions" />
        <div class="flex items-center gap-2">
          <span class="text-xs text-ink-600">{{ t("graph_depth") }} {{ depth }}</span>

          <t-slider v-model="depth" :min="1" :max="6" class="w-32" />
        </div>
        <t-button theme="primary" @click="refresh">{{ t("graph_refresh") }}</t-button>
      </div>
    </div>


    <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <div class="lg:col-span-9">
        <t-card class="glass-card h-full w-full" :title="t('graph_main')">
          <div class="muted pb-3">{{ t("graph_main_sub") }}</div>
          <v-chart class="h-[600px] w-full" :option="graphOption" autoresize @click="onNodeClick" />
        </t-card>
      </div>
      <div class="flex flex-col gap-4 lg:col-span-3">
        <t-card class="glass-card flex-1 w-full" :title="t('graph_filter_legend')">

          <t-checkbox-group v-model="filters" :options="filterOptions" />
          <div class="mt-3 flex flex-wrap gap-2 text-xs text-ink-600">
            <span class="flex items-center gap-1"><span class="h-2 w-2 rounded-full bg-red-500"></span>{{ t("filter_defect") }}</span>
            <span class="flex items-center gap-1"><span class="h-2 w-2 rounded-full bg-sky-500"></span>{{ t("filter_doc") }}</span>
            <span class="flex items-center gap-1"><span class="h-2 w-2 rounded-full bg-blue-600"></span>{{ t("filter_code") }}</span>
            <span class="flex items-center gap-1"><span class="h-2 w-2 rounded-full bg-amber-500"></span>{{ t("filter_comment") }}</span>

          </div>

        </t-card>

        <t-card class="glass-card flex-1 w-full" :title="t('graph_stats')">

          <div class="grid grid-cols-1 gap-3">
            <div class="data-tile">
              <div class="data-tile-label">{{ t("graph_nodes") }}</div>

              <div class="data-tile-value">{{ nodeCount }}</div>
            </div>
            <div class="data-tile">
              <div class="data-tile-label">{{ t("graph_edges") }}</div>

              <div class="data-tile-value">{{ edgeCount }}</div>
            </div>
          </div>
        </t-card>

        <t-card class="glass-card flex-1 w-full" :title="t('graph_node_detail')">

          <div v-if="activeNode" class="space-y-2">
            <div class="text-base font-semibold text-ink-900">{{ activeNode.name }}</div>
            <div class="muted">ID：{{ activeNode.id }}</div>
            <t-tag theme="primary" variant="light">{{ activeNode.type }}</t-tag>
          </div>
          <div v-else class="muted">{{ t("graph_node_hint") }}</div>

        </t-card>
      </div>
    </div>


  </div>
</template>


<script setup>
import { computed, onMounted, ref, watch, inject } from "vue";

import { previewGraph } from "../api";

const i18n = inject("i18n");
const t = (key) => (i18n?.t ? i18n.t(key) : key);


const graphMode = ref("all");
const depth = ref(2);
const graphData = ref({ nodes: [], edges: [] });
const activeNode = ref(null);
const filters = ref(["defect", "code", "doc", "comment"]);


const nodeCount = computed(() => graphData.value.nodes.length);
const edgeCount = computed(() => graphData.value.edges.length);


const modeOptions = computed(() => [
  { label: t("mode_all"), value: "all" },
  { label: t("mode_doc"), value: "doc" },
  { label: t("mode_code"), value: "code" },
]);

const filterOptions = computed(() => [
  { label: t("filter_defect"), value: "defect" },
  { label: t("filter_code"), value: "code" },
  { label: t("filter_doc"), value: "doc" },
  { label: t("filter_comment"), value: "comment" },
]);



const syncFilters = (mode) => {
  if (mode === "all") {
    filters.value = ["defect", "code", "doc", "comment"];
    return;
  }
  if (mode === "doc") {
    filters.value = ["doc", "comment"];
    return;
  }
  filters.value = [mode];
};


watch(graphMode, (mode) => syncFilters(mode), { immediate: true });

const filteredNodes = computed(() =>

  graphData.value.nodes.filter((node) => {
    const matchType = filters.value.includes(node.type);
    const matchMode = graphMode.value === "all" || node.type === graphMode.value;
    return matchType && matchMode;
  })
);


const graphOption = computed(() => ({
  tooltip: { show: true },
  series: [
    {
      type: "graph",
      layout: "force",
      roam: true,
      label: { show: true, formatter: "{b}" },
      data: filteredNodes.value.map((node) => ({
        ...node,
        symbolSize: node.type === "defect" ? 36 : node.type === "comment" ? 22 : 26,
        itemStyle: {
          color:
            node.type === "defect"
              ? "#DC2626"
              : node.type === "doc"
              ? "#0EA5E9"
              : node.type === "comment"
              ? "#F59E0B"
              : "#2563EB",
        },
      })),

      links: graphData.value.edges,
      edgeLabel: {
        show: true,
        formatter: (params) => params?.data?.type || "",
      },
      force: { repulsion: 120, edgeLength: 120 },
    },
  ],
}));

const refresh = async () => {
  graphData.value = await previewGraph(200);
};

const onNodeClick = (params) => {
  if (params?.dataType === "node") {
    activeNode.value = params.data;
  }
};

onMounted(refresh);
</script>
