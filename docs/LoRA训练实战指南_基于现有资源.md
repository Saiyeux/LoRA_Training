# 🎯 LoRA 训练实战指南 - 基于你的现有资源

> 本指南基于你的 interview/todo-list.md 4周计划，结合现有 ComfyUI 环境和模型资源

## 📋 目录
1. [快速开始路线](#快速开始路线)
2. [LoRA 训练详细步骤](#lora-训练详细步骤)
3. [视频生成方案对比](#视频生成方案对比)
4. [实战项目建议](#实战项目建议)

---

## 🚀 快速开始路线

### 你的当前优势
✅ **已有资源**：
- RTX 4090 训练环境
- ComfyUI 完整环境（含多个工作流）
- 多个基础模型（dreamshaper_8, SDXL, etc.）
- 现有 LoRA 模型（可以研究学习）
- Sakiko 角色训练经验（参考图、工作流）

✅ **已掌握技能**：
- ComfyUI 基本操作
- 工作流构建和调优
- 图像生成参数调整
- img2img 流程理解

### 建议学习路径（优化版）

```
Week 1: LoRA 训练掌握 (P0核心)
├── Day 1-2: 理论学习 + 环境准备
├── Day 3-4: 第一个 LoRA 训练（古风场景）
├── Day 5-6: 测试优化 + 第二次训练
└── Day 7: 总结文档 + 作品集整理

Week 2: 视频生成探索 (P0核心)
├── Day 8-9: ComfyUI 视频工作流深入
├── Day 10-11: AnimateDiff 实践
├── Day 12-13: 其他视频方案测试
└── Day 14: 视频项目整合

Week 3: LLM + 高级应用
├── Day 15-17: LLM API 调用 + Prompt 工程
├── Day 18-19: LangChain 实战
└── Day 20-21: 音画融合项目

Week 4: 项目整合 + 面试准备
├── Day 22-24: 完善作品集
├── Day 25-26: 技术博客撰写
└── Day 27-28: 面试准备 + 模拟
```

---

## 📚 Week 1: LoRA 训练详细步骤

### Day 1-2: 理论学习 + 环境准备 (8小时)

#### 1.1 LoRA 原理快速理解

**核心概念**（30分钟必读）：
```
传统微调: 调整整个模型权重 (4GB模型 → 4GB训练)
LoRA微调: 只训练低秩矩阵 (4GB模型 → 100MB训练)

数学原理:
W_new = W_original + ΔW
ΔW = A × B  (A: m×r, B: r×n, r << min(m,n))

优势:
- 训练快速（少量参数）
- 文件小（10-200MB）
- 可叠加使用
- 不损坏原模型
```

**推荐学习资源**：
- 📖 论文：https://arxiv.org/abs/2106.09685 (1小时精读摘要+方法部分)
- 🎥 B站：搜索"LoRA训练教程" (2-3小时视频)
- 📝 博客：知乎/CSDN "LoRA原理详解" (1小时阅读)

**动手验证**（2小时）：
```python
# 检查现有 LoRA 文件结构
import safetensors

# 查看 LoRA 文件信息
lora_path = "D:/ComfyUI/models/loras/your_lora.safetensors"
with safetensors.safe_open(lora_path, framework="pt") as f:
    print("LoRA 包含的层:")
    for key in f.keys():
        tensor = f.get_tensor(key)
        print(f"{key}: {tensor.shape}")

# 计算 LoRA 参数量
total_params = sum(tensor.numel() for tensor in tensors.values())
print(f"总参数量: {total_params:,} ({total_params/1e6:.2f}M)")
```

**输出文档**（2小时）：
创建 `LoRA原理笔记.md`：
```markdown
# LoRA 原理理解

## 1. 什么是 LoRA
- 低秩适应（Low-Rank Adaptation）
- 在预训练模型基础上高效微调

## 2. 为什么用 LoRA
- 训练成本低
- 文件体积小
- 可组合使用

## 3. 关键参数理解
- Rank (r): 低秩矩阵维度，8-128
- Alpha: 缩放因子，通常 = rank
- Learning Rate: 学习率，1e-5 到 1e-4

## 4. 面试回答准备（2分钟版）
[写下你的讲解话术]
```

---

#### 1.2 安装 Kohya_ss GUI (2小时)

**安装步骤**（Windows）：

```bash
# 1. 克隆仓库
cd D:\
git clone https://github.com/bmaltais/kohya_ss.git
cd kohya_ss

# 2. 运行安装脚本
setup.bat
# 选择选项:
# - Python 版本: 3.10 (推荐)
# - PyTorch: 根据 CUDA 版本选择

# 3. 启动 GUI
gui.bat

# 4. 浏览器访问
# http://127.0.0.1:7860
```

**环境验证**：
```bash
# 检查 CUDA
python -c "import torch; print(torch.cuda.is_available())"
# 应该输出: True

# 检查 GPU
python -c "import torch; print(torch.cuda.get_device_name(0))"
# 应该输出: NVIDIA GeForce RTX 4090
```

**可能遇到的问题**：
| 问题 | 解决方案 |
|------|----------|
| CUDA not available | 检查 NVIDIA 驱动，重装 PyTorch |
| GUI 无法访问 | 检查防火墙，尝试 127.0.0.1:7860 |
| 依赖缺失 | pip install -r requirements.txt |

---

### Day 3-4: 数据集准备 (12小时)

#### 2.1 选择训练主题

**推荐方案 1: 古风场景 LoRA**（基于你的计划）
```
目标: 训练一个能生成中国古风场景的 LoRA
用途: 配合音乐作品，生成MV背景
难度: ⭐⭐⭐ (中等)
```

**推荐方案 2: Sakiko 角色优化 LoRA**（基于现有资源）
```
目标: 优化 Sakiko 角色生成质量
用途: 展示角色一致性训练能力
难度: ⭐⭐⭐⭐ (较高，但有参考)
优势: 已有 reference_images/ 文件夹
```

**推荐方案 3: 个人风格 LoRA**（独特性）
```
目标: 训练你自己的艺术风格
用途: 展示原创能力
难度: ⭐⭐⭐⭐⭐ (最高，但最有价值)
```

**建议**: 先做方案1（古风），再做方案2（Sakiko 优化）

---

#### 2.2 收集图片（4-6小时）

**古风场景图片来源**：

1. **Pinterest**
   - 搜索关键词: "Chinese ancient architecture", "Chinese landscape painting", "古风场景"
   - 收集 25-30 张高清图片

2. **Artstation**
   - 搜索: "Chinese fantasy landscape", "Oriental architecture"
   - 选择专业艺术作品

3. **电影截图**
   - 《影》、《刺客聂隐娘》、《长安十二时辰》
   - 使用 VLC 播放器截图（高清）

4. **AI 生成图片**
   - 用 ComfyUI 基础工作流生成古风场景
   - 筛选高质量结果作为训练数据

**质量标准**：
```
✅ 分辨率: ≥ 1024×1024
✅ 格式: PNG/JPG
✅ 无水印/文字
✅ 风格统一（都是古风，不要混入现代）
✅ 主体清晰
❌ 避免过度后期（保持自然）
```

**文件组织**：
```
D:/LoRA_Training/
└── guofeng_scene/
    ├── raw_images/           # 原始收集
    │   ├── image001.jpg
    │   ├── image002.jpg
    │   └── ...
    └── processed_images/     # 处理后
        ├── 001.jpg
        ├── 001.txt
        ├── 002.jpg
        ├── 002.txt
        └── ...
```

---

#### 2.3 图片预处理（2小时）

**使用 Python 批量处理**：

```python
from PIL import Image
import os

def preprocess_images(input_dir, output_dir, target_size=768):
    """
    批量处理训练图片
    - 统一尺寸
    - 裁剪正方形
    - 重命名
    """
    os.makedirs(output_dir, exist_ok=True)

    images = [f for f in os.listdir(input_dir) if f.endswith(('.jpg', '.png'))]

    for idx, img_name in enumerate(images, 1):
        img_path = os.path.join(input_dir, img_name)
        img = Image.open(img_path)

        # 裁剪为正方形（中心裁剪）
        width, height = img.size
        min_dim = min(width, height)
        left = (width - min_dim) // 2
        top = (height - min_dim) // 2
        img_cropped = img.crop((left, top, left + min_dim, top + min_dim))

        # 缩放到目标尺寸
        img_resized = img_cropped.resize((target_size, target_size), Image.LANCZOS)

        # 保存
        output_path = os.path.join(output_dir, f"{idx:03d}.jpg")
        img_resized.save(output_path, quality=95)
        print(f"处理完成: {idx:03d}.jpg")

# 执行处理
preprocess_images(
    input_dir="D:/LoRA_Training/guofeng_scene/raw_images",
    output_dir="D:/LoRA_Training/guofeng_scene/processed_images",
    target_size=768  # SD 1.5 推荐 512 或 768, SDXL 推荐 1024
)
```

---

#### 2.4 自动打标签（2小时）

**方法 1: 使用 WD14 Tagger（推荐）**

在 Kohya GUI 中：
```
1. 打开 Kohya GUI
2. 导航到 "Utilities" → "Captioning" → "WD14 Captioning"
3. 配置:
   - Image folder: D:/LoRA_Training/guofeng_scene/processed_images
   - Model: wd-v1-4-moat-tagger-v2
   - Threshold: 0.35
   - Character threshold: 0.85
   - Remove underscore: ✓
   - Use CPU: ❌ (用 GPU 更快)
4. 点击 "Caption images"
```

**输出结果**：
每张图片会生成对应的 `.txt` 文件：
```
001.jpg → 001.txt
内容: architecture, building, scenery, traditional_chinese_architecture,
      ancient_building, outdoor, sky, tree, cloud, landscape, mountain
```

**方法 2: 使用 BLIP（备选）**

适合更自然语言的描述：
```
在 Kohya GUI:
Utilities → Captioning → BLIP Captioning
模型: BLIP large
输出: "a traditional chinese building with curved roofs in a mountain landscape"
```

---

#### 2.5 标签优化（2-3小时）

**关键步骤**：

**1. 添加触发词**（最重要！）

在每个 `.txt` 文件开头添加统一的触发词：
```
原始: architecture, building, scenery, traditional_chinese...
优化: guofeng, ancient chinese style, architecture, building, scenery...

触发词选择:
- 独特性: guofeng (避免与现有词冲突)
- 清晰性: ancient chinese style (明确风格)
```

**批量添加触发词脚本**：
```python
import os

def add_trigger_word(folder, trigger="guofeng"):
    txt_files = [f for f in os.listdir(folder) if f.endswith('.txt')]

    for txt_file in txt_files:
        filepath = os.path.join(folder, txt_file)

        # 读取原始内容
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read().strip()

        # 添加触发词
        new_content = f"{trigger}, {content}"

        # 写回文件
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)

        print(f"Updated: {txt_file}")

# 执行
add_trigger_word("D:/LoRA_Training/guofeng_scene/processed_images", trigger="guofeng")
```

**2. 标签分类优化**

手动检查并调整标签结构：
```
推荐格式:
[触发词], [质量词], [主体], [细节], [环境], [光照]

示例:
guofeng, masterpiece, best quality, traditional chinese palace,
red pillars, golden roof tiles, courtyard, stone pavement,
outdoor, daylight, blue sky, mountains in background

避免过度细节:
❌ guofeng, red, blue, yellow, green, building, wall, door, window...
✅ guofeng, traditional chinese building, colorful decorations, outdoor
```

**3. 特殊标签处理**

| 情况 | 处理方法 |
|------|----------|
| 人物出现 | 如果不想学人物，删除人物相关标签 |
| 文字水印 | 标签中添加 "no text, no watermark" |
| 特定元素 | 想学习的元素保留，不想学的删除 |

**标签检查清单**：
```bash
# 检查所有 .txt 文件是否都有触发词
grep -L "guofeng" processed_images/*.txt

# 统计标签频率（找出常见标签）
cat processed_images/*.txt | tr ',' '\n' | sort | uniq -c | sort -rn | head -20
```

---

### Day 5-6: LoRA 训练（24小时）

#### 3.1 Kohya GUI 配置详解

**打开 Kohya GUI** → **LoRA 训练** 选项卡

---

##### 3.1.1 Source Model（源模型）

```
Model: 选择基础模型

选项 1: SDXL Base 1.0（推荐高质量）
- 路径: D:\ComfyUI\models\checkpoints\sd_xl_base_1.0.safetensors
- 优势: 1024×1024 原生分辨率，质量更好
- 训练时间: 较长

选项 2: DreamShaper 8（推荐快速）
- 路径: D:\ComfyUI\models\checkpoints\dreamshaper_8.safetensors
- 优势: 512/768 分辨率，训练快
- 训练时间: 较短

建议: 第一次训练用 DreamShaper 8，快速验证流程
```

**V2/V-Pred Settings**: 保持默认（不勾选，除非用 SD 2.x 模型）

---

##### 3.1.2 Folders（文件夹）

```
Image folder: D:\LoRA_Training\guofeng_scene\processed_images
Output folder: D:\LoRA_Training\output
Logging folder: D:\LoRA_Training\logs
Model output name: guofeng_scene_v1
```

**重复次数设置**（重要！）：

方法 1: 文件夹命名法（推荐）
```bash
# 重命名 processed_images 为带重复次数的文件夹
mv processed_images 10_guofeng

# 格式: [重复次数]_[类别名]
# 10 表示每个 epoch 会重复训练 10 次
```

方法 2: GUI 设置
```
Dataset Repeats: 10
```

**计算训练步数**：
```
总步数 = (图片数 × 重复次数 × Epochs) / Batch Size

示例:
- 图片: 25 张
- 重复: 10 次
- Epochs: 10
- Batch Size: 2

总步数 = (25 × 10 × 10) / 2 = 1250 步
训练时间 ≈ 1250 × 2秒 = 2500秒 ≈ 42分钟 (RTX 4090)
```

---

##### 3.1.3 Parameters（训练参数）

**基础参数**：
```
Train batch size: 2
  - RTX 4090 24GB 推荐: SDXL=2, SD1.5=4
  - 越大越稳定，但需要更多显存

Epoch: 10
  - 建议 10-20 epoch
  - 保存每个 epoch，后期选择最佳

Save every N epochs: 1
  - 每个 epoch 保存一次
  - 用于对比不同训练阶段

Caption Extension: .txt
  - 标签文件扩展名

Mixed precision: bf16
  - RTX 4090 推荐 bf16
  - 比 fp16 更稳定

Save precision: fp16
  - 保存为 fp16 减小文件体积

Number of CPU threads: 8
  - 根据 CPU 核心数调整
```

**高级参数**：
```
Max resolution: 768,768
  - SD 1.5: 512 或 768
  - SDXL: 1024

Min bucket resolution: 256
Max bucket resolution: 1024
  - Bucket 功能支持不同分辨率图片
  - 自动裁剪和缩放
```

---

##### 3.1.4 Learning Rate（学习率）

```
Learning rate: 1e-4 (0.0001)
  - 标准范围: 3e-5 到 1e-4
  - 太高 → 过拟合
  - 太低 → 训练慢/欠拟合

Text Encoder learning rate: 5e-5 (0.00005)
  - 文本编码器学习率通常是 UNet 的一半

Unet learning rate: 1e-4
  - UNet 学习率与主学习率一致

LR Scheduler: cosine
  - 学习率调度器
  - cosine: 余弦退火（推荐）
  - constant: 恒定学习率
  - linear: 线性衰减

LR warmup steps: 0
  - 学习率预热步数，通常设为 0 或总步数的 10%
```

---

##### 3.1.5 LoRA 网络参数

```
Network Rank (dimension): 32
  - LoRA 秩/维度
  - 范围: 8-128
  - 8-16: 小文件，简单概念
  - 32-64: 平衡（推荐）
  - 128: 复杂细节，文件大

Network Alpha: 32
  - 缩放因子
  - 推荐 = Network Rank
  - 或 = Network Rank / 2

LoRA type: Standard
  - 标准 LoRA（推荐）
  - 其他: LoCon, LoHa（高级）

Conv dim: 0
Conv alpha: 0
  - 卷积层 LoRA，通常保持 0
  - 用于图像细节学习（高级功能）
```

**文件大小预估**：
```
Rank 8:  约 10-20MB
Rank 16: 约 20-40MB
Rank 32: 约 40-80MB
Rank 64: 约 70-140MB
Rank 128: 约 140-280MB
```

---

##### 3.1.6 Optimizer（优化器）

```
Optimizer: AdamW8bit (推荐)
  - AdamW8bit: 8位精度，节省显存，效果好
  - AdamW: 标准优化器
  - Prodigy: 自适应学习率（高级）
  - Lion: 新型优化器（实验性）

Optimizer args: (留空)
  - 高级参数，通常不需要
```

---

##### 3.1.7 正则化与优化

```
Min SNR gamma: 5
  - 最小信噪比 gamma
  - 推荐值: 5
  - 改善训练稳定性

Noise offset type: Multires
  - 噪声偏移类型
  - Multires: 多分辨率噪声（推荐）
  - Original: 原始噪声

Multires noise iterations: 8
Multires noise discount: 0.3
  - 多分辨率噪声参数
  - 改善图像细节学习

Network dropout: 0.1
  - Dropout 防止过拟合
  - 范围: 0.0-0.3
  - 0.1-0.2 推荐

Scale weight norms: 1.0
  - 权重归一化
  - 防止梯度爆炸

Clip skip: 2
  - CLIP 层跳过
  - SD 1.5: 2 (推荐)
  - SDXL: 1-2
```

---

##### 3.1.8 缓存与加速

```
Cache latents: ✓
  - 缓存潜在空间
  - 加速 40%+ (强烈推荐)

Cache latents to disk: ✓
  - 缓存到硬盘
  - 节省显存

Cache text encoder outputs: ✓
  - 缓存文本编码
  - 进一步加速

Gradient checkpointing: ❌
  - 梯度检查点
  - RTX 4090 24GB 不需要
  - 开启会降速，仅在显存不足时使用

Gradient accumulation steps: 1
  - 梯度累积
  - 显存不足时增大此值，相当于增大 batch size
```

---

##### 3.1.9 Sample Images（测试图生成）

```
Generate sample images during training: ✓
  - 训练过程中生成测试图
  - 用于监控训练效果

Sample every N steps: 100
  - 每 100 步生成一次测试图

Sample prompts:
guofeng, ancient chinese palace, red walls, golden roof, courtyard, masterpiece
guofeng, traditional chinese garden, pavilion, pond, bridge, trees, serene
guofeng, mountain landscape, temple, mist, sunrise, peaceful
  - 每行一个提示词
  - 用于测试不同场景

Sample sampler: euler_a
Sample steps: 20
Sample CFG scale: 7
  - 测试图生成参数
```

---

#### 3.2 启动训练

**检查清单**：
```
✅ 数据集准备完成（图片 + 标签）
✅ 文件夹路径正确
✅ 模型路径正确
✅ 参数配置完成
✅ 输出文件夹存在
✅ GPU 可用
```

**启动**：
```
点击 Kohya GUI 底部的 "Start training" 按钮
```

**训练监控**：

1. **终端输出**
```
Epoch 1/10 [=====>    ] 45% | Loss: 0.067 | 2.3s/it
```

2. **TensorBoard（可选）**
```bash
# 在新终端
cd D:\LoRA_Training\logs
tensorboard --logdir .

# 浏览器访问 http://localhost:6006
# 查看 Loss 曲线、学习率变化
```

3. **生成的测试图**
```
查看 output/sample/ 文件夹
每 100 步会生成测试图
对比不同 step 的效果
```

**训练时间预估**（RTX 4090）：
```
SDXL 1024×1024, 25图, Rank 32, Batch 2:
- 每步 2-3 秒
- 1250 步 ≈ 42-62 分钟

SD 1.5 768×768, 25图, Rank 32, Batch 4:
- 每步 0.5-1 秒
- 625 步 ≈ 5-10 分钟
```

---

### Day 7: 测试与评估（8小时）

#### 4.1 在 ComfyUI 中测试 LoRA

**加载 LoRA 到工作流**：

1. 使用基础文生图工作流
2. 添加 **Load LoRA** 节点
3. 配置：
```
lora_name: guofeng_scene_v1.safetensors
strength_model: 0.8
strength_clip: 0.8
```

**测试提示词集**：
```
1. guofeng, ancient chinese palace, autumn, golden leaves
2. guofeng, traditional garden, moonlight, tranquil
3. guofeng, mountain temple, morning mist, sunrise
4. guofeng, riverside pavilion, willow trees, summer
5. guofeng, snowy landscape, ancient bridge, winter
```

**权重对比测试**：
| 权重 | 效果 | 适用场景 |
|------|------|----------|
| 0.3-0.5 | 轻微风格化 | 混合其他 LoRA |
| 0.6-0.8 | 明显风格 | 日常使用（推荐）|
| 0.9-1.0 | 强烈风格 | 纯古风场景 |
| 1.1-1.3 | 过度风格化 | 特殊效果 |

---

#### 4.2 评估指标

**定量指标**：

1. **训练 Loss**
```
目标值: 0.04-0.06
- < 0.04: 可能过拟合
- 0.04-0.06: 理想
- > 0.08: 欠拟合或需更多训练
```

2. **Epoch 选择**
```
测试每个 epoch 的 LoRA:
- Epoch 5-7 通常效果最好
- 过早: 细节不足
- 过晚: 可能过拟合
```

**定性指标**（5分制）：

```markdown
## 评估表格

| Epoch | 风格一致性 | 细节准确性 | 泛化能力 | 总分 | 备注 |
|-------|-----------|-----------|---------|-----|------|
| 3     | 3/5       | 3/5       | 4/5     | 10  | 风格不够强烈 |
| 5     | 4/5       | 4/5       | 4/5     | 12  | 平衡，推荐 ✓ |
| 7     | 5/5       | 5/5       | 3/5     | 13  | 细节好但泛化弱 |
| 10    | 5/5       | 5/5       | 2/5     | 12  | 过拟合迹象 |

**最佳选择**: Epoch 5 或 7
**原因**: 平衡风格强度和泛化能力
```

---

#### 4.3 常见问题诊断

**过拟合（Overfitting）**：

症状：
- 生成图与训练图过于相似
- 改变提示词，图像变化不大
- Loss 曲线先降后升

解决方案：
```
1. 选择更早的 epoch (如 Epoch 5 而不是 10)
2. 降低学习率 (1e-4 → 5e-5)
3. 增加 dropout (0.1 → 0.2)
4. 增加训练图片数量
5. 减少重复次数 (10 → 5)
```

**欠拟合（Underfitting）**：

症状：
- 生成图风格不明显
- LoRA 效果很弱
- Loss 持续很高

解决方案：
```
1. 选择更晚的 epoch
2. 增加学习率 (1e-4 → 2e-4)
3. 增加 Network Rank (32 → 64)
4. 增加训练 epoch (10 → 20)
5. 检查数据集质量和标签
```

**特定特征无法学习**：

症状：
- 某些元素（如屋顶、柱子）不准确

解决方案：
```
1. 检查标签中是否包含该特征描述
2. 增加该特征的训练图片
3. 在标签中增加该特征的权重
```

---

#### 4.4 输出文档

创建 `LoRA_训练报告_古风场景v1.md`：

```markdown
# LoRA 训练报告 - 古风场景 v1

## 训练信息
- **模型**: DreamShaper 8 / SDXL Base 1.0
- **数据集**: 25张古风场景图片
- **训练时间**: 2024-XX-XX, 约 45 分钟
- **最终文件**: guofeng_scene_v1_epoch7.safetensors (68MB)

## 参数配置
```yaml
base_model: dreamshaper_8.safetensors
resolution: 768×768
epochs: 10
batch_size: 2
learning_rate: 1e-4
network_rank: 32
network_alpha: 32
optimizer: AdamW8bit
```

## 训练过程
- 总步数: 1250
- 训练时间: 45 分钟
- 最终 Loss: 0.052

## 效果评估

### 最佳 Epoch: 7
- 风格一致性: ⭐⭐⭐⭐⭐
- 细节准确性: ⭐⭐⭐⭐⭐
- 泛化能力: ⭐⭐⭐⭐

### 效果展示
[插入 15 张对比图]
- 权重 0.5: [图片]
- 权重 0.8: [图片] ✓ 推荐
- 权重 1.0: [图片]

## 遇到的问题
1. **问题**: 初期 Loss 震荡
   **解决**: 降低学习率到 8e-5

2. **问题**: Epoch 10 出现过拟合
   **解决**: 最终选择 Epoch 7

## 改进方向
1. 增加更多建筑细节图片
2. 尝试更大的 Rank (64 或 128)
3. 测试不同基础模型

## 下一步计划
- [ ] 训练都市场景 LoRA
- [ ] 结合视频生成测试
```

---

## 🎬 Week 2-3: 视频生成方案对比

### 方案对比总览

| 方案 | 难度 | 质量 | 速度 | 推荐度 | 适用场景 |
|------|-----|------|------|--------|----------|
| **ComfyUI + AnimateDiff** | ⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | 短视频动画 |
| **VideoCrafter** | ⭐⭐⭐ | ⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ | T2V, I2V |
| **Stable Video Diffusion** | ⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐ | ⭐⭐⭐⭐ | 高质量短视频 |
| **逐帧 img2img** | ⭐ | ⭐⭐⭐ | ⭐ | ⭐⭐⭐ | 风格迁移 |
| **Gen-2 / Runway** | ⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | 商业项目（付费）|

---

### 方案 1: ComfyUI + AnimateDiff（强烈推荐）

**优势**：
- ✅ 与现有 ComfyUI 环境完全集成
- ✅ 可结合你训练的 LoRA
- ✅ 社区资源丰富
- ✅ 免费开源

**安装步骤**：

```bash
# 1. 安装 ComfyUI-AnimateDiff-Evolved 插件
cd D:\ComfyUI\custom_nodes
git clone https://github.com/Kosinkadink/ComfyUI-AnimateDiff-Evolved.git

# 2. 下载 Motion Module
# 访问: https://huggingface.co/guoyww/animatediff/tree/main
# 下载: mm_sd_v15_v2.ckpt (1.7GB)
# 放到: D:\ComfyUI\custom_nodes\ComfyUI-AnimateDiff-Evolved\models\

# 3. 重启 ComfyUI
```

**基础工作流**（已有参考）：

你的 `video_workflows/` 文件夹已经有示例：
- `video_动漫风格_t2v.json`
- `video_写实风格_t2v.json`
- `video_动作表情_t2v.json`

**整合你的 LoRA**：

1. 加载古风 LoRA 到 AnimateDiff 工作流
2. 提示词: `guofeng, ancient chinese landscape, camera pan right, smooth motion`
3. 调整参数:
   - 帧数: 16-24 帧
   - 帧率: 8 fps
   - CFG: 7-9

**实战项目**: 古风MV生成
```
场景 1: guofeng, palace exterior, sunrise, camera zoom in
场景 2: guofeng, garden, falling leaves, camera pan
场景 3: guofeng, mountain temple, mist, slow motion
... (结合音乐，生成完整MV)
```

---

### 方案 2: VideoCrafter（推荐学习）

**特点**：
- 文本生成视频（T2V）
- 图像生成视频（I2V）
- 独立工具，不依赖 ComfyUI

**安装**：

```bash
# 1. 克隆仓库
cd D:\
git clone https://github.com/AILab-CVC/VideoCrafter.git
cd VideoCrafter

# 2. 创建环境
conda create -n videocrafter python=3.10
conda activate videocrafter
pip install -r requirements.txt

# 3. 下载模型
# 模型下载脚本会自动下载到 checkpoints/
python scripts/download_models.py

# 4. 测试运行
python scripts/run_text_to_video.py \
  --prompt "ancient chinese palace in mountains" \
  --savedir outputs/test
```

**使用流程**：

```bash
# T2V: 文本生成视频
python scripts/run_text_to_video.py \
  --prompt "guofeng, traditional chinese garden, peaceful ambiance" \
  --n_samples 1 \
  --ddim_steps 50 \
  --savedir outputs/guofeng_t2v

# I2V: 图像生成视频（用你的 LoRA 生成图作为首帧）
python scripts/run_image_to_video.py \
  --image path/to/guofeng_image.png \
  --prompt "guofeng, gentle camera movement" \
  --savedir outputs/guofeng_i2v
```

**优化参数**：
```python
--ddim_steps 50       # 采样步数，越多越细腻
--cfg_scale 7.5       # 提示词遵循度
--frames 16           # 生成帧数
--fps 8               # 帧率
--height 320          # 分辨率（320/512/1024）
--width 512
```

---

### 方案 3: Stable Video Diffusion（高质量）

**特点**：
- Stability AI 官方视频模型
- 图像转视频质量最高
- 需要较多显存（RTX 4090 合适）

**安装**：

```bash
# 方法 1: ComfyUI 插件
cd D:\ComfyUI\custom_nodes
git clone https://github.com/Kosinkadink/ComfyUI-VideoHelperSuite.git

# 下载 SVD 模型
# https://huggingface.co/stabilityai/stable-video-diffusion-img2vid-xt
# 下载 svd_xt.safetensors (9.8GB)
# 放到 D:\ComfyUI\models\checkpoints\

# 方法 2: 独立安装
git clone https://github.com/Stability-AI/generative-models.git
cd generative-models
pip install -r requirements.txt
```

**使用**（ComfyUI 方式）：

1. 加载 SVD 工作流
2. 输入图片：用 LoRA 生成的古风场景
3. 设置参数：
   - Motion bucket: 127 (运动强度)
   - FPS: 6
   - Frames: 14-25

**实战示例**：
```
1. 用 ComfyUI + 古风 LoRA 生成高质量静态场景
2. 将图片输入 SVD
3. 生成摄像机运动视频（缓慢推进、环绕等）
4. 后期添加音乐和字幕
```

---

### 方案 4: 逐帧 img2img 风格迁移

**适用场景**：
- 已有真实拍摄视频
- 想转换成古风动画风格

**流程**：

```python
# 1. 视频分解为帧
import cv2

def extract_frames(video_path, output_dir):
    video = cv2.VideoCapture(video_path)
    fps = int(video.get(cv2.CAP_PROP_FPS))
    count = 0

    while True:
        ret, frame = video.read()
        if not ret:
            break
        cv2.imwrite(f"{output_dir}/frame_{count:04d}.jpg", frame)
        count += 1

    video.release()
    return fps, count

fps, total_frames = extract_frames("input_video.mp4", "frames/")
```

```python
# 2. 批量 img2img 处理（ComfyUI API）
import requests
import json

def img2img_batch(frame_dir, output_dir, lora_name="guofeng_scene_v1.safetensors"):
    for i in range(total_frames):
        frame_path = f"{frame_dir}/frame_{i:04d}.jpg"

        # 调用 ComfyUI API（需要先启动 ComfyUI）
        workflow = {
            "model": "dreamshaper_8.safetensors",
            "lora": lora_name,
            "lora_strength": 0.8,
            "image": frame_path,
            "denoise": 0.6,  # 保持时序连贯性
            "seed": 12345 + i  # 固定 seed 基础 + 帧序号
            # ... 其他参数
        }

        # 发送请求
        response = requests.post("http://127.0.0.1:8188/prompt", json=workflow)
        # 保存结果
        # ...
```

```python
# 3. 合成视频
def merge_frames_to_video(frame_dir, output_path, fps):
    frame_files = sorted(glob.glob(f"{frame_dir}/*.jpg"))
    frame = cv2.imread(frame_files[0])
    height, width, _ = frame.shape

    fourcc = cv2.VideoWriter_fourcc(*'mp4v')
    video_writer = cv2.VideoWriter(output_path, fourcc, fps, (width, height))

    for frame_file in frame_files:
        frame = cv2.imread(frame_file)
        video_writer.write(frame)

    video_writer.release()

merge_frames_to_video("output_frames/", "final_video.mp4", fps)
```

**时序一致性优化**：

```python
# 关键技巧：
1. 固定 seed 模式: seed = base_seed + frame_index
2. 低降噪: denoise = 0.5-0.7 (保留原视频结构)
3. ControlNet: 使用 Canny/Depth 保持边缘一致性
4. 后处理: 使用 RIFE 补帧，使运动更平滑
```

---

### 方案 5: 商业方案（可选）

**Gen-2 (Runway)**
- 网址: https://runwayml.com/
- 特点: 质量最高，但付费
- 价格: $12-95/月
- 适合: 重要项目、客户演示

**Pika Labs**
- 网址: https://pika.art/
- 特点: 免费体验，易用
- 限制: 分辨率和时长

**建议**: 免费方案先掌握，商业方案用于关键项目

---

## 📊 Week 3-4: 项目整合建议

### 核心作品集项目（3选2即可）

#### 项目 1: 古风MV生成 ⭐⭐⭐⭐⭐

**目标**: 结合你的音乐能力 + AIGC 技术

**流程**：
```
1. 选择/创作一段古风音乐（30-60秒）
2. 根据音乐节奏设计镜头脚本
3. 用 LoRA + AnimateDiff 生成分镜视频
4. 剪辑合成，添加转场效果
5. 音画同步调整
```

**技术点**：
- LoRA 训练（古风场景）
- AnimateDiff 视频生成
- 视频剪辑（Premiere/剪映）
- 音画同步

**面试价值**: ⭐⭐⭐⭐⭐
- 展示多技能融合
- 有完整作品输出
- 音乐背景加分

---

#### 项目 2: 角色一致性视频 ⭐⭐⭐⭐

**目标**: 展示角色 LoRA 训练能力

**流程**：
```
1. 基于 Sakiko 或新角色训练 LoRA
2. 生成同一角色的不同场景图片
3. 用 AnimateDiff 制作角色动画
4. 展示角色一致性（不同角度、表情、动作）
```

**技术点**：
- 角色 LoRA 训练
- 多角度一致性
- 表情/动作生成

**面试价值**: ⭐⭐⭐⭐
- 展示技术深度
- 角色一致性是难点

---

#### 项目 3: 真实视频风格化 ⭐⭐⭐

**目标**: 视频风格迁移

**流程**：
```
1. 拍摄/下载 15 秒真实视频
2. 逐帧 img2img 处理
3. 解决时序一致性问题
4. 对比原视频和风格化后效果
```

**技术点**：
- 批量 img2img 处理
- 时序一致性
- ControlNet 应用

**面试价值**: ⭐⭐⭐
- 实用技术
- 有对比展示

---

### 技术博客主题建议

**博客 1**: 《LoRA 训练实战：从零到一的古风场景生成》
```
1. LoRA 原理快速理解
2. 数据集准备技巧
3. Kohya GUI 详细配置
4. 常见问题与解决
5. 效果对比与评估
```

**博客 2**: 《视频生成技术对比：AnimateDiff vs VideoCrafter vs SVD》
```
1. 三种方案优劣分析
2. 实际测试结果对比
3. 参数调优经验
4. 适用场景建议
```

**博客 3**: 《音画一体：AIGC 技术在短剧内容生成中的应用》
```
1. 项目背景与目标
2. 技术方案设计
3. 实现难点与解决
4. 成果展示与反思
```

---

## ✅ 总结：你的4周行动计划

### Week 1: LoRA 训练（必须完成）
- ✅ Day 1-2: 理论学习 + 环境搭建
- ✅ Day 3-4: 数据准备（古风场景 25 张）
- ✅ Day 5-6: Kohya 训练 + 监控
- ✅ Day 7: 测试评估 + 文档

**产出**: 古风 LoRA + 训练报告

---

### Week 2: 视频生成（必须完成）
- ✅ Day 8-9: ComfyUI AnimateDiff 实践
- ✅ Day 10-11: VideoCrafter 测试
- ✅ Day 12-13: 视频项目整合
- ✅ Day 14: 古风MV雏形

**产出**: 6+ 视频案例 + 古风MV

---

### Week 3: LLM + 高级应用（重要）
- ✅ Day 15-17: LLM API 调用
- ✅ Day 18-19: LangChain 项目
- ✅ Day 20-21: 音画融合完善

**产出**: LLM Demo + 完整 MV

---

### Week 4: 整合 + 面试（冲刺）
- ✅ Day 22-24: 作品集整理
- ✅ Day 25-26: 技术博客 2-3 篇
- ✅ Day 27-28: 面试准备

**产出**: GitHub 仓库 + 博客 + PPT

---

## 🎯 立即开始

**今天就做**（2小时）：
1. 阅读 LoRA 论文摘要（30分钟）
2. 安装 Kohya_ss GUI（1小时）
3. 开始收集古风图片（30分钟）

**明天完成**（4小时）：
1. 收集完 25 张古风图片
2. 预处理图片
3. 自动打标签

**后天开始训练**！

---

**需要任何具体步骤的详细指导，随时问我！** 🚀
