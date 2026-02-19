<template>
  <div class="space-y-6">
    <div class="flex flex-wrap items-end justify-between gap-4">
      <div>
        <div class="page-title">{{ t("defect_title") }}</div>
        <div class="page-subtitle">{{ t("defect_subtitle") }}</div>
      </div>
      <div class="flex flex-wrap items-center gap-3">
        <t-input v-model="defectId" :placeholder="t('defect_query_placeholder')" clearable />
        <t-button theme="primary" :loading="loading" @click="loadDetail">{{ t("defect_query") }}</t-button>
      </div>

    </div>


    <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <t-card :title="t('summary_title')" class="glass-card h-full w-full">
        <t-descriptions :column="2" size="small">
          <t-descriptions-item :label="t('column_issue_id')">{{ issue.id || "-" }}</t-descriptions-item>
          <t-descriptions-item :label="t('column_priority')">

            <t-tag :theme="priorityTheme(issue.priority)" variant="light">{{ issue.priority || "medium" }}</t-tag>
          </t-descriptions-item>

          <t-descriptions-item :label="t('column_module')">{{ issue.module || t("label_unknown") }}</t-descriptions-item>

          <t-descriptions-item :label="t('task_status')">

            <t-tag :theme="statusTheme(issue.status)" variant="light">{{ issue.status || "-" }}</t-tag>
          </t-descriptions-item>
          <t-descriptions-item :label="t('label_severity')">

            <t-tag :theme="severityTheme(issue.severity)" variant="light">{{ issue.severity || "-" }}</t-tag>
          </t-descriptions-item>

          <t-descriptions-item :label="t('label_reporter')">{{ issue.reporter || "-" }}</t-descriptions-item>
          <t-descriptions-item :label="t('label_assignee')">{{ issue.assignee || "-" }}</t-descriptions-item>
          <t-descriptions-item :label="t('label_created_at')">{{ issue.created_at || "-" }}</t-descriptions-item>
          <t-descriptions-item :label="t('label_closed_at')">{{ issue.closed_at || "-" }}</t-descriptions-item>
          <t-descriptions-item :label="t('column_title')" :span="2">{{ issue.title || "-" }}</t-descriptions-item>
          <t-descriptions-item :label="t('label_description')" :span="2">{{ issue.description || "-" }}</t-descriptions-item>



        </t-descriptions>
      </t-card>
      <t-card :title="t('impact_title')" class="glass-card h-full w-full">
        <div class="muted pb-2">{{ t("impact_subtitle") }}</div>

        <t-table :data="impactRows" :columns="impactColumns" size="small" row-key="id" stripe />
      </t-card>
    </div>

    <div class="grid grid-cols-1 gap-4 lg:grid-cols-2">
      <t-card :title="t('code_topk')" class="glass-card h-full w-full">
        <t-table :data="codeRecs" :columns="codeColumns" size="small" row-key="id" stripe />
      </t-card>
      <t-card :title="t('solution_topk')" class="glass-card h-full w-full">
        <t-table :data="solutionRecs" :columns="solutionColumns" size="small" row-key="id" stripe />
      </t-card>
    </div>


    <t-card :title="t('comments_title')" class="glass-card w-full">
      <div v-if="commentRows.length" class="space-y-3">

        <div v-for="comment in commentRows" :key="comment.id" class="rounded-xl border border-slate-100 bg-slate-50 px-4 py-3">
          <div class="flex items-center justify-between text-xs text-ink-600">
            <span>{{ comment.author || t("label_anonymous") }}</span>

            <span>{{ comment.created_at || "-" }}</span>
          </div>
          <div class="mt-2 text-sm text-ink-800 whitespace-pre-wrap">{{ comment.content || "-" }}</div>
        </div>
      </div>
      <div v-else class="muted">{{ t("comments_empty") }}</div>

    </t-card>


    <t-card :title="t('feedback_title')" class="glass-card w-full">


      <div class="flex flex-wrap items-center gap-4">
        <t-radio-group v-model="feedback.useful" :options="feedbackOptions" />
        <t-input v-model="feedback.remark" :placeholder="t('feedback_placeholder')" class="min-w-[320px]" />
        <t-button theme="primary" @click="submit">{{ t("feedback_submit") }}</t-button>

      </div>
      <div class="muted mt-2">{{ t("feedback_hint") }}</div>

    </t-card>
  </div>
