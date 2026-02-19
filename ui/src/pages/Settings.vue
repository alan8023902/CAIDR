<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <div class="page-title">{{ t("settings_title") }}</div>
        <div class="page-subtitle">{{ t("settings_subtitle") }}</div>
      </div>
      <t-tag theme="primary" variant="light">{{ t("settings_tag") }}</t-tag>
    </div>


    <t-card class="glass-card" :title="t('datasource_title')">

      <t-descriptions :column="2" size="small">
        <t-descriptions-item :label="t('label_github')">
          <div class="break-all text-xs">{{ config.github_api || "-" }}</div>
        </t-descriptions-item>
        <t-descriptions-item :label="t('label_gitlab')">
          <div class="break-all text-xs">{{ config.gitlab_api || "-" }}</div>
        </t-descriptions-item>
        <t-descriptions-item :label="t('label_jira')">
          <div class="break-all text-xs">{{ config.jira_base_url || "-" }}</div>
        </t-descriptions-item>
        <t-descriptions-item :label="t('label_database')">
          <div class="break-all text-xs">{{ config.database_url || "-" }}</div>
        </t-descriptions-item>
        <t-descriptions-item :label="t('label_neo4j')">
          <div class="break-all text-xs">{{ config.neo4j_uri || "-" }}</div>
        </t-descriptions-item>
        <t-descriptions-item :label="t('label_redis')">
          <div class="break-all text-xs">{{ config.redis_url || "-" }}</div>
        </t-descriptions-item>

      </t-descriptions>
    </t-card>


    <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <t-card class="glass-card h-full w-full" :title="t('queue_title')">

        <div class="flex items-center justify-between">
          <div>
            <div class="muted">{{ t("queue_enabled") }}：{{ queue.enabled ? t("common_yes") : t("common_no") }}</div>
            <div class="text-xl font-semibold text-ink-900">{{ t("queue_waiting") }} {{ queue.queue_length }}</div>

          </div>
          <t-button variant="outline" @click="loadQueue">{{ t("queue_refresh") }}</t-button>

        </div>
        <div class="muted mt-2">{{ t("queue_hint") }}</div>

        <div class="mt-4 rounded-lg border border-slate-100 bg-slate-50 px-3 py-2 text-xs text-ink-700">
          <div class="flex items-center justify-between">
            <span>{{ t("worker_status") }}：{{ workers.length ? `${workers.length} 个` : t("worker_not_found") }}</span>

            <span v-if="workers.length" class="text-ink-500">{{ t("worker_active") }} {{ workerActiveCount }}</span>

          </div>
          <div v-if="workers.length" class="mt-2 space-y-1">
            <div v-for="worker in workers" :key="worker.name" class="flex items-center justify-between">
              <span>{{ worker.name }}</span>
              <span class="text-ink-500">活跃 {{ worker.active }}</span>
            </div>
          </div>
          <div v-else class="mt-2 text-amber-600">{{ t("worker_none") }}</div>

        </div>
        <div class="mt-4">
          <div class="card-meta">{{ t("queue_list") }}</div>

          <t-table :data="queueTasks" :columns="queueTaskColumns" row-key="id" size="small" stripe />
        </div>
      </t-card>
      <t-card class="glass-card h-full w-full" :title="t('task_ops')">

        <div class="flex flex-wrap gap-3">
          <t-button theme="primary" :disabled="isBusy" @click="runPipeline">{{ t("task_pipeline") }}</t-button>
          <t-button theme="primary" variant="outline" :disabled="isBusy" @click="runIncremental">{{ t("task_incremental") }}</t-button>
          <t-button theme="primary" variant="outline" :disabled="isBusy" @click="runTrain">{{ t("task_train") }}</t-button>
          <t-button theme="primary" variant="outline" @click="showTask">{{ t("task_status_refresh") }}</t-button>

        </div>

        <div class="muted mt-3">{{ t("task_latest") }}：{{ latestTask || "-" }}</div>
        <div v-if="isBusy" class="mt-2 text-xs text-amber-600">{{ t("task_busy") }}</div>

      </t-card>

    </div>

    <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
      <div class="lg:col-span-8">
        <t-card class="glass-card h-full w-full" :title="t('task_list')">
          <div class="muted pb-3">{{ t("task_list_sub") }}</div>

          <t-table :data="taskRows" :columns="taskColumns" row-key="id" size="small" stripe />
        </t-card>
      </div>
      <div class="lg:col-span-4">
        <t-card class="glass-card h-full w-full" :title="t('task_detail')">
          <div class="space-y-3">
            <t-select v-model="selectedTaskId" :options="taskOptions" :placeholder="t('task_select')" clearable />
            <t-descriptions :column="1" size="small">
              <t-descriptions-item :label="t('task_id')">{{ selectedTask?.id || "-" }}</t-descriptions-item>
              <t-descriptions-item :label="t('task_type')">{{ selectedTask?.type || "-" }}</t-descriptions-item>
              <t-descriptions-item :label="t('task_status')">

                <t-tag :theme="statusTheme(selectedTask?.status)" variant="light">
                  {{ selectedTask?.status || "-" }}
                </t-tag>
              </t-descriptions-item>
              <t-descriptions-item :label="t('task_time')">{{ selectedTask?.created_at || "-" }}</t-descriptions-item>
            </t-descriptions>

            <div>
              <div class="card-meta">{{ t("task_result") }}</div>

              <div class="mt-1 rounded-lg border border-slate-100 bg-slate-50 px-3 py-2 text-xs text-ink-700 whitespace-pre-wrap">
                {{ selectedTaskSummary }}
              </div>

            </div>
            <t-button theme="primary" variant="outline" @click="refreshSelectedTask">{{ t("task_refresh_one") }}</t-button>

          </div>
        </t-card>
      </div>
    </div>


    <t-card class="glass-card w-full" :title="t('token_title')">
      <div class="muted pb-3">{{ t("token_hint") }}</div>

      <t-table :data="tokenRows" :columns="tokenColumns" row-key="name" size="small" stripe />
    </t-card>


    <t-card class="glass-card w-full" :title="t('export_title')">
      <div class="flex flex-wrap gap-3">
        <t-button variant="outline">{{ t("export_excel") }}</t-button>
        <t-button variant="outline">{{ t("export_markdown") }}</t-button>
        <t-button variant="outline">{{ t("export_graph") }}</t-button>
      </div>
    </t-card>

  </div>
