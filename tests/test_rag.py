"""M5 纯函数验收：引用校验 + 拒答判定（不调用外部 API）。"""

from app.rag import citation, extractive, prompt, refusal


def test_citation_validate():
    text = "Z8 支持 8K[1]，4K120 也可以[2]，这里引用越界[9]。"
    idxs, valid, invalid = citation.validate(text, n_hits=3)
    assert idxs == [1, 2, 9]
    assert valid == [1, 2]
    assert invalid == [9]


def test_refusal_no_hits():
    should, reason = refusal.decide([], "任意", [])
    assert should is True and reason == "no_hits"


def test_refusal_no_citation():
    should, reason = refusal.decide([object()], "没有引用的答案", [])
    assert should is True and reason == "no_citation"


def test_no_refusal_with_citation():
    should, reason = refusal.decide([object()], "有引用[1]", [1])
    assert should is False and reason == ""


def test_prompt_contains_rules_and_numbering():
    class Hit:
        text = "片段内容"

    msgs = prompt.build_messages("问题", [Hit(), Hit()])
    assert msgs[0]["role"] == "system"
    assert "[1]" in msgs[1]["content"] and "[2]" in msgs[1]["content"]


def test_extractive_answer_uses_multiple_hits_with_citations():
    class Hit:
        def __init__(self, text, score):
            self.text = text
            self.score = score

    hits = [
        Hit("# 星空拍摄\n拍星空时应使用三脚架保持稳定。具体参数需结合现场。", 5.0),
        Hit("拍星空可手动对焦到亮星，并适当提高 ISO。", 4.0),
    ]
    text = extractive.answer("Z8 拍星空怎么设置", hits)
    assert "[1]" in text
    assert "[2]" in text
    assert "# 星空拍摄" not in text
    assert "三脚架" in text
    assert "对焦" in text
