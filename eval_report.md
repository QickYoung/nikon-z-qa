# 评测报告

- 样本数：40
- Recall@5（文档/混合检索命中正确文档）：18/18 (100.0%)
- 引用命中率（引用文档属于期望文档）：18/18 (100.0%)
- 拒答准确率（拒答与否判断正确）：40/40 (100.0%)
- 参数准确率（答案含正确参数值）：17/17 (100.0%)
- 延迟 P50：0.01s，P95：0.02s

## 逐题

| # | 问句 | 类型 | 实际route | 拒答 | 耗时s |
| --- | --- | --- | --- | --- | --- |
| 1 | Z8 多少像素 | spec | spec | False | 0.01 |
| 2 | Z9 有效像素是多少 | spec | spec | False | 0.01 |
| 3 | Z6III 连拍速度 | spec | spec | False | 0.01 |
| 4 | Z5II 用什么电池 | spec | spec | False | 0.01 |
| 5 | Z50II 重量多少 | spec | spec | False | 0.01 |
| 6 | Z8 视频规格 | spec | spec | False | 0.01 |
| 7 | Z9 对焦点数 | spec | spec | False | 0.01 |
| 8 | Z6III 传感器尺寸 | spec | spec | False | 0.01 |
| 9 | Z8 处理器 | spec | spec | False | 0.01 |
| 10 | Z5II 防抖吗 | spec | spec | False | 0.01 |
| 11 | Z50II 有内置闪光灯吗 | spec | spec | False | 0.01 |
| 12 | Z8 快门速度 | spec | spec | False | 0.01 |
| 13 | Z8 重量 | spec | spec | False | 0.01 |
| 14 | Z9 存储卡 | spec | spec | False | 0.01 |
| 15 | Z6III 取景器 | spec | spec | False | 0.01 |
| 16 | Z5II 屏幕 | spec | spec | False | 0.01 |
| 17 | Z50II 视频规格 | spec | spec | False | 0.01 |
| 18 | Z8 拍4K60会裁切吗 | doc | mixed | False | 0.79 |
| 19 | Z8 拍星空怎么设置 | doc | doc | False | 0.01 |
| 20 | F卡口镜头能转接到Z机身吗 | doc | doc | False | 0.01 |
| 21 | 增距镜能随便加吗 | doc | doc | False | 0.01 |
| 22 | DX镜头能装全画幅机身吗 | doc | doc | False | 0.01 |
| 23 | 视频用什么编码好 | doc | doc | False | 0.01 |
| 24 | 高码率视频对存储卡有什么要求 | doc | doc | False | 0.01 |
| 25 | 机身防抖和镜头VR怎么协同 | doc | doc | False | 0.01 |
| 26 | 暗光怎么对焦 | doc | doc | False | 0.01 |
| 27 | 三脚架长曝光要关防抖吗 | doc | doc | False | 0.01 |
| 28 | 怎么升级固件 | doc | doc | False | 0.01 |
| 29 | 镜头固件怎么更新 | doc | doc | False | 0.01 |
| 30 | 主体检测怎么用 | doc | doc | False | 0.01 |
| 31 | Z8 配 24-120 拍 4K60 会裁切吗 | mixed | mixed | False | 0.02 |
| 32 | Z9 配 70-200 能转接F卡口吗 | mixed | mixed | False | 0.02 |
| 33 | Z6III 配增距镜拍鸟行不行 | mixed | mixed | False | 0.02 |
| 34 | Z5II 装DX镜头要裁切吗 | mixed | mixed | False | 0.02 |
| 35 | Z50II 配FTZ转接环行吗 | mixed | mixed | False | 0.01 |
| 36 | 索尼A7M4 怎么样 | out_of_scope | out_of_scope | True | 0.01 |
| 37 | 佳能R6 好吗 | out_of_scope | out_of_scope | True | 0.01 |
| 38 | 富士X-T5 参数 | out_of_scope | out_of_scope | True | 0.01 |
| 39 | 松下S5 对比 | out_of_scope | out_of_scope | True | 0.01 |
| 40 | 索尼A7C 值得买吗 | out_of_scope | out_of_scope | True | 0.01 |