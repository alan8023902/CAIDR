from pydantic import BaseModel, Field


class IssueIn(BaseModel):
    id: str
    title: str
    description: str
    priority: str = "medium"
    severity: str | None = None
    status: str | None = None
    reporter: str | None = None
    assignee: str | None = None
    created_at: str | None = None
    closed_at: str | None = None
    module: str | None = None
    comments: list[dict] = Field(default_factory=list)



class CodeEntityIn(BaseModel):
    id: str
    file_path: str
    name: str
    type: str = "function"
    callers: list[str] = Field(default_factory=list)
    commit_id: str | None = None


class DocEntityIn(BaseModel):
    id: str
    title: str
    content: str
    keywords: list[str] = Field(default_factory=list)


class GraphBuildResponse(BaseModel):
    nodes: int
    edges: int


class RecommendationItem(BaseModel):
    id: str
    score: float
    reason: str


class ImpactAnalysis(BaseModel):
    start: str
    depth: int
    affected: list[str]


class MetricSummary(BaseModel):
    topk_hit_rate: float
    avg_repair_time_reduction: float
    issue_count: int = 0
    code_count: int = 0
    doc_count: int = 0
    graph_nodes: int = 0
    graph_edges: int = 0
    graph_density: float = 0.0
    issue_priority_dist: list[dict] = Field(default_factory=list)
    code_type_dist: list[dict] = Field(default_factory=list)
    module_dist: list[dict] = Field(default_factory=list)
    issue_samples: list[dict] = Field(default_factory=list)
    issue_trend: list[int] = Field(default_factory=list)
    topk_bars: list[dict] = Field(default_factory=list)
    feedback_dist: list[dict] = Field(default_factory=list)





class FeedbackIn(BaseModel):
    defect_id: str
    label: dict
