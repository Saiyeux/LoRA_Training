# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## 项目概述

这是一个 **古风风景 LoRA 训练数据集** 目录,用于训练基于 SDXL 的风格化 LoRA 模型。

**项目类型**: AI 模型训练数据集
**训练框架**: kohya_ss
**基础模型**: SDXL Base 1.0
**目标**: 生成中国古风风景图像

## 数据集结构

```
LoRA_Training/
├── 2025_10_7_19_18_31.jpg      # 训练图像
├── 2025_10_7_19_18_31.txt      # 对应标签文件
├── ... (共17对图像和标签文件)
├── LoRA训练实战指南_基于现有资源.md
├── 古风风景LoRA训练操作手册.md
└── CLAUDE.md
```

**数据集规模**: 17张 1024×1024 高分辨率图像

## 标签文件说明

### 标签编辑原则

**核心策略 - 反向思维**:
- **删除** 你想让 LoRA 学习的古风特征标签 → 让模型将这些特征绑定到触发词
- **保留** 通用场景元素标签 → 保持生成结果的灵活性和多样性

### 需要删除的标签类型

**古风建筑风格类**:
- `east asian architecture`
- `ancient chinese architecture`
- `chinese style`
- `traditional`
- `pagoda`, `pavilion`, `temple`, `shrine`

**艺术风格类**:
- `ink painting`, `sumi-e`, `chinese painting`, `traditional media`

### 需要保留的标签类型

**场景基础**: `scenery`, `outdoors`, `no humans`
**自然元素**: `mountain`, `tree`, `water`, `river`, `sky`, `cloud`
**天气光线**: `sunset`, `sunrise`, `fog`, `mist`, `day`, `night`
**构图**: `wide shot`, `depth of field`, `blurry background`

### 触发词设置

**推荐触发词**: `gufeng` (古风拼音)
**用法**: 在每个 `.txt` 文件最前面添加 `gufeng, `

## 常用命令

### 批量编辑标签文件

```bash
# 检查所有标签文件是否包含触发词
grep -l "gufeng" *.txt

# 统计标签出现频率
cat *.txt | tr ',' '\n' | sed 's/^[[:space:]]*//' | sort | uniq -c | sort -rn | head -20

# 验证文件对数量(应为17对)
ls *.jpg | wc -l
ls *.txt | wc -l
```

### 使用 Python 批量处理标签

```python
import os
import re

# 添加触发词到所有标签文件
def add_trigger_word(directory, trigger="gufeng"):
    for filename in os.listdir(directory):
        if filename.endswith('.txt'):
            filepath = os.path.join(directory, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read().strip()

            # 检查是否已包含触发词
            if not content.startswith(trigger):
                new_content = f"{trigger}, {content}"
                with open(filepath, 'w', encoding='utf-8') as f:
                    f.write(new_content)
                print(f"Updated: {filename}")

# 批量删除特定标签
def remove_tags(directory, tags_to_remove):
    pattern = '(' + '|'.join(tags_to_remove) + '), ?'
    regex = re.compile(pattern, re.IGNORECASE)

    for filename in os.listdir(directory):
        if filename.endswith('.txt'):
            filepath = os.path.join(directory, filename)
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()

            new_content = regex.sub('', content)

            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(new_content)
            print(f"Processed: {filename}")

# 使用示例
# add_trigger_word(".")
# remove_tags(".", ["east asian architecture", "traditional", "ancient chinese architecture"])
```

## 训练准备清单

### 组织数据集文件夹

训练前需要将数据组织为 kohya_ss 标准格式:

```bash
# 创建训练文件夹结构
mkdir -p train_data/20_gufeng

# 移动所有图像和标签文件
mv *.jpg *.txt train_data/20_gufeng/

# 文件夹命名规则: [重复次数]_[触发词或描述]
# 示例: 20_gufeng 表示每个epoch重复20次
```

**重复次数推荐**:
- 17张图建议: 15-25次
- 推荐值: **20次**

### 训练参数建议 (RTX 4090 + SDXL)

