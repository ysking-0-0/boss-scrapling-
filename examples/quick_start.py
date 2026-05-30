"""
快速开始示例
"""
from boss_scraper import BossScraper


def main():
    # ============================================
    # 方式一：使用 Cookie 文件（推荐）
    # ============================================

    scraper = BossScraper(
        cookies="boss_cookies.json",  # EditThisCookie 导出的文件
        headless=True,                # 无头模式（不显示浏览器）
    )

    # 搜索岗位
    jobs = scraper.search(
        keywords=["AI应用开发工程师", "Python后端"],
        cities={
            "深圳": "101280600",
            "广州": "101280100",
        },
        fetch_details=True,  # 获取详情（福利+JD）
    )

    # 输出
    scraper.to_json(jobs, "jobs_result.json")
    scraper.to_markdown(jobs, "jobs_result.md")

    # 打印摘要
    print("\n抓取结果摘要：")
    for job in jobs:
        print(
            f"  [{job['city']}] {job['title'][:25]:25s} | "
            f"{job['company'][:10]:10s} | "
            f"{job['salary']:12s} | "
            f"{job.get('weekend', '?')}"
        )


# ============================================
# 方式二：手动提供 Cookie 列表
# ============================================
def example_with_list():
    cookies = [
        {"name": "zp_at", "value": "YOUR_ZP_AT_VALUE", "domain": ".zhipin.com", "path": "/"},
        {"name": "wt2", "value": "YOUR_WT2_VALUE", "domain": ".zhipin.com", "path": "/"},
        {"name": "__zp_stoken__", "value": "YOUR_STOKEN_VALUE", "domain": ".zhipin.com", "path": "/"},
        {"name": "__a", "value": "YOUR_A_VALUE", "domain": ".zhipin.com", "path": "/"},
        {"name": "__c", "value": "YOUR_C_VALUE", "domain": ".zhipin.com", "path": "/"},
        {"name": "__g", "value": "-", "domain": ".zhipin.com", "path": "/"},
        {"name": "bst", "value": "YOUR_BST_VALUE", "domain": ".zhipin.com", "path": "/"},
        {"name": "wbg", "value": "0", "domain": ".zhipin.com", "path": "/"},
        {"name": "lastCity", "value": "101280600", "domain": ".zhipin.com", "path": "/"},
    ]

    scraper = BossScraper(cookies=cookies)
    jobs = scraper.search(
        keywords=["AI应用开发工程师"],
        cities={"深圳": "101280600"},
        fetch_details=True,
    )
    scraper.to_json(jobs, "jobs.json")


if __name__ == "__main__":
    main()
