"""
CLI 入口：boss-scrapling 命令行工具

用法:
    # 扫码登录
    python -m boss_scraper login --qrcode

    # 搜索岗位
    python -m boss_scraper search \
        --keywords "AI应用开发工程师" \
        --cities "深圳,广州" \
        --cookies boss_cookies.json \
        --output result
"""
import sys
import json
import argparse

from .scraper import BossScraper
from .login import qrcode_login, load_cookies_from_file
from .utils import get_city_code, CITY_CODES


def cmd_login(args):
    """扫码登录命令"""
    if args.qrcode:
        cookies = qrcode_login(
            timeout=args.timeout,
            headless=not args.show_browser,
        )
        if cookies:
            print("\n✅ 登录成功！Cookie 已保存到 boss_cookies.json")
        else:
            print("\n❌ 登录失败")
            sys.exit(1)


def cmd_search(args):
    """搜索命令"""
    # 加载 Cookie
    if args.cookies:
        cookies = load_cookies_from_file(args.cookies)
    else:
        try:
            cookies = load_cookies_from_file("boss_cookies.json")
        except FileNotFoundError:
            print("❌ 未找到 Cookie 文件！")
            print("  请先运行: python -m boss_scraper login --qrcode")
            print("  或指定: --cookies <文件路径>")
            sys.exit(1)

    # 解析关键词
    keywords = [k.strip() for k in args.keywords.split(",") if k.strip()]

    # 解析城市
    cities = {}
    for city in args.cities.split(","):
        city = city.strip()
        code = get_city_code(city)
        cities[city] = code

    # 执行搜索
    scraper = BossScraper(
        cookies=cookies,
        headless=not args.show_browser,
        search_delay=args.delay,
        detail_delay=args.delay,
    )

    jobs = scraper.search(
        keywords=keywords,
        cities=cities,
        fetch_details=not args.no_details,
        filter_online=True,
    )

    # 输出
    output = args.output or "boss_result"
    scraper.to_json(jobs, f"{output}.json")
    scraper.to_markdown(jobs, f"{output}.md")

    print(f"\n✅ 完成！共 {len(jobs)} 个岗位")
    print(f"   JSON: {output}.json")
    print(f"   MD:   {output}.md")


def cmd_cities(args):
    """列出支持的城市"""
    print("支持的城市代码：\n")
    for name, code in CITY_CODES.items():
        print(f"  {name:8s} → {code}")


def main():
    parser = argparse.ArgumentParser(
        prog="boss-scrapling",
        description="BOSS直聘招聘信息抓取工具",
    )
    sub = parser.add_subparsers(dest="command", help="子命令")

    # login
    p_login = sub.add_parser("login", help="扫码登录获取 Cookie")
    p_login.add_argument("--qrcode", action="store_true", default=True, help="扫码登录")
    p_login.add_argument("--timeout", type=int, default=180, help="扫码超时秒数")
    p_login.add_argument("--show-browser", action="store_true", help="显示浏览器窗口")

    # search
    p_search = sub.add_parser("search", help="搜索岗位")
    p_search.add_argument("--keywords", "-k", required=True, help="搜索关键词（逗号分隔）")
    p_search.add_argument("--cities", "-c", required=True, help="目标城市（逗号分隔）")
    p_search.add_argument("--cookies", "-C", help="Cookie 文件路径（默认 boss_cookies.json）")
    p_search.add_argument("--output", "-o", default="boss_result", help="输出文件名（不含扩展名）")
    p_search.add_argument("--delay", "-d", type=int, default=5, help="请求间隔秒数")
    p_search.add_argument("--no-details", action="store_true", help="不获取详情页")
    p_search.add_argument("--show-browser", action="store_true", help="显示浏览器窗口")

    # cities
    p_cities = sub.add_parser("cities", help="列出支持的城市代码")

    args = parser.parse_args()

    if args.command == "login":
        cmd_login(args)
    elif args.command == "search":
        cmd_search(args)
    elif args.command == "cities":
        cmd_cities(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
