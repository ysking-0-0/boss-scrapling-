"""
工具函数：城市代码映射、双休判断、假阳性过滤
"""

# BOSS直聘城市代码对照表（常用城市）
CITY_CODES = {
    "深圳": "101280600",
    "广州": "101280100",
    "南宁": "101300100",
    "北京": "101010100",
    "上海": "101020100",
    "杭州": "101210100",
    "成都": "101270100",
    "武汉": "101200100",
    "南京": "101190100",
    "西安": "101110100",
    "重庆": "101040100",
    "厦门": "101230200",
    "长沙": "101250100",
    "苏州": "101190400",
    "天津": "101030100",
    "合肥": "101220100",
    "郑州": "101180100",
    "东莞": "101281600",
    "佛山": "101280800",
    "珠海": "101280700",
}

# 非AI开发岗位的假阳性关键词
FAKE_AI_KEYWORDS = [
    "新媒体", "销售", "剪辑", "运营", "后期",
    "招商", "摄影", "直播", "UI", "UX", "设计",
    "编辑", "文案", "客服", "前台", "行政",
    "会计", "出纳", "司机", "保安", "清洁",
]


def is_relevant_job(title: str) -> bool:
    """过滤假阳性岗位"""
    for kw in FAKE_AI_KEYWORDS:
        if kw in title:
            return False
    return True


def detect_weekend(welfare: str) -> str:
    """从福利字符串判断双休"""
    if not welfare:
        return "未知"
    w = welfare
    if "双休" in w:
        return "双休 ✅"
    if "大小周" in w:
        return "大小周 ⚠️"
    if "单休" in w or "六天" in w or "6天" in w:
        return "单休 ❌"
    if "弹性" in w or "不打卡" in w:
        return "弹性工作"
    return "待确认"


def get_city_code(city_name: str) -> str:
    """获取城市代码，支持模糊匹配"""
    if city_name in CITY_CODES:
        return CITY_CODES[city_name]
    # 尝试模糊匹配
    for name, code in CITY_CODES.items():
        if city_name in name or name in city_name:
            return code
    # 返回原始输入（可能是代码）
    return city_name
