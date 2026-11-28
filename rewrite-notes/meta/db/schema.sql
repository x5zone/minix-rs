-- Workflow v4 文本数据库 schema（DuckDB 方言；CSV 为存储载体）
-- 所有 ID 列一律 VARCHAR，避免 DuckDB 类型嗅探把 1/2 推成数值后与事件表字符串
-- 静默不匹配（2026-11-22 POC 踩坑记录）。

CREATE TABLE doc_step (
    doc_id              VARCHAR,
    stage               VARCHAR,
    doc                 VARCHAR,
    step                INTEGER,
    unit                VARCHAR,
    status              VARCHAR,
    frozen_at           VARCHAR,
    sha                 VARCHAR,
    artifact_path       VARCHAR,
    assertion_set_sha   VARCHAR,
    expected_new_info   VARCHAR,
    new_info_proxy      VARCHAR,
    new_info_hit        VARCHAR,
    round               VARCHAR,
    notes               VARCHAR,
    -- w4-reuse：本步代码动作（''=未声明/存量；new=窗口内有真实提交；reuse=显式复用声明）。
    code_action         VARCHAR,
    -- w4-reuse：复用理由摘要（code_action=reuse 时非空；完整声明与锚点在 code-freeze.json）。
    code_action_reason  VARCHAR
);

CREATE TABLE code_file (
    path                VARCHAR,
    sha                 VARCHAR,
    frozen_at           VARCHAR,
    test_frozen_at      VARCHAR,
    doc_id              VARCHAR,
    step                INTEGER,
    -- w4-reuse：复用声明在冻结时落账（freeze-code 校验后写入），C1 对账以
    -- 账本为准——手改 code-freeze.json 无法伪造本记录。
    code_action         VARCHAR,
    reuse_reason        VARCHAR,
    reuse_anchor        VARCHAR
);

CREATE TABLE doc_code_ref (
    doc_id              VARCHAR,
    step                INTEGER,
    code_path           VARCHAR,
    symbol              VARCHAR,
    relation            VARCHAR
);

CREATE TABLE review_event (
    review_id           VARCHAR,
    doc_id              VARCHAR,
    edition             VARCHAR,
    round               VARCHAR,
    review_type         VARCHAR,
    unit_ids            VARCHAR,
    reviewer            VARCHAR,
    target_commit       VARCHAR,
    doc_sha             VARCHAR,
    report_path         VARCHAR,
    report_sha          VARCHAR,
    status              VARCHAR,
    seq                 VARCHAR,
    unit_sha            VARCHAR,
    -- 与 workflow-ledger.py SCHEMAS 对齐（实测漂移：本文件此前缺 notes 列）。
    notes               VARCHAR
);

CREATE TABLE finding (
    finding_id          VARCHAR,
    doc_id              VARCHAR,
    step                INTEGER,
    severity            VARCHAR,
    rule                VARCHAR,
    location            VARCHAR,
    evidence            VARCHAR,
    status              VARCHAR,
    decision_id         VARCHAR,
    defer_until         VARCHAR,
    defer_consequence   VARCHAR
);

CREATE TABLE step_dep (
    doc_id              VARCHAR,
    upstream_step       INTEGER,
    downstream_step     INTEGER
);

CREATE TABLE decision (
    decision_id         VARCHAR,
    date                VARCHAR,
    scope               VARCHAR,
    ruling              VARCHAR,
    evidence            VARCHAR,
    source              VARCHAR,
    status              VARCHAR,
    superseded_by       VARCHAR
);
