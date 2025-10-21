#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
重命名和整理训练数据集文件
"""

import os
import sys
import shutil
from pathlib import Path

# 设置Windows控制台支持UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')

def rename_and_organize():
    """重命名文件并移动到训练目录"""

    # 源目录和目标目录
    source_dir = Path(".")
    target_dir = Path("train_data/20_gufeng")

    # 确保目标目录存在
    target_dir.mkdir(parents=True, exist_ok=True)

    # 获取所有图片文件（按时间戳排序）
    jpg_files = sorted([f for f in source_dir.glob("2025_10_7_*.jpg")])

    if not jpg_files:
        print("❌ 未找到任何图片文件")
        return

    print(f"🔍 找到 {len(jpg_files)} 个图片文件")
    print(f"📁 目标目录: {target_dir.absolute()}\n")

    success_count = 0

    for idx, jpg_file in enumerate(jpg_files, start=1):
        # 原始文件名（不含扩展名）
        base_name = jpg_file.stem

        # 对应的txt文件
        txt_file = source_dir / f"{base_name}.txt"

        # 新文件名
        new_jpg_name = f"{idx:03d}.jpg"
        new_txt_name = f"{idx:03d}.txt"

        # 目标路径
        target_jpg = target_dir / new_jpg_name
        target_txt = target_dir / new_txt_name

        try:
            # 检查txt文件是否存在
            if not txt_file.exists():
                print(f"⚠️  警告: {txt_file.name} 不存在，跳过 {jpg_file.name}")
                continue

            # 复制文件到目标目录
            shutil.copy2(jpg_file, target_jpg)
            shutil.copy2(txt_file, target_txt)

            print(f"✅ {jpg_file.name} → {new_jpg_name}")
            print(f"   {txt_file.name} → {new_txt_name}")
            success_count += 1

        except Exception as e:
            print(f"❌ 错误: {jpg_file.name} - {str(e)}")

    print(f"\n{'='*60}")
    print(f"📊 处理完成")
    print(f"{'='*60}")
    print(f"✅ 成功处理: {success_count} 对文件")
    print(f"📁 目标目录: {target_dir.absolute()}")
    print(f"\n目录结构:")
    print(f"train_data/")
    print(f"└── 20_gufeng/")
    print(f"    ├── 001.jpg & 001.txt")
    print(f"    ├── 002.jpg & 002.txt")
    print(f"    ├── ...")
    print(f"    └── {success_count:03d}.jpg & {success_count:03d}.txt")
    print(f"\n🎯 训练参数提示:")
    print(f"   - Image folder: {target_dir.absolute()}")
    print(f"   - 重复次数: 20 (文件夹名 20_gufeng)")
    print(f"   - 图片数量: {success_count}")
    print(f"   - 每个epoch步数: {success_count * 20} / batch_size")

if __name__ == "__main__":
    rename_and_organize()
