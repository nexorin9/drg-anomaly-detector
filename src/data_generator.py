"""模拟数据生成器 - 住院病例基础信息生成

生成匿名化的模拟住院病例数据，支持按科室分层抽样。
"""

import json
import random
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional

# 姓氏库（用于生成匿名姓名）
SURNAMES = [
    "王", "李", "张", "刘", "陈", "杨", "赵", "黄", "周", "吴",
    "徐", "孙", "胡", "朱", "高", "林", "何", "郭", "马", "罗",
    "梁", "宋", "郑", "谢", "韩", "唐", "冯", "于", "董", "萧",
    "程", "曹", "袁", "邓", "许", "傅", "沈", "曾", "彭", "吕",
    "苏", "卢", "蒋", "蔡", "贾", "丁", "魏", "薛", "叶", "阎",
]

# 名字库（用于生成匿名姓名）
GIVEN_NAMES = [
    "伟", "芳", "娜", "秀英", "敏", "静", "丽", "强", "磊", "军",
    "洋", "勇", "艳", "杰", "涛", "明", "超", "秀兰", "霞", "平",
    "刚", "桂英", "建华", "建国", "玲", "小刚", "志强", "辉", "鹏", "飞",
]


def get_project_root() -> Path:
    """获取项目根目录"""
    return Path(__file__).parent.parent


def load_departments() -> List[Dict]:
    """加载科室数据"""
    from data_loader import load_departments as _load
    return _load()


def generate_anonymous_name() -> str:
    """生成匿名姓名

    Returns:
        str: 匿名化姓名（姓氏+名字）
    """
    surname = random.choice(SURNAMES)
    given_name = random.choice(GIVEN_NAMES)
    return f"{surname}{given_name}"


def generate_patient_id(index: int) -> str:
    """生成住院号

    Args:
        index: 序号

    Returns:
        str: 住院号（如 "ZY20240001"）
    """
    year = datetime.now().year
    return f"ZY{year}{index:05d}"


def generate_date(
    start_date: datetime,
    end_date: datetime
) -> datetime:
    """在指定范围内生成随机日期

    Args:
        start_date: 开始日期
        end_date: 结束日期

    Returns:
        datetime: 随机日期
    """
    delta = end_date - start_date
    random_days = random.randint(0, delta.days)
    return start_date + timedelta(days=random_days)


def generate_base_case(
    index: int,
    department_pool: List[Dict],
    admission_date_range: tuple,
    max_stay_days: int = 30
) -> Dict:
    """生成单条病例基础信息

    Args:
        index: 病例序号
        department_pool: 科室池
        admission_date_range: 入院日期范围 (start_date, end_date)
        max_stay_days: 最大住院天数

    Returns:
        Dict: 病例基础信息
    """
    # 选择科室（按权重随机）
    dept = random.choice(department_pool)

    # 生成入院日期
    start_date, end_date = admission_date_range
    admission_date = generate_date(start_date, end_date)

    # 生成住院天数（指数分布，偏短）
    stay_days = max(1, min(max_stay_days, int(random.expovariate(0.15))))

    # 计算出院日期
    discharge_date = admission_date + timedelta(days=stay_days)

    # 生成病例基础记录
    case = {
        "patient_id": generate_patient_id(index),
        "name": generate_anonymous_name(),
        "dept_code": dept["dept_code"],
        "dept_name": dept["dept_name"],
        "admission_date": admission_date.strftime("%Y-%m-%d"),
        "discharge_date": discharge_date.strftime("%Y-%m-%d"),
        "stay_days": stay_days,
    }

    return case


