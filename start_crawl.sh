#!/bin/bash
# 一键启动脚本

DIR="/Users/mac/skills"
cd "$DIR"

echo "==== 🚀 正在创建/激活虚拟环境 ===="
if [ ! -d "venv" ]; then
    python3 -m venv venv
fi
source venv/bin/activate

echo "==== 📦 正在检查并安装依赖 ===="
pip install -r requirements.txt --quiet
playwright install chromium

echo "==== 🕷️ 开始爬取数据 (进度实时显示) ===="
# 启动爬虫
python3 crawler.py

echo "==== 📊 正在导出标准 Antigravity Skills 库 ===="
python3 export_library.py

echo "==== ✅ 全部任务完成！ ===="
ls -R /Users/mac/.shared/skillsmp/antigravity_skills | head -n 30
