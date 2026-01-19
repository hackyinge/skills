import json
import os
from pathlib import Path

# --- 配置 ---
DATA_FILE = "/Users/mac/.shared/skillsmp/skills_data.jsonl"
EXPORT_DIR = "/Users/mac/.shared/skillsmp/antigravity_skills"

def sanitize_name(name):
    """清理非法字符，保留连字符和下划线"""
    return "".join(c for c in name if c.isalnum() or c in (' ', '-', '_')).strip().replace(' ', '-')

def export_to_antigravity_format():
    if not os.path.exists(DATA_FILE):
        print(f"[-] 错误: 未找到数据文件 {DATA_FILE}")
        return

    print(f"[*] 正在将数据转换为标准的 Antigravity Skill 结构...")
    print(f"[*] 目标目录: {EXPORT_DIR}")
    
    count = 0
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                skill_data = json.loads(line)
                
                # 提取核心元数据
                raw_name = skill_data.get('name', 'unknown-skill')
                author = skill_data.get('author', 'anonymous')
                description = skill_data.get('description', 'No description provided.')
                stars = skill_data.get('stars', 0)
                github = skill_data.get('githubUrl', 'None')
                marketplace = skill_data.get('marketplaceUrl', 'None')
                
                # 处理 description，避免 f-string 中的转义字符问题
                clean_desc = description[:200].replace('\n', ' ').replace('\r', ' ')

                # 对名称进行合规化处理
                safe_name = sanitize_name(raw_name).lower()
                safe_author = sanitize_name(author).lower()
                
                # --- 构建标准的 Antigravity Skill 目录结构 ---
                skill_dir = Path(EXPORT_DIR) / safe_author / safe_name
                skill_dir.mkdir(parents=True, exist_ok=True)

                (skill_dir / "examples").mkdir(exist_ok=True)
                (skill_dir / "resources").mkdir(exist_ok=True)

                # --- 写入 SKILL.md ---
                skill_md_path = skill_dir / "SKILL.md"
                with open(skill_md_path, "w", encoding="utf-8") as f_skill:
                    f_skill.write("---\n")
                    f_skill.write(f"name: {safe_name}\n")
                    f_skill.write(f"description: {clean_desc}\n")
                    f_skill.write(f"author: {author}\n")
                    f_skill.write(f"stars: {stars}\n")
                    f_skill.write(f"github: {github}\n")
                    f_skill.write(f"marketplace: {marketplace}\n")
                    f_skill.write(f"tags: [crawled, skillsmp, {safe_author}]\n")
                    f_skill.write("---\n\n")

                    f_skill.write(f"# {raw_name}\n\n")
                    f_skill.write(f"## 概述 (Overview)\n")
                    f_skill.write(f"这是一份专为 Antigravity 系统生成的 Skill 配置文件。\n\n")
                    f_skill.write(f"## 指令 (Instructions)\n")
                    f_skill.write(f"1. **解析意图**：当用户请求关于 `{raw_name}` 相关的任务时，系统应优先参考此配置。\n")
                    f_skill.write(f"2. **执行逻辑**：参考源码实现：{github}\n")
                    
                    f_skill.write(f"\n## 详细描述 (Description)\n")
                    f_skill.write(f"{description}\n")

                count += 1
                if count % 1000 == 0:
                    print(f"[*] 已生成 {count} 个 Antigravity Skills...")

            except Exception:
                continue

    print(f"[√] 转换完成！共生成 {count} 个标准 Skill 目录。")

if __name__ == "__main__":
    export_to_antigravity_format()