def stratified_sampling(
    departments: List[Dict],
    total_count: int,
    min_per_dept: int = 5
) -> List[Dict]:
    """按科室分层抽样

    确保每个科室至少有 min_per_dept 条记录，其余按比例分配。

    Args:
        departments: 科室列表
        total_count: 总病例数
        min_per_dept: 每个科室最少条数

    Returns:
        List[Dict]: 每个科室的抽样数量
    """
    dept_count = len(departments)
    min_total = dept_count * min_per_dept

    if total_count <= min_total:
        # 不足以满足每科室最少，返回平均分配
        return [{"dept": d, "count": total_count // dept_count} for d in departments]

    # 首先给每个科室分配最少量
    allocation = [{"dept": d, "count": min_per_dept} for d in departments]
    remaining = total_count - min_total

    # 按科室类型权重分配剩余数量（内科稍多）
    dept_weights = []
    for dept in departments:
        dept_type = dept.get("dept_type", "")
        if dept_type == "外科":
            dept_weights.append(1.0)
        elif dept_type == "内科":
            dept_weights.append(1.2)
        elif dept_type == "妇产科":
            dept_weights.append(0.8)
        elif dept_type == "儿科":
            dept_weights.append(0.7)
        elif dept_type == "五官科":
            dept_weights.append(0.6)
        elif dept_type == "医技科室":
            dept_weights.append(0.5)
        else:
            dept_weights.append(1.0)

    total_weight = sum(dept_weights)
    for i, alloc in enumerate(allocation):
        extra = int(remaining * dept_weights[i] / total_weight)
        alloc["count"] += extra

    # 调整确保总数正确
    current_total = sum(a["count"] for a in allocation)
    diff = total_count - current_total
    if diff != 0:
        # 按权重最大的科室调整
        max_idx = max(range(len(allocation)), key=lambda i: dept_weights[i])
        allocation[max_idx]["count"] += diff

    return allocation


def generate_cases(
    total_count: int = 500,
    output_path: Optional[str] = None,
    admission_date_range: Optional[tuple] = None
) -> List[Dict]:
    """生成模拟病例数据

    Args:
        total_count: 生成病例总数
        output_path: 输出文件路径（JSON Lines 格式）
        admission_date_range: 入院日期范围，默认为近半年

    Returns:
        List[Dict]: 生成的病例列表
    """
    # 加载科室数据
    departments = load_departments()
    if not departments:
        raise ValueError("未找到科室数据，请先确保 departments.json 存在")

    # 默认日期范围：近6个月
    if admission_date_range is None:
        end_date = datetime.now()
        start_date = end_date - timedelta(days=180)
        admission_date_range = (start_date, end_date)

    # 计算分层抽样
    allocation = stratified_sampling(departments, total_count)

    # 生成病例
    all_cases = []
    case_index = 1

    for alloc in allocation:
        dept = alloc["dept"]
        count = alloc["count"]

        for _ in range(count):
            case = generate_base_case(
                index=case_index,
                department_pool=[dept],  # 单科室池确保抽样到该科室
                admission_date_range=admission_date_range,
                max_stay_days=30
            )
            all_cases.append(case)
            case_index += 1

    # 按住院号排序
    all_cases.sort(key=lambda x: x["patient_id"])

    # 输出到文件
    if output_path:
        output_file = Path(output_path)
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, "w", encoding="utf-8") as f:
            for case in all_cases:
                f.write(json.dumps(case, ensure_ascii=False) + "\n")

    return all_cases


def load_cases_from_file(file_path: str) -> List[Dict]:
    """从 JSON Lines 文件加载病例数据

    Args:
        file_path: 文件路径

    Returns:
        List[Dict]: 病例列表
    """
    cases = []
    with open(file_path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                cases.append(json.loads(line))
    return cases


if __name__ == "__main__":
    print("=== 模拟数据生成器 - 病例基础信息 ===")
    print(f"生成 500 条病例数据...")

    # 生成数据
    cases = generate_cases(
        total_count=500,
        output_path="data/mock_cases.jsonl"
    )

    print(f"成功生成 {len(cases)} 条病例数据")
    print(f"数据已保存到 data/mock_cases.jsonl")

    # 显示样例
    print("\n=== 样例数据（前3条）===")
    for case in cases[:3]:
        print(f"  {case['patient_id']} | {case['name']} | {case['dept_name']} | "
              f"{case['admission_date']} ~ {case['discharge_date']} ({case['stay_days']}天)")

    # 统计科室分布
    dept_stats = {}
    for case in cases:
        dept_name = case["dept_name"]
        dept_stats[dept_name] = dept_stats.get(dept_name, 0) + 1

    print(f"\n=== 科室分布（共 {len(dept_stats)} 个科室）===")
    for dept_name, count in sorted(dept_stats.items(), key=lambda x: -x[1]):
        print(f"  {dept_name}: {count} 条")