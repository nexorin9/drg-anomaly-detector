# 院内 DRG 分组异常检测器

## 项目概述

本工具用于检测院内 DRG 分组与标准权重的系统性偏差，帮助医保办快速识别异常病例并生成台账供核查。

## 核心功能

- **数据模拟层**：生成符合院内偏好基线的模拟住院病例数据
- **偏好建模引擎**：建立每个 DRG 病组的院内实际分组分布模型
- **异常检测层**：基于多级阈值规则和 IQR 统计方法检测异常病例
- **归因说明生成器**：为异常病例生成中文归因说明（规则引擎，可选 LLM 润色）
- **报表生成**：支持台账表格、CSV、Excel 多格式导出

## 技术栈

- Python 3.10+
- pandas、pyyaml、rich、openpyxl
- scikit-learn（可选 IsolationForest）
- FastAPI（可选 API 层）

## 目录结构

```
drg-anomaly-detector/
├── README.md
├── buymeacoffee.png
├── .gitignore
├── requirements.txt
├── config.yaml.example
├── data/
│   ├── standard_rw.yaml       # CHS-DRG 标准权重参考
│   ├── departments.json       # 科室代码映射
│   ├── hospital_baseline.json # 院内偏好基线
│   └── mock_cases.jsonl       # 模拟病例数据
├── src/
│   ├── data_generator.py     # 数据生成器
│   ├── preference_model.py    # 偏好建模引擎
│   ├── anomaly_detector.py    # 异常检测引擎
│   ├── explanation_generator.py # 归因说明生成
│   ├── report_formatter.py    # 报表格式化
│   ├── config_loader.py       # 配置加载器
│   ├── storage.py             # 数据持久化
│   ├── logger.py              # 日志模块
│   ├── visualizer.py          # 可视化模块
│   └── main.py                # CLI 主入口
└── tests/
    ├── test_data_generator.py
    ├── test_preference_model.py
    └── test_anomaly_detector.py
```

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 生成模拟数据

```bash
python src/main.py --generate-data
```

### 执行异常检测

```bash
python src/main.py --run-check
python src/main.py --run-check --threshold 0.20 --output-format table
python src/main.py --run-check --output-format csv --output results.csv
```

### 查看帮助

```bash
python src/main.py --help
```

## 配置说明

编辑 `config.yaml.example` 并重命名为 `config.yaml`：

```yaml
threshold_mild: 0.10      # 轻度异常阈值
threshold_moderate: 0.20   # 中度异常阈值
threshold_severe: 0.35     # 重度异常阈值
output_format: table       # 输出格式：table/csv/json
llm_enabled: false        # 是否启用 LLM 归因（默认关闭）
llm_api_key: ""            # LLM API Key
```

## DRG 异常检测逻辑

| 偏差方向 | 偏差幅度 | 可能原因 | 建议操作 |
|---------|---------|---------|---------|
| 偏高 | > 15% | 可能存在高套分组 | 重点核查主诊断与操作 |
| 偏低 | > -10% | 可能存在低码高编 | 检查是否存在编码降级 |

## 输出示例

```
============== DRG 分组异常检测报告 ==============
总病例数: 500 | 异常病例: 75 (15.0%)
----------------------------------------
异常等级分布:
  轻度 (10-20%): 30 (6.0%)
  中度 (20-35%): 30 (6.0%)
  重度 (>35%):   15 (3.0%)
----------------------------------------
异常类型分布:
  高套分组 (偏高): 45 (60.0%)
  低码高编 (偏低): 30 (40.0%)
----------------------------------------
按科室异常率TOP3:
  心内科: 22.5%
  骨科: 18.0%
  呼吸科: 15.0%
```

---

## 支持作者

如果您觉得这个项目对您有帮助，欢迎打赏支持！
Wechat:gdgdmp
![Buy Me a Coffee](buymeacoffee.png)

**Buy me a coffee (crypto)**

| 币种 | 地址 |
|------|------|
| BTC | `bc1qc0f5tv577z7yt59tw8sqaq3tey98xehy32frzd` |
| ETH / USDT | `0x3b7b6c47491e4778157f0756102f134d05070704` |
| SOL | `6Xuk373zc6x6XWcAAuqvbWW92zabJdCmN3CSwpsVM6sd` |