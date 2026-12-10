"""M6 验收：四分类路由 + 编排管道（不依赖外部 API 的用例）。"""

from app.orchestrator import pipeline
from app.router import intent


def test_classify_spec():
    assert intent.classify("Z8 多少像素") == "spec"


def test_classify_mixed():
    assert intent.classify("Z8 配 24-120 拍 4K60 会裁切吗") == "mixed"


def test_classify_doc():
    assert intent.classify("Z8 拍星空怎么设置") == "doc"


def test_advice_with_parameter_word_is_doc():
    assert intent.classify("Z8 拍银河时快门和对焦怎么设") == "doc"


def test_classify_out_of_scope():
    assert intent.classify("索尼A7M4 怎么样") == "out_of_scope"


def test_pipeline_spec_has_trace_and_route():
    ans = pipeline.handle("Z8 多少像素")
    assert ans.route == "spec"
    assert ans.refused is False
    assert ans.trace_id


def test_pipeline_out_of_scope_refused():
    ans = pipeline.handle("索尼A7M4 怎么样")
    assert ans.route == "out_of_scope"
    assert ans.refused is True


def test_pipeline_spec_not_fabricated():
    from app.spec import repository

    ans = pipeline.handle("Z9 有效像素是多少")
    assert repository.get_param("z9", "effective_pixels") in ans.text