```yaml
# 基础设置
resolution: 1024,1024
train_batch_size: 2
epochs: 20
save_every_n_epochs: 1

# 学习率
learning_rate: 8e-5
unet_lr: 8e-5
text_encoder_lr: 4e-5
lr_scheduler: cosine
lr_warmup_percent: 10

# 网络结构
network_rank: 64      # 风格LoRA推荐64或128
network_alpha: 32     # 通常是rank的一半
conv_rank: 64
conv_alpha: 32

# 优化器
optimizer: AdamW8bit  # 节省30% VRAM

# 精度
mixed_precision: bf16  # RTX 4090原生支持
save_precision: fp16

# 优化选项(必须开启)
cache_latents: true
cache_latents_to_disk: true
cache_text_encoder_outputs: true

# 防止过拟合
min_snr_gamma: 5
network_dropout: 0.1
noise_offset_type: Multires
multires_noise_iterations: 8
multires_noise_discount: 0.3

# CLIP设置
clip_skip: 2
```

**预计训练时间**: 2-3.5小时 (3,400步 @ 2-4秒/步)

## 质量检查

### 训练前检查

```bash
# 验证所有图像文件完整性
file *.jpg | grep -v "JPEG image data"

# 检查标签文件是否为空
find . -name "*.txt" -size 0

# 验证文件配对
for img in *.jpg; do
    txt="${img%.jpg}.txt"
    if [ ! -f "$txt" ]; then
        echo "Missing label: $txt"
    fi
done
```

### 标签质量检查

- [ ] 所有文件以 `gufeng,` 开头
- [ ] 已删除古风特征标签
- [ ] 保留通用场景和元素标签
- [ ] 标签用英文逗号+空格分隔
- [ ] 无拼写错误

## 测试 LoRA

### ComfyUI 测试提示词模板

```
# 基础古风风景
gufeng, scenery, mountain, temple on cliff, waterfall, mist, sunrise, dramatic lighting, masterpiece, best quality

# 夜景古建筑
gufeng, scenery, ancient pavilion, night, moon, stars, lanterns, river reflection, atmospheric, cinematic

# 雨雾山林
gufeng, scenery, misty mountains, rain, forest, stone bridge, wet ground, moody atmosphere, depth of field

# 无触发词对比测试(用于验证LoRA效果)
scenery, mountain, temple, waterfall, sunrise
```

**LoRA 强度推荐**: 0.6 - 1.0

### Epoch 选择指南

**推荐测试**: Epoch 5, 10, 15, 20

**评估标准**:
- ✅ 最佳: 古风特征明显,构图灵活多样
- ❌ 过拟合: 生成图与训练图过于相似
- ❌ 欠拟合: 古风特征不明显

**Loss 值参考**:
- 初始: 0.06-0.10
- 中期: 0.03-0.05
- 后期: 0.01-0.03
- 过低(<0.01): 可能过拟合

## 常见问题处理

### 过拟合解决方案
- 选择更早的 epoch (5-12)
- 降低 learning_rate 到 5e-5
- 增加 network_dropout 到 0.2
- 减少 epochs 到 15

### 欠拟合解决方案
- 选择更晚的 epoch
- 增加 learning_rate 到 1e-4
- 增加 network_rank 到 128
- 增加训练数据到 30-50张

### 触发词无效排查
1. 检查所有 txt 文件是否包含触发词
2. 确认触发词拼写一致(大小写敏感)
3. 验证触发词在标签最前面
4. 测试时使用完整触发词 `gufeng`

## 参考文档

详细训练流程请参考:
- `LoRA训练实战指南_基于现有资源.md` - 全面的训练理论和实践指南
- `古风风景LoRA训练操作手册.md` - 针对17张图片的完整操作流程

## 技术架构要点

### 数据流程

```
原始图像 → 自动打标(WD14 Tagger) → 标签编辑(删除特征+添加触发词)
→ 组织数据集文件夹 → kohya_ss训练 → 生成LoRA模型 → ComfyUI测试
```

### 关键设计决策

1. **触发词选择**: 使用 `gufeng` 而非常见词汇,避免与预训练模型词汇冲突
2. **标签策略**: 反向思维 - 删除想学习的特征,让模型将其绑定到触发词
3. **网络规模**: Rank 64 平衡文件大小(~70MB)和风格学习能力
4. **防过拟合**: 小数据集(17张)必须启用 dropout 和 min_snr_gamma

### 训练数据规范

- **图像格式**: JPG, 1024×1024
- **标签格式**: UTF-8 文本,逗号分隔
- **命名规范**: `YYYY_MM_DD_HH_MM_SS.jpg` 和对应 `.txt`
- **文件配对**: 严格一一对应,文件名除扩展名外完全一致
