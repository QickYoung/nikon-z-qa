"""M2 验收：20 条参数问句解析正确率（模型 + 参数键），外加拒答/超范围行为。"""

import pytest

from app.spec import answerer, parser

# (问句, 期望 model_id, 期望 param_key)
CASES = [
    ("Z8 多少像素", "z8", "effective_pixels"),
    ("Z9 有效像素是多少", "z9", "effective_pixels"),
    ("Z6III 的连拍速度", "z6iii", "burst"),
    ("Z5II 用什么电池", "z5ii", "battery"),
    ("Z50II 重量多少", "z50ii", "weight"),
    ("Z8 的视频规格", "z8", "video_max"),
    ("Z9 对焦点数", "z9", "af_points"),
    ("Z6III 传感器尺寸", "z6iii", "sensor_size"),
    ("Z8 的处理器", "z8", "processor"),
    ("Z5II 防抖吗", "z5ii", "ibis"),
    ("Z50II 有内置闪光灯吗", "z50ii", "built_in_flash"),
    ("Z9 存储卡槽", "z9", "media"),
    ("Z8 快门速度", "z8", "shutter"),
    ("Z6III 取景器", "z6iii", "evf"),
    ("Z5II 屏幕", "z5ii", "lcd"),
    ("Z8 工作温度", "z8", "operating_temp"),
    ("Z9 是否支持RAW视频", "z9", "video_raw"),
    ("Z8 适合拍什么", "z8", "best_for"),
    ("Z 24-120 f4 的滤镜口径", "z_24_120_f4_s", "filter_size"),
    ("Z 50mm f/1.8 S 的最近对焦距离", "z_50_f1_8_s", "min_focus_distance"),
]


@pytest.mark.parametrize("query,model,key", CASES)
def test_parse(query, model, key):
    p = parser.parse(query)
    assert p.model_id == model, f"[{query}] model 期望 {model} 实得 {p.model_id}"
    assert p.param_key == key, f"[{query}] key 期望 {key} 实得 {p.param_key}"


def test_parse_accuracy_at_least_18():
    ok = 0
    for query, model, key in CASES:
        p = parser.parse(query)
        if p.model_id == model and p.param_key == key:
            ok += 1
    assert ok >= 18, f"解析正确 {ok}/20，未达 18 阈值"


def test_out_of_scope_model_returns_none():
    # 非尼康机型 -> 参数通道不接，交给上层超范围拒答
    assert parser.detect_model("索尼A7M4 多少像素") is None
    assert answerer.answer("索尼A7M4 多少像素") is None


def test_missing_field_refused_not_fabricated():
    # Z50II 是机身，没有镜头"镜头防抖"参数 -> 应拒答而非编造
    ans = answerer.answer("Z50II 镜头防抖")
    assert ans is not None
    assert ans.refused is True


def test_battery_life_is_not_confused_with_battery_model():
    p = parser.parse("Z8 续航多久")
    assert p.param_key == "battery_life"
    ans = answerer.answer("Z8 续航多久")
    assert ans is not None
    assert ans.refused is True
    assert "EN-EL15c" not in ans.text


def test_answer_value_matches_db():
    # 答案里的数值必须与库中一致（零编造）
    from app.spec import repository

    ans = answerer.answer("Z8 多少像素")
    assert ans is not None and not ans.refused
    assert repository.get_param("z8", "effective_pixels") in ans.text
