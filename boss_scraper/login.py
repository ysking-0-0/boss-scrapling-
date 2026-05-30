"""
登录模块：支持 Cookie 注入和扫码登录
"""
import sys
import io
import json
import time
import re

sys.path.insert(0, "")
from scrapling.fetchers import StealthySession


def load_cookies_from_file(path: str) -> list:
    """从 EditThisCookie 导出的 JSON 文件加载 Cookie"""
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    # 标准化为 Playwright 格式
    cookies = []
    for c in raw:
        cookies.append({
            "name": c["name"],
            "value": c["value"],
            "domain": c.get("domain", ".zhipin.com"),
            "path": c.get("path", "/"),
        })
    return cookies


def load_cookies_from_list(raw: list) -> list:
    """从列表加载 Cookie"""
    cookies = []
    for c in raw:
        cookies.append({
            "name": c.get("name", ""),
            "value": c.get("value", ""),
            "domain": c.get("domain", ".zhipin.com"),
            "path": c.get("path", "/"),
        })
    return cookies


def qrcode_login(timeout: int = 180, headless: bool = True) -> list:
    """
    扫码登录 BOSS直聘

    Args:
        timeout: 等待扫码的超时秒数
        headless: 是否无头模式（False 可看到浏览器窗口）

    Returns:
        list: Playwright 格式的 Cookie 列表
    """
    LOGIN_URL = "https://www.zhipin.com/web/user/?ka=header-login"

    print("=" * 60)
    print("  BOSS直聘 扫码登录")
    print("=" * 60)
    print()

    with StealthySession(
        headless=headless,
        solve_cloudflare=True,
        load_dom=False,
        network_idle=False,
        timeout=30000,
        wait=2000,
        google_search=True,
    ) as session:

        def login_flow(page):
            # 等待渲染
            page.wait_for_timeout(3000)

            # 切换到微信扫码登录
            print("[1] 切换到微信扫码登录...")
            try:
                for sel in ["text=微信登录", "text=微信扫码", 'span:has-text("微信")']:
                    el = page.locator(sel).first
                    if el.count() > 0:
                        el.click()
                        print(f"    点击了: {sel}")
                        page.wait_for_timeout(3000)
                        break
            except Exception as e:
                print(f"    切换tab出错: {e}")

            # 截图二维码
            page.screenshot(path="boss_qrcode.png", full_page=True)
            print("[2] 二维码截图已保存: boss_qrcode.png")
            print()
            print(f"  📱 请用 BOSS直聘 APP 扫描 boss_qrcode.png 中的二维码")
            print(f"  ⏳ 等待扫码（超时 {timeout} 秒）...")
            print()

            # 轮询检测登录
            for i in range(timeout):
                time.sleep(1)
                try:
                    cookies = page.context.cookies()
                    for c in cookies:
                        if c.get("name") == "zp_at" and c.get("value", ""):
                            print(f"\n  ✅ 检测到登录成功！")
                            return
                except:
                    pass

                if i % 15 == 14:
                    print(f"    等待中... {i + 1}s / {timeout}s")

            print(f"\n  ⚠️ 扫码超时（{timeout}秒）")

        page = session.fetch(LOGIN_URL, page_action=login_flow)

        # 提取核心 Cookie
        print("\n[3] 提取 Cookie...")
        all_cookies = session.context.cookies()

        important_names = [
            "zp_at", "wt2", "__zp_stoken__", "__a", "__c",
            "__g", "bst", "wbg", "lastCity", "__l",
        ]
        core_cookies = []
        for c in all_cookies:
            if c["name"] in important_names and c.get("value"):
                core_cookies.append({
                    "name": c["name"],
                    "value": c["value"],
                    "domain": c.get("domain", ".zhipin.com"),
                    "path": c.get("path", "/"),
                })
                print(f"    ✅ {c['name']}")

        # 保存
        if any(c["name"] == "zp_at" for c in core_cookies):
            with open("boss_cookies.json", "w", encoding="utf-8") as f:
                json.dump(core_cookies, f, ensure_ascii=False, indent=2)
            print(f"\n  ✅ Cookie 已保存到 boss_cookies.json")
            return core_cookies
        else:
            print(f"\n  ❌ 未获取到登录 Cookie")
            return []


if __name__ == "__main__":
    qrcode_login()
