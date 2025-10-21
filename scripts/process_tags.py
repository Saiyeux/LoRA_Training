#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LoRA 训练标签批处理工具
按照古风风景LoRA训练手册的标准处理标签文件
"""

import os
import re
import sys
from pathlib import Path
from typing import List, Set

# 设置Windows控制台支持UTF-8
if sys.platform == 'win32':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except:
        # Python 3.6及以下版本
        import codecs
        sys.stdout = codecs.getwriter('utf-8')(sys.stdout.buffer, 'strict')


class TagProcessor:
    """标签处理器"""

    # 需要删除的古风特征标签
    # 策略：只删除明确的风格特征词，保留通用建筑词（building, architecture等）
    TAGS_TO_REMOVE = {
        # 建筑风格类 - 明确的古风/东亚风格特征
        'east asian architecture',
        'ancient chinese architecture',
        'chinese style',
        'traditional',
        'asian architecture',
        'oriental',

        # 具体的古风建筑类型 - 删除以让LoRA学习
        'pagoda',
        'pavilion',
        'temple',
        'shrine',
        'torii',
        'chinese temple',
        'japanese temple',

        # 古风装饰元素
        'lantern',
        'chinese lantern',
        'stone lantern',
        'paper lantern',

        # 艺术风格类 - 明确的传统艺术风格
        'ink painting',
        'sumi-e',
        'chinese painting',
        'traditional media',
        'watercolor (medium)',
        'ukiyo-e',

        # 其他明确的地域/文化特征
        'real world location',  # 真实地点标签，删除以增加泛化性
    }

    # 需要保留的标签类型（用于参考，不强制）
    TAGS_TO_KEEP_EXAMPLES = {
        # 场景基础
        'scenery', 'outdoors', 'indoors', 'no humans', '1girl', '1boy',

        # 自然元素
        'mountain', 'tree', 'water', 'river', 'lake', 'ocean', 'sea',
        'sky', 'cloud', 'sun', 'moon', 'star', 'flower', 'grass', 'stone', 'rock',
        'nature', 'forest', 'landscape', 'bush', 'leaf', 'autumn leaves',

        # 构图/视角
        'wide shot', 'from above', 'from below', 'depth of field',
        'blurry background', 'bokeh', 'close-up',

        # 天气/光线
        'sunset', 'sunrise', 'night', 'day', 'twilight', 'sunlight',
        'fog', 'mist', 'rain', 'snow', 'cloudy sky', 'blue sky',

        # 通用建筑词 - 保留以提供灵活控制
        # 这些是通用描述，不是风格特征，保留后可以控制建筑的有无
        'building', 'bridge', 'house', 'architecture',
        'fence', 'stairs', 'road', 'path', 'pond',

        # 通用物品
        'animal', 'statue', 'plant', 'reflection',
    }

    def __init__(self, trigger_word: str = "gufeng"):
        """
        初始化标签处理器

        Args:
            trigger_word: 触发词，默认为 "gufeng"
        """
        self.trigger_word = trigger_word
        self.stats = {
            'processed': 0,
            'skipped': 0,
            'added_trigger': 0,
            'removed_tags': 0
        }

    def parse_tags(self, text: str) -> List[str]:
        """解析标签字符串为列表"""
        # 分割标签并清理空白
        tags = [tag.strip() for tag in text.split(',')]
        return [tag for tag in tags if tag]

    def tags_to_string(self, tags: List[str]) -> str:
        """将标签列表转换为字符串"""
        return ', '.join(tags)

    def remove_unwanted_tags(self, tags: List[str]) -> tuple[List[str], int]:
        """
        删除不需要的古风特征标签

        Returns:
            (处理后的标签列表, 删除的标签数量)
        """
        removed_count = 0
        cleaned_tags = []

        for tag in tags:
            tag_lower = tag.lower()
            if tag_lower not in self.TAGS_TO_REMOVE:
                cleaned_tags.append(tag)
            else:
                removed_count += 1

        return cleaned_tags, removed_count

    def add_trigger_word(self, tags: List[str]) -> tuple[List[str], bool]:
        """
        添加触发词到标签列表开头

        Returns:
            (处理后的标签列表, 是否添加了触发词)
        """
        # 检查是否已经有触发词
        if tags and tags[0].lower() == self.trigger_word.lower():
            return tags, False

        # 添加触发词到开头
        return [self.trigger_word] + tags, True

    def process_tag_file(self, filepath: Path, dry_run: bool = False) -> dict:
        """
        处理单个标签文件

        Args:
            filepath: 标签文件路径
            dry_run: 是否只模拟运行（不实际修改文件）

        Returns:
            处理结果字典
        """
        result = {
            'file': filepath.name,
            'success': False,
            'added_trigger': False,
            'removed_count': 0,
            'original': '',
            'processed': '',
            'error': None
        }

        try:
            # 读取原始内容
            with open(filepath, 'r', encoding='utf-8') as f:
                original_content = f.read().strip()

            result['original'] = original_content

            if not original_content:
                result['error'] = '文件为空'
                return result

            # 解析标签
            tags = self.parse_tags(original_content)

            # 删除不需要的标签
            tags, removed_count = self.remove_unwanted_tags(tags)
            result['removed_count'] = removed_count

            # 添加触发词
            tags, added = self.add_trigger_word(tags)
            result['added_trigger'] = added

            # 生成新内容
            new_content = self.tags_to_string(tags)
            result['processed'] = new_content

            # 写回文件（如果不是dry run且内容有变化）
            if not dry_run and new_content != original_content:
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)

            result['success'] = True

        except Exception as e:
            result['error'] = str(e)

        return result

    def process_directory(self, directory: str = ".", dry_run: bool = False,
                         verbose: bool = True) -> dict:
        """
        批量处理目录中的所有txt文件

        Args:
            directory: 目录路径
            dry_run: 是否只模拟运行
            verbose: 是否显示详细信息

        Returns:
            处理统计信息
        """
        dir_path = Path(directory)
        txt_files = list(dir_path.glob("*.txt"))

        if not txt_files:
            print(f"❌ 未在 {directory} 找到任何 .txt 文件")
            return self.stats

        print(f"\n{'='*60}")
        print(f"🔍 找到 {len(txt_files)} 个标签文件")
        print(f"📁 目录: {dir_path.absolute()}")
        print(f"🏷️  触发词: {self.trigger_word}")
        print(f"{'🔄 模拟运行模式 (不会修改文件)' if dry_run else '✍️  实际修改模式'}")
        print(f"{'='*60}\n")

        results = []

        for txt_file in txt_files:
            result = self.process_tag_file(txt_file, dry_run)
            results.append(result)

            if result['success']:
                self.stats['processed'] += 1
                if result['added_trigger']:
                    self.stats['added_trigger'] += 1
                if result['removed_count'] > 0:
                    self.stats['removed_tags'] += result['removed_count']

                if verbose:
                    status = []
                    if result['added_trigger']:
                        status.append(f"➕ 添加触发词")
                    if result['removed_count'] > 0:
                        status.append(f"🗑️  删除{result['removed_count']}个标签")

                    status_str = ' | '.join(status) if status else '✅ 无需修改'
                    print(f"{'[模拟]' if dry_run else '[完成]'} {result['file']}")
                    print(f"  {status_str}")

                    if result['original'] != result['processed']:
                        print(f"  原始: {result['original'][:80]}{'...' if len(result['original']) > 80 else ''}")
                        print(f"  处理: {result['processed'][:80]}{'...' if len(result['processed']) > 80 else ''}")
                    print()
            else:
                self.stats['skipped'] += 1
                if verbose:
                    print(f"❌ {result['file']}: {result['error']}\n")

        return results


def print_summary(stats: dict, dry_run: bool = False):
    """打印处理摘要"""
    print(f"\n{'='*60}")
    print(f"📊 处理摘要 {'(模拟运行)' if dry_run else ''}")
    print(f"{'='*60}")
    print(f"✅ 成功处理: {stats['processed']} 个文件")
    print(f"➕ 添加触发词: {stats['added_trigger']} 个文件")
    print(f"🗑️  删除标签总数: {stats['removed_tags']} 个")
    print(f"⏭️  跳过: {stats['skipped']} 个文件")
    print(f"{'='*60}\n")


def main():
    """主函数"""
    import argparse

    parser = argparse.ArgumentParser(
        description='LoRA 训练标签批处理工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用示例:
  # 模拟运行（预览效果，不修改文件）
  python process_tags.py --dry-run

  # 实际处理当前目录的所有txt文件
  python process_tags.py

  # 使用自定义触发词
  python process_tags.py --trigger cnstyle

  # 处理指定目录
  python process_tags.py --dir ./train_data/20_gufeng

  # 静默模式（只显示摘要）
  python process_tags.py --quiet
        """
    )

    parser.add_argument(
        '--dir', '-d',
        default='.',
        help='要处理的目录路径（默认: 当前目录）'
    )

    parser.add_argument(
        '--trigger', '-t',
        default='gufeng',
        help='触发词（默认: gufeng）'
    )

    parser.add_argument(
        '--dry-run', '-n',
        action='store_true',
        help='模拟运行，不实际修改文件'
    )

    parser.add_argument(
        '--quiet', '-q',
        action='store_true',
        help='静默模式，只显示摘要'
    )

    args = parser.parse_args()

    # 创建处理器
    processor = TagProcessor(trigger_word=args.trigger)

    # 处理文件
    results = processor.process_directory(
        directory=args.dir,
        dry_run=args.dry_run,
        verbose=not args.quiet
    )

    # 打印摘要
    print_summary(processor.stats, args.dry_run)

    if args.dry_run:
        print("💡 提示: 这是模拟运行。要实际修改文件，请去掉 --dry-run 参数\n")


if __name__ == '__main__':
    main()