</template>


<script setup>
import { computed, onMounted, ref, h, resolveComponent, inject } from "vue";
import { MessagePlugin } from "tdesign-vue-next";



import {
  fetchConfigSummary,
  queueStatus,
  fetchQueueDetail,
  fetchWorkers,
  submitPipeline,
  submitGraphIncremental,
  submitTrain,
  fetchTaskStatus,
  fetchRecentTasks,
} from "../api";


const i18n = inject("i18n");
const t = (key) => (i18n?.t ? i18n.t(key) : key);

const config = ref({});

const queue = ref({ enabled: false, queue_length: 0 });
const queueDetail = ref({ enabled: false, queue_length: 0, tasks: [] });
const workers = ref([]);
const latestTask = ref("");
const taskRecords = ref([]);
const selectedTaskId = ref("");


const tokenColumns = [
  { colKey: "name", title: t("column_system") },
  { colKey: "value", title: t("column_token") },
];



const statusTheme = (value) => {
  const normalized = `${value || ""}`.toUpperCase();
  if (["FAILURE", "REVOKED", "REJECTED"].includes(normalized)) {
    return "danger";
  }
  if (["SUCCESS"].includes(normalized)) {
    return "success";
  }
  if (["PENDING", "STARTED", "RETRY", "RECEIVED", "SUBMITTED"].includes(normalized)) {
    return "warning";
  }
  return "primary";
};

const taskColumns = [
  { colKey: "type", title: t("task_type"), width: 120 },
  { colKey: "id", title: t("task_id"), ellipsis: true },
  {
    colKey: "status",
    title: t("task_status"),
    width: 120,
    cell: (h, { row }) => {
      const Tag = resolveComponent("t-tag");
      const value = row.status || "UNKNOWN";
      return h(Tag, { theme: statusTheme(value), variant: "light" }, () => value);
    },
  },
  { colKey: "created_at", title: t("task_time"), width: 180 },
];




const queueTaskColumns = [
  { colKey: "task", title: t("queue_task_type"), width: 140 },
  { colKey: "id", title: t("task_id"), ellipsis: true },
  { colKey: "name", title: t("queue_task_name"), ellipsis: true },
];




const tokenRows = computed(() => [
  { name: "GitHub", value: config.value.tokens?.github || "-" },
  { name: "GitLab", value: config.value.tokens?.gitlab || "-" },
  { name: "Gitee", value: config.value.tokens?.gitee || "-" },
  { name: "Jira", value: config.value.tokens?.jira || "-" },
]);

