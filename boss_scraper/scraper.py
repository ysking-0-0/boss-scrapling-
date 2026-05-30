"""
核心抓取引擎：搜索 + 详情页提取
"""
import sys
import json
import re
import time
from typing import Optional
from urllib.parse import quote

sys.path.insert(0, "")
from scrapling.fetchers import StealthySession

from .utils import is_relevant_job, detect_weekend, get_city_code
from .login import load_cookies_from_file, load_cookies_from_list


class BossScraper:
    """BOSS直聘抓取器"""

    def __init__(
        self,
        cookies: Optional[str | list] = None,
        headless: bool = True,
        search_delay: int = 5,
        detail_delay: int = 5,
        city_delay: int = 8,
    ):
        """
        Args:
            cookies: Cookie 文件路径 或 Cookie 列表
            headless: 是否无头模式
            search_delay: 搜索请求间隔（秒）
            detail_delay: 详情页请求间隔（秒）
            city_delay: 城市切换间隔（秒）
        """
        self.headless = headless
        self.search_delay = search_delay
        self.detail_delay = detail_delay
        self.city_delay = city_delay

        # 加载 Cookie
        if isinstance(cookies, str):
            self.cookies = load_cookies_from_file(cookies)
        elif isinstance(cookies, list):
            self.cookies = load_cookies_from_list(cookies)
        else:
            self.cookies = []

    def search(
        self,
        keywords: list[str],
        cities: dict[str, str],
        fetch_details: bool = True,
        filter_online: bool = True,
        filter_relevant: bool = True,
    ) -> list[dict]:
        """
        搜索职位

        Args:
            keywords: 搜索关键词列表
            cities: 城市字典 {"深圳": "101280600", ...}
            fetch_details: 是否获取详情页（福利+JD）
            filter_online: 是否只保留 Boss 在线的岗位
            filter_relevant: 是否过滤假阳性岗位

        Returns:
            list[dict]: 职位信息列表
        """
        all_jobs = []
        seen_ids = set()

        if not self.cookies:
            raise ValueError("未设置 Cookie，请先通过 Cookie 或扫码登录")

        print("=" * 60)
        print("  Boss-Scrapling 开始抓取")
        print(f"  关键词: {', '.join(keywords)}")
        print(f"  城市: {', '.join(cities.keys())}")
        print("=" * 60)
        print()

        with StealthySession(
            headless=self.headless,
            solve_cloudflare=True,
            load_dom=True,
            network_idle=False,
            timeout=60000,
            wait=10000,
            google_search=True,
            cookies=self.cookies,
            capture_xhr="wapi/zpgeek/search/joblist.json",
        ) as session:

            # Phase 1: 搜索
            for city_name, city_code in cities.items():
                for keyword in keywords:
                    url = (
                        f"https://www.zhipin.com/web/geek/job"
                        f"?query={quote(keyword)}&city={city_code}&page=1"
                    )
                    print(f"[搜索] {city_name} '{keyword}' ... ", end="", flush=True)

                    try:
                        page = session.fetch(url)
                    except Exception as e:
                        print(f"❌ {e}")
                        time.sleep(self.search_delay)
                        continue

                    count = 0
                    for xhr in page.captured_xhr:
                        if "joblist.json" not in xhr.url:
                            continue
                        try:
                            data = json.loads(xhr.body)
                            for j in data.get("zpData", {}).get("jobList", []):
                                jid = j.get("encryptJobId", "")
                                if jid and jid not in seen_ids:
                                    seen_ids.add(jid)
                                    job = {
                                        "title": j.get("jobName", ""),
                                        "salary": j.get("salaryDesc", ""),
                                        "company": j.get("brandName", ""),
                                        "company_stage": j.get("brandStageName", ""),
                                        "company_scale": j.get("brandScaleName", ""),
                                        "company_industry": j.get("brandIndustry", ""),
                                        "district": j.get("areaDistrict", ""),
                                        "business_district": j.get("businessDistrict", ""),
                                        "experience": j.get("jobExperience", ""),
                                        "education": j.get("jobDegree", ""),
                                        "skills": j.get("skills", []),
                                        "encrypt_job_id": jid,
                                        "boss_name": j.get("bossName", ""),
                                        "boss_title": j.get("bossTitle", ""),
                                        "boss_online": j.get("bossOnline", False),
                                        "city": city_name,
                                        "keyword": keyword,
                                        "url": f"https://www.zhipin.com/job_detail/{jid}.html",
                                    }
                                    all_jobs.append(job)
                                    count += 1
                        except Exception as e:
                            print(f"(parse err: {e})", end="")

                    print(f"{count} 个")
                    time.sleep(self.search_delay)

                time.sleep(self.city_delay)

        # 过滤
        if filter_online:
            all_jobs = [j for j in all_jobs if j.get("boss_online")]
        if filter_relevant:
            all_jobs = [j for j in all_jobs if is_relevant_job(j.get("title", ""))]

        print(f"\n  过滤后: {len(all_jobs)} 个岗位")

        # Phase 2: 详情页
        if fetch_details and all_jobs:
            print(f"\n  获取详情页（间隔 {self.detail_delay}s）...")
            self._fetch_details(all_jobs)

        # 添加双休判断
        for job in all_jobs:
            wf = job.get("detail", {}).get("welfare", "")
            job["weekend"] = detect_weekend(wf)

        return all_jobs

    def _fetch_details(self, jobs: list[dict]):
        """获取职位详情（福利 + JD）"""
        with StealthySession(
            headless=self.headless,
            solve_cloudflare=True,
            load_dom=True,
            network_idle=False,
            timeout=60000,
            wait=8000,
            google_search=True,
            cookies=self.cookies,
        ) as session:

            for i, job in enumerate(jobs):
                jid = job["encrypt_job_id"]
                detail_url = f"https://www.zhipin.com/job_detail/{jid}.html"

                try:
                    dp = session.fetch(
                        detail_url,
                        google_search=False,
                        extra_headers={
                            "Referer": "https://www.zhipin.com/web/geek/job"
                        },
                    )
                    job["detail"] = self._parse_detail(dp.html_content)
                except Exception as e:
                    job["detail"] = {"error": str(e)}

                # 进度显示
                wf = job["detail"].get("welfare", "")
                jd_len = len(job["detail"].get("job_description", ""))
                weekend = detect_weekend(wf) if wf else "?"
                print(f"  [{i+1}/{len(jobs)}] {job['title'][:25]:25s} | "
                      f"福利={len(wf)}字 | JD={jd_len}字 | {weekend}")

                if i < len(jobs) - 1:
                    time.sleep(self.detail_delay)

    @staticmethod
    def _parse_detail(html: str) -> dict:
        """从详情页 HTML 提取数据"""
        result = {}

        # 1. JSON-LD（福利）
        m = re.search(
            r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>',
            html, re.DOTALL,
        )
        if m:
            try:
                ld = json.loads(m.group(1))
                desc = ld.get("description", "")
                result["ld_description"] = desc
                for part in desc.split("，"):
                    part = part.strip()
                    if "：" in part:
                        k, v = part.split("：", 1)
                        k = k.strip()
                        if k == "薪资":
                            result["salary_ld"] = v.strip()
                        elif k == "地点":
                            result["location_ld"] = v.strip()
                        elif k == "要求":
                            result["experience_ld"] = v.strip()
                        elif k == "学历":
                            result["education_ld"] = v.strip()
                        elif k == "福利":
                            result["welfare"] = v.strip()
                    elif "在线" in part or "活跃" in part:
                        result["boss_status"] = part.strip()
            except (json.JSONDecodeError, KeyError):
                pass

        # 2. _jobInfo（职位名）
        m2 = re.search(r"var _jobInfo\s*=\s*(\{.*?\});", html, re.DOTALL)
        if m2:
            js = m2.group(1)
            for field in ["job_name", "job_salary", "company"]:
                fm = re.search(rf"{field}\s*:\s*'([^']*)'", js)
                if fm:
                    result[field] = fm.group(1)

        # 3. job-sec-text（工作描述）
        desc_parts = []
        for m3 in re.finditer(
            r'<div class="job-sec-text">(.*?)</div>', html, re.DOTALL
        ):
            text = re.sub(r"<[^>]+>", "", m3.group(1))
            text = re.sub(r"&nbsp;", " ", text)
            text = re.sub(r"\s+", " ", text).strip()
            if text:
                desc_parts.append(text)
        if desc_parts:
            result["job_description"] = "\n".join(desc_parts)

        return result

    @staticmethod
    def to_json(jobs: list[dict], path: str):
        """保存为 JSON"""
        with open(path, "w", encoding="utf-8") as f:
            json.dump(jobs, f, ensure_ascii=False, indent=2)
        print(f"  ✅ JSON → {path}")

    @staticmethod
    def to_markdown(jobs: list[dict], path: str):
        """保存为 Markdown 表格"""
        md = "# BOSS直聘 招聘信息\n\n"
        md += f"> 共 {len(jobs)} 个岗位 | 抓取时间: {time.strftime('%Y-%m-%d %H:%M')}\n\n"

        md += (
            "| # | 城市 | 岗位 | 公司 | 规模 | 薪资 | 经验 | 学历 |"
            " 双休 | 福利 |\n"
        )
        md += (
            "|---|------|------|------|------|------|------|------|"
            "------|------|\n"
        )

        for i, job in enumerate(jobs):
            d = job.get("detail", {})
            wf = d.get("welfare", "") or "-"
            wd = job.get("weekend", "?").replace(" ✅", "").replace(" ⚠️", "").replace(" ❌", "")
            title = d.get("job_name", job["title"])[:18]
            company = job["company"][:10]
            scale = job.get("company_scale", "")[:8]
            salary = job.get("salary", "") or "-"
            exp = job.get("experience", "")[:6]
            edu = job.get("education", "")[:4]
            wf_short = wf[:40]

            md += (
                f"| {i+1} | {job['city']} | {title} | {company} | {scale} |"
                f" {salary} | {exp} | {edu} | {wd[:5]} | {wf_short} |\n"
            )

        with open(path, "w", encoding="utf-8") as f:
            f.write(md)
        print(f"  ✅ Markdown → {path}")


if __name__ == "__main__":
    # 简单自检
    scraper = BossScraper()
    print("BossScraper v1.0.0")
    print(f"  Cookie 已加载: {len(scraper.cookies) > 0}")