</template>


<script setup>
import { computed, onMounted, ref, inject } from "vue";
import { MessagePlugin } from "tdesign-vue-next";


import {
  fetchIssueDetail,
  recommendCode,
  recommendSolution,
  analyzeImpact,
  submitFeedback,
} from "../api";

const i18n = inject("i18n");
const t = (key) => (i18n?.t ? i18n.t(key) : key);

const defectId = ref("DEF-1");

const issue = ref({});
const codeRecs = ref([]);
const solutionRecs = ref([]);
const impactRows = ref([]);
const loading = ref(false);


const feedback = ref({ useful: "yes", remark: "" });
const feedbackOptions = computed(() => [
  { label: t("feedback_yes"), value: "yes" },
  { label: t("feedback_neutral"), value: "neutral" },
  { label: t("feedback_no"), value: "no" },
]);


const codeColumns = [
  { colKey: "id", title: t("filter_code") },
  { colKey: "score", title: t("column_score") },
  { colKey: "reason", title: t("column_reason") },
];

const solutionColumns = [
  { colKey: "id", title: t("solution_topk") },
  { colKey: "score", title: t("column_score") },
  { colKey: "reason", title: t("column_reason") },
];


const impactColumns = [
  { colKey: "id", title: t("impact_col_id") },
  { colKey: "name", title: t("impact_col_name") },
  { colKey: "type", title: t("impact_col_type") },
];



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

const statusTheme = (value) => {
  const normalized = `${value || ""}`.toLowerCase();
  if (["closed", "resolved", "done", "success"].includes(normalized)) {
    return "success";
  }
  if (["open", "todo", "pending", "in progress", "processing"].includes(normalized)) {
    return "warning";
  }
  if (["failed", "rejected"].includes(normalized)) {
    return "danger";
  }
  return "primary";
};

const severityTheme = (value) => {
  const normalized = `${value || ""}`.toLowerCase();
  if (["critical", "blocker", "sev1"].includes(normalized)) {
    return "danger";
  }
  if (["major", "sev2", "high"].includes(normalized)) {
    return "warning";
  }
  if (["minor", "sev3", "low"].includes(normalized)) {
    return "success";
  }
  return "primary";
};

const commentRows = computed(() => {
  const comments = issue.value.comments || [];
  return comments.map((comment, index) => ({
    id: comment.id || `${issue.value.id || "issue"}-comment-${index + 1}`,
    author: comment.author || comment.user || comment.name,
    content: comment.content || comment.body || "",
    created_at: comment.created_at || comment.created || "-",
  }));
});


const loadDetail = async () => {
  if (!defectId.value) {
    MessagePlugin.info(t("msg_enter_defect"));
    return;
  }

  loading.value = true;
  try {
    issue.value = await fetchIssueDetail(defectId.value);
    codeRecs.value = await recommendCode(defectId.value);
    solutionRecs.value = await recommendSolution(defectId.value);
    const impact = await analyzeImpact(codeRecs.value[0]?.id || "CODE-2");
    impactRows.value = (impact.affected || []).map((item) => {
      if (typeof item === "string") {
        return { id: item, name: "-", type: "-" };
      }
      return {
        id: item.id,
        name: item.name || "-",
        type: item.type || "-",
      };
    });

    MessagePlugin.success(t("msg_query_done"));

  } catch (error) {
    MessagePlugin.error(t("msg_query_failed"));

  } finally {
    loading.value = false;
  }
};


const submit = async () => {
  await submitFeedback(defectId.value, feedback.value);
  MessagePlugin.success(t("msg_feedback_submitted"));

};

onMounted(loadDetail);
</script>