const taskRows = computed(() => taskRecords.value);
const queueTasks = computed(() =>
  (queueDetail.value.tasks || []).map((task) => ({
    ...task,
    raw: task.raw || "-",
  }))
);
const workerActiveCount = computed(() =>
  workers.value.reduce((sum, worker) => sum + (worker.active || 0), 0)
);
const activeStatuses = ["PENDING", "STARTED", "RETRY", "RECEIVED", "SUBMITTED", "UNKNOWN"];
const isBusy = computed(() => {
  const hasQueue = (queue.value.queue_length || 0) > 0;
  const hasActiveTask = taskRecords.value.some((task) =>
    activeStatuses.includes(`${task.status || ""}`.toUpperCase())
  );
  return hasQueue || hasActiveTask;
});

const taskOptions = computed(() =>
  taskRecords.value.map((task) => ({
    label: `${task.type} · ${task.id}`,
    value: task.id,
  }))
);
const selectedTask = computed(() => taskRecords.value.find((task) => task.id === selectedTaskId.value));
const selectedTaskSummary = computed(() => {
  if (!selectedTask.value) {
    return "-";
  }
  return selectedTask.value.result && selectedTask.value.result !== "-"
    ? selectedTask.value.result
    : selectedTask.value.error || "-";
});




const loadConfig = async () => {
  config.value = await fetchConfigSummary();
};

const loadQueue = async () => {
  const [status, detail, workerRes] = await Promise.all([queueStatus(), fetchQueueDetail(), fetchWorkers()]);
  queue.value = status;
  queueDetail.value = detail;
  workers.value = workerRes.workers || [];
};


const loadTasks = async () => {
  const res = await fetchRecentTasks();
  taskRecords.value = res.tasks || [];
};

const registerTask = (type, taskId) => {
  const item = {
    id: taskId,
    type,
    status: "SUBMITTED",
    created_at: new Date().toLocaleString(),
    result: "-",
  };
  taskRecords.value = [item, ...taskRecords.value].slice(0, 20);
  latestTask.value = taskId;
  selectedTaskId.value = taskId;
};


const updateTaskStatus = (taskId, status, result, error) => {
  const formatted = result
    ? JSON.stringify(result, null, 2)
    : error
    ? String(error)
    : "-";
  taskRecords.value = taskRecords.value.map((task) =>
    task.id === taskId ? { ...task, status, result: formatted, error } : task
  );
};



const runPipeline = async () => {
  if (isBusy.value) {
    MessagePlugin.info(t("msg_task_busy"));
    return;
  }

  const res = await submitPipeline({
    issue_source: "sample",
    repo_source: "sample",
    doc_source: "sample",
  });
  registerTask("全流程", res.task_id);
  await loadTasks();
  MessagePlugin.success(t("msg_task_submitted"));

};



const runIncremental = async () => {
  if (isBusy.value) {
    MessagePlugin.info(t("msg_task_busy"));
    return;
  }

  const res = await submitGraphIncremental(200, true);
  registerTask("增量构图", res.task_id);
  await loadTasks();
  MessagePlugin.success(t("msg_incremental_submitted"));


};



const runTrain = async () => {
  if (isBusy.value) {
    MessagePlugin.info(t("msg_task_busy"));
    return;
  }

  const res = await submitTrain();
  registerTask("训练模型", res.task_id);
  await loadTasks();
  MessagePlugin.success(t("msg_train_submitted"));

};



const showTask = async () => {
  const targetId = selectedTaskId.value || latestTask.value;
  if (!targetId) {
    MessagePlugin.info(t("msg_no_task"));

    return;
  }
  const res = await fetchTaskStatus(targetId);
  updateTaskStatus(targetId, res.state || "UNKNOWN", res.result, res.error);
  await loadTasks();
  MessagePlugin.info(`${t("msg_task_state")}${res.state}`);


};


const refreshSelectedTask = async () => {
  if (!selectedTaskId.value) {
    MessagePlugin.info(t("msg_select_task"));

    return;
  }
  const res = await fetchTaskStatus(selectedTaskId.value);
  updateTaskStatus(selectedTaskId.value, res.state || "UNKNOWN", res.result, res.error);
  await loadTasks();
  MessagePlugin.success(t("msg_status_updated"));


};


onMounted(() => {
  loadConfig();
  loadQueue();
  loadTasks();
});

</script>
