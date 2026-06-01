import csv
import os
from datetime import datetime

DATA_DIR = "."
WEIGHT_FILE = os.path.join(DATA_DIR, "weight_log.csv")
DIET_FILE = os.path.join(DATA_DIR, "diet_log.csv")

# 初始化CSV文件，确保有表头
if not os.path.exists(WEIGHT_FILE):
    with open(WEIGHT_FILE, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow(["date", "weight"])

if not os.path.exists(DIET_FILE):
    with open(DIET_FILE, 'w', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow(["date", "time", "food_name", "estimated_calories"])

def record_weight(weight: float) -> str:
    """
    专门记录用户每天体重的工具。
    参数 weight: 用户称重数字，单位kg，例如 95.2
    """
    today = datetime.now().strftime("%Y-%m-%d")
    with open(WEIGHT_FILE, 'a', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow([today, weight])
    return f"【成功记录】日期: {today}, 体重: {weight}kg。数据已安全存入本地健康档案。"

def record_diet(food_name: str, estimated_calories: int) -> str:
    """
    专门记录用户饮食内容和预估热量的工具。
    参数 food_name: 食物名称描述
    参数 estimated_calories: 预估的热量大卡数(kcal)
    """
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    current_time = now.strftime("%H:%M:%S")
    with open(DIET_FILE, 'a', newline='', encoding='utf-8') as f:
        csv.writer(f).writerow([today, current_time, food_name, estimated_calories])
    return f"【成功记录】已录入今日饮食：{food_name}，预估热量：{estimated_calories} kcal。"
