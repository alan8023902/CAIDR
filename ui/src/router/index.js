import { createRouter, createWebHistory } from "vue-router";
import MainLayout from "../layouts/MainLayout.vue";
import Dashboard from "../pages/Dashboard.vue";
import DefectDetail from "../pages/DefectDetail.vue";
import GraphView from "../pages/GraphView.vue";
import Evaluation from "../pages/Evaluation.vue";
import Settings from "../pages/Settings.vue";

const routes = [
  {
    path: "/",
    component: MainLayout,
    children: [
      { path: "", name: "dashboard", component: Dashboard },
      { path: "defects/:id?", name: "defect", component: DefectDetail },
      { path: "graph", name: "graph", component: GraphView },
      { path: "evaluation", name: "evaluation", component: Evaluation },
      { path: "settings", name: "settings", component: Settings },
    ],
  },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
