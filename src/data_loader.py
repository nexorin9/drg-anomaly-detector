"""DRG 数据加载工具模块

提供 CHS-DRG 标准权重数据的加载和解析功能。
"""

import json
from pathlib import Path
from typing import Dict, List, Optional

import yaml


def get_project_root() -> Path:
    """获取项目根目录（drg-anomaly-detector/）"""
    return Path(__file__).parent.parent


def load_standard_rw() -> List[Dict]:
    """加载标准 DRG 权重数据

    Returns:
        List[Dict]: 包含所有 DRG 病组信息的列表
    """
    data_file = get_project_root() / "data" / "standard_rw.yaml"
    with open(data_file, "r", encoding="utf-8") as f:
        data = yaml.safe_load(f)
    return data.get("drg_weights", [])


def load_departments() -> List[Dict]:
    """加载科室数据

    Returns:
        List[Dict]: 科室代码与名称映射列表
    """
    data_file = get_project_root() / "data" / "departments.json"
    if not data_file.exists():
        return []
    with open(data_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("departments", [])


def get_department_by_code(dept_code: str) -> Optional[Dict]:
    """根据科室代码获取科室信息

    Args:
        dept_code: 科室代码（如 "D001"）

    Returns:
        Optional[Dict]: 科室信息，若未找到返回 None
    """
    depts = load_departments()
    for dept in depts:
        if dept["dept_code"] == dept_code:
            return dept
    return None


def get_department_name_by_code(dept_code: str) -> str:
    """根据科室代码获取科室名称

    Args:
        dept_code: 科室代码

    Returns:
        str: 科室名称，若未找到返回未知
    """
    dept = get_department_by_code(dept_code)
    return dept["dept_name"] if dept else "未知科室"


def get_all_department_codes() -> List[str]:
    """获取所有科室代码列表

    Returns:
        List[str]: 科室代码列表
    """
    depts = load_departments()
    return [dept["dept_code"] for dept in depts]


def get_all_department_names() -> List[str]:
    """获取所有科室名称列表

    Returns:
        List[str]: 科室名称列表
    """
    depts = load_departments()
    return [dept["dept_name"] for dept in depts]


def load_hospital_baseline() -> List[Dict]:
    """加载院内 DRG 分组偏好基线数据

    Returns:
        List[Dict]: 每个病组的院内实际 RW 分布参数
    """
    data_file = get_project_root() / "data" / "hospital_baseline.json"
    if not data_file.exists():
        return []
    with open(data_file, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("baseline", [])


def get_standard_rw_by_code(drg_code: str) -> Optional[float]:
    """根据 DRG 病组代码获取标准 RW 分值

    Args:
        drg_code: DRG 病组代码（如 "AD11"）

    Returns:
        Optional[float]: 标准 RW 分值，若未找到返回 None
    """
    drg_list = load_standard_rw()
    for drg in drg_list:
        if drg["drg_code"] == drg_code:
            return drg["standard_rw"]
    return None


def get_drg_info_by_code(drg_code: str) -> Optional[Dict]:
    """根据 DRG 病组代码获取完整病组信息

    Args:
        drg_code: DRG 病组代码

    Returns:
        Optional[Dict]: 病组完整信息，若未找到返回 None
    """
    drg_list = load_standard_rw()
    for drg in drg_list:
        if drg["drg_code"] == drg_code:
            return drg
    return None


def get_all_drg_codes() -> List[str]:
    """获取所有 DRG 病组代码列表

    Returns:
        List[str]: DRG 病组代码列表
    """
    drg_list = load_standard_rw()
    return [drg["drg_code"] for drg in drg_list]


def get_all_drg_names() -> Dict[str, str]:
    """获取所有 DRG 病组代码与名称映射

    Returns:
        Dict[str, str]: 代码到名称的映射字典
    """
    drg_list = load_standard_rw()
    return {drg["drg_code"]: drg["drg_name"] for drg in drg_list}


if __name__ == "__main__":
    # 测试数据加载
    print("=== 标准 DRG 权重数据加载测试 ===")
    drg_list = load_standard_rw()
    print(f"共加载 {len(drg_list)} 个 DRG 病组")

    # 测试获取单个病组
    test_codes = ["AD11", "AE19", "AH11", "AN19"]
    for code in test_codes:
        rw = get_standard_rw_by_code(code)
        info = get_drg_info_by_code(code)
        if rw and info:
            print(f"  {code} {info['drg_name']}: RW={rw}")

    print("\n=== 全部 DRG 代码 ===")
    codes = get_all_drg_codes()
    print(f"共 {len(codes)} 个病组代码: {codes}")