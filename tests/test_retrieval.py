"""M3/M4 检索验收：块存在、机型过滤严格、检索命中相关文档。"""

from app.retrieval import bm25, store


def test_chunks_exist():
    assert store.count_chunks() > 0


def test_model_filter_strict():
    z8 = store.all_chunks(model="z8")
    assert len(z8) > 0
    assert all(c["model"] == "z8" for c in z8)


def test_search_video_question_hits_video_doc():
    hits = bm25.search("拍4K60会不会裁切", top_k=3, model="z8")
    assert hits
    assert hits[0].doc_id == "z8-video-guide"


def test_search_compat_question_hits_compat_doc():
    hits = bm25.search("F卡口镜头能不能转接到Z机身", top_k=3)
    assert hits
    # ftz-adapter 或 z-mount-compat 都属正确命中（后者更通用，前者更贴切）
    assert hits[0].doc_id in {"ftz-adapter", "z-mount-compat"}


def test_star_question_not_hijacked_by_model_token():
    # 回归：问句里的 Z8 不应把"Z8 vs Z9 怎么选"顶上来，应命中星空/暗光/三脚架文档
    hits = bm25.search("Z8 拍星空怎么样", top_k=3, model="z8")
    assert hits
    assert hits[0].doc_id in {"af-ibis-guide", "tripod-long-exposure", "low-light-af"}


def test_zero_score_question_returns_no_hits():
    assert bm25.search("Z9 多少钱", top_k=3, model="z9") == []


def test_unsupported_subject_returns_no_hits():
    assert bm25.search("Z8 能连手机吗", top_k=3, model="z8") == []


def test_firmware_upgrade_synonym_hits_update_guide():
    hits = bm25.search("怎么升级固件", top_k=3)
    assert hits
    assert hits[0].doc_id in {"firmware-guide", "firmware-version-check"}
