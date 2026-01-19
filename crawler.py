import asyncio
import json
import os
import random
import sys
from playwright.async_api import async_playwright
from playwright_stealth import Stealth
from tqdm.asyncio import tqdm

# --- 核心配置 ---
BASE_URL = "https://skillsmp.com/api/skills"
LIMIT = 100
CONCURRENT_TASKS = 1
OUTPUT_FILE = "/Users/mac/.shared/skillsmp/skills_data.jsonl"
TOTAL_SKILLS = 71577
TOTAL_PAGES = (TOTAL_SKILLS // LIMIT) + 1

async def get_page_data(context, page_idx, pbar):
    url = f"{BASE_URL}?page={page_idx}&limit={LIMIT}&sortBy=stars&marketplaceOnly=false&source=home"
    page = await context.new_page()
    await Stealth().apply_stealth_async(page)
    
    # 特别针对 Cloudflare 伪造 Headers
    await page.set_extra_http_headers({
        "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
        "Accept": "application/json, text/plain, */*",
        "Referer": "https://skillsmp.com/",
        "Sec-Ch-Ua": '"Chromium";v="124", "Google Chrome";v="124", "Not-A.Brand";v="99"',
        "Sec-Ch-Ua-Mobile": "?0",
        "Sec-Ch-Ua-Platform": '"macOS"',
    })
    
    retries = 3
    while retries > 0:
        try:
            # 模拟随机阅读/翻页延迟
            delay = random.uniform(5, 12)
            await asyncio.sleep(delay)
            
            # 捕获 API 响应，这种方法比 innerText 更准确
            async with page.expect_response(lambda r: BASE_URL in r.url and r.status == 200, timeout=60000) as response_info:
                await page.goto(url, wait_until="networkidle", timeout=60000)
                response = await response_info.value
                data = await response.json()
                
                skills = data.get("skills", [])
                if skills:
                    with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
                        for skill in skills:
                            f.write(json.dumps(skill, ensure_ascii=False) + "\n")
                    
                    pbar.update(1)
                    await page.close()
                    return True
                
        except Exception as e:
            # 如果加载太慢或被挑战，尝试在页面停留
            # print(f"Page {page_idx} Error: {str(e)[:50]}")
            pass
        
        retries -= 1
        await asyncio.sleep(10) # 失败后休息
        
    await page.close()
    return False

async def main():
    start_page = 1
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, 'r') as f:
            lines = sum(1 for _ in f)
        start_page = (lines // LIMIT) + 1
        print(f"[*] 继续爬取: 第 {start_page} 页")

    async with async_playwright() as p:
        # 针对 Mac 环境优化的启动参数
        browser = await p.chromium.launch(
            headless=True, # 默认先尝试 Headless
            args=[
                "--disable-blink-features=AutomationControlled",
                "--no-sandbox",
                "--disable-gpu"
            ]
        )
        
        context = await browser.new_context(
            viewport={'width': 1920, 'height': 1080}
        )
        
        # 1. 关键：首先访问主页以获得 Cookie
        # 并且我们要模拟真实的点击/滑动，让 Cloudflare AI 认为我们是真人
        print("[*] 正在绕过 Cloudflare 安全检测，请稍候...")
        warm_page = await context.new_page()
        await Stealth().apply_stealth_async(warm_page)
        
        await warm_page.goto("https://skillsmp.com/", wait_until="networkidle")
        await asyncio.sleep(8)
        
        # 模拟真人滑动
        for _ in range(3):
            await warm_page.mouse.wheel(0, random.randint(300, 700))
            await asyncio.sleep(random.uniform(1, 2))
        
        await warm_page.close()
        print("[*] 验证完成，开始同步数据...")

        pbar = tqdm(total=TOTAL_PAGES, initial=start_page-1, desc="抓取进度", unit="页", file=sys.stdout)

        # 线性采集，保持长连接稳定性
        for p_idx in range(start_page, TOTAL_PAGES + 1):
            await get_page_data(context, p_idx, pbar)
            
            # 定期深度休息
            if p_idx % 15 == 0:
                await asyncio.sleep(random.randint(20, 45))

        await browser.close()
        print("\n[√] 爬取结束。数据已保存。")

if __name__ == "__main__":
    asyncio.run(main())
