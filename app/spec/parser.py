"""自然语言 -> (机型, 参数键) 解析。纯规则：机型别名表 + 参数同义词表，不调用 LLM。

这是参数通道"零编造"的根：解析只决定"查哪个键"，数值永远来自 SQL。
"""

from __future__ import annotations

import json
from dataclasses import dataclass

from app.spec import repository

# 参数键 -> 中文同义触发词。匹配时取"最长命中"，越具体越优先（如"最小光圈"胜过"光圈"）
PARAM_SYNONYMS: dict[str, list[str]] = {
    "effective_pixels": ["有效像素", "多少像素", "像素数", "像素", "分辨率", "多少万像素", "megapixel"],
    "total_pixels": ["总像素"],
    "sensor_type": ["传感器类型", "传感器"],
    "sensor_size": ["传感器尺寸", "画幅尺寸", "传感器大小", "cmos尺寸", "底多大"],
    "processor": ["影像处理器", "图像处理器", "处理器", "expeed"],
    "iso_still": ["照片iso", "静态iso", "感光度范围", "原生iso", "iso范围", "iso"],
    "iso_video": ["视频iso"],
    "af_points": ["对焦点数", "对焦点", "对焦数量"],
    "af_low_light_ev": ["对焦亮度", "暗光对焦", "对焦ev"],
    "burst": ["连拍速度", "连拍张数", "每秒几张", "连拍"],
    "pre_capture": ["预拍摄", "预拍"],
    "shutter": ["快门速度", "快门范围", "快门"],
    "ibis": ["机身防抖", "五轴防抖", "防抖"],
    "video_max": ["视频规格", "最高视频", "视频分辨率", "视频最高", "能拍什么视频"],
    "video_raw": ["raw视频", "视频raw"],
    "video_codec": ["视频编码", "编码"],
    "evf": ["电子取景器", "取景器", "evf"],
    "lcd": ["触摸屏", "显示屏", "翻转屏", "屏幕", "lcd"],
    "media": ["存储卡", "卡槽", "内存卡", "存储介质"],
    "battery": ["电池型号", "电池"],
    "battery_life": ["电池续航", "续航时间", "续航多久", "拍摄张数", "续航"],
    "weight": ["重量多少", "多少克", "重量"],
    "dimensions": ["机身尺寸", "尺寸", "体积"],
    "operating_temp": ["工作温度", "温度范围"],
    "built_in_flash": ["内置闪光灯", "闪光灯"],
    "best_for": ["适合拍什么", "适合什么", "推荐什么", "适合"],
    "extras": ["gps", "以太网", "网口", "wifi", "wi-fi", "无线网络", "蓝牙"],
    # --- 镜头 ---
    "focal_length": ["焦段范围", "焦距", "焦段"],
    "max_aperture": ["最大光圈", "光圈多大", "多大光圈", "光圈"],
    "min_aperture": ["最小光圈"],
    "lens_structure": ["镜片结构", "几组几片", "镜片"],
    "angle_of_view": ["视角范围", "视角"],
    "min_focus_distance": ["最近对焦距离", "最近对焦", "对焦距离", "最近距离"],
    "max_magnification": ["最大放大倍率", "放大倍率", "复制比率", "放大率"],
    "filter_size": ["滤镜口径", "滤镜尺寸", "口径"],
    "aperture_blades": ["光圈叶片", "叶片数"],
    "coating": ["镀膜", "涂层"],
    "vr": ["镜头防抖", "镜头vr", "vr减震"],
    "af_motor": ["对焦马达", "af马达", "马达"],
    "weather_seal": ["防尘防水滴", "防尘", "防护"],
}

# 参数键 -> 中文标签（作答用）
KEY_LABELS: dict[str, str] = {
    "effective_pixels": "有效像素", "total_pixels": "总像素",
    "sensor_type": "传感器类型", "sensor_size": "传感器尺寸",
    "processor": "影像处理器", "iso_still": "照片感光度范围",
    "iso_video": "视频感光度范围", "af_points": "对焦点数",
    "af_low_light_ev": "暗光对焦能力", "burst": "连拍速度",
    "pre_capture": "预拍摄", "shutter": "快门", "ibis": "机身防抖",
    "video_max": "最高视频规格", "video_raw": "RAW 视频", "video_codec": "视频编码",
    "evf": "取景器", "lcd": "显示屏", "media": "存储卡槽", "battery": "电池",
    "weight": "重量", "dimensions": "尺寸", "operating_temp": "工作温度",
    "battery_life": "电池续航",
    "built_in_flash": "内置闪光灯", "best_for": "适用场景", "extras": "其他功能",
    "focal_length": "焦距", "max_aperture": "最大光圈", "min_aperture": "最小光圈",
    "lens_structure": "镜片结构", "angle_of_view": "视角",
    "min_focus_distance": "最近对焦距离", "max_magnification": "最大放大倍率",
    "filter_size": "滤镜尺寸", "aperture_blades": "光圈叶片", "coating": "镀膜",
    "vr": "镜头防抖", "af_motor": "对焦马达", "weather_seal": "防尘防水滴",
}


@dataclass
class ParsedQuery:
    model_id: str | None
    param_key: str | None


def detect_model(query: str) -> str | None:
    """在问句里找出机型：遍历所有别名/型号，取最长命中，避免 Z5 误伤 Z50。"""
    q = query.lower()
    qn = q.replace(" ", "")
    best_id: str | None = None
    best_len = 0
    for p in repository.list_models():
        candidates = [p["model_id"], p["name"], *json.loads(p["aliases"] or "[]")]
        for c in candidates:
            cl = str(c).lower()
            cln = cl.replace(" ", "")
            if not cln:
                continue
            if (cl in q or cln in qn) and len(cln) > best_len:
                best_id, best_len = p["model_id"], len(cln)
    return best_id


def detect_param(query: str) -> str | None:
    """在问句里找出要查的参数键：取最长命中。"""
    q = query.lower()
    best_key: str | None = None
    best_len = 0
    for key, syns in PARAM_SYNONYMS.items():
        for syn in syns:
            if syn in q and len(syn) > best_len:
                best_key, best_len = key, len(syn)
    return best_key


def parse(query: str) -> ParsedQuery:
    return ParsedQuery(model_id=detect_model(query), param_key=detect_param(query))
