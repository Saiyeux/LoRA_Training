# 📚 LoRA 训练深度指南

## 目录
1. [核心概念](#核心概念)
2. [过拟合与欠拟合](#过拟合与欠拟合)
3. [训练参数详解](#训练参数详解)
4. [常见问题与解决](#常见问题与解决)
5. [细节控制技巧](#细节控制技巧)

---

## 1. 核心概念

### 什么是 LoRA？

**LoRA (Low-Rank Adaptation)** = 低秩适应

- **本质**: 在不修改原始大模型的情况下，添加小型"适配器"来学习新风格/概念
- **优势**:
  - 文件小（几十到几百MB）
  - 训练快（几小时）
  - 可叠加使用
  - 不会损坏基础模型

### 训练过程做什么？

```
输入: 图片 + 文本标签
     ↓
训练: 学习 "什么特征" 对应 "什么词"
     ↓
输出: LoRA 权重文件（记录特征映射）
```

**关键**: LoRA 不是在"记忆图片"，而是在学习**特征到词语的映射**。

---

## 2. 过拟合与欠拟合

### 🔴 过拟合 (Overfitting)

**定义**: 模型"记住"了训练数据，而不是学到通用规律。

#### 症状识别：

1. **构图重复**
   - ✗ 改变提示词，构图总是相似
   - ✗ 总是相同的视角（如：俯瞰、仰视）
   - ✗ 生成 5 张图，构图高度雷同

2. **细节僵化**
   - ✗ 建筑屋顶角度总是一样
   - ✗ 颜色方案固定（总是红墙金顶）
   - ✗ 山/树的形状重复出现

3. **复制训练集**
   - ✗ 生成的图与训练图几乎一样
   - ✗ 提示词改变，但图像像素级相似
   - ✗ 无法生成训练集中没有的场景

#### 原因分析：

| 原因 | 说明 | 权重 |
|------|------|------|
| 训练图太少 | < 15 张容易过拟合 | ⭐⭐⭐ |
| 学习率太高 | 学得太快太深 | ⭐⭐⭐ |
| Epoch 太多 | 重复训练太多次 | ⭐⭐ |
| Repeats 太多 | 每张图重复太多 | ⭐⭐ |
| 训练图相似 | 都是同一视角/场景 | ⭐⭐ |
| Rank 太高 | 网络容量太大 | ⭐ |

#### 解决方案：

**方案 1: 降低学习强度** ✅
```json
{
  "learning_rate": 4e-05,      // 降低学习率
  "text_encoder_lr": 2e-05,
  "max_train_epochs": 12,      // 减少 epoch
  "network_dropout": 0.15      // 增加 dropout
}
```

**方案 2: 增加数据多样性** ✅
```json
{
  "shuffle_caption": true,     // 打乱标签
  "flip_aug": true,            // 水平翻转增强
  "color_aug": true            // 颜色增强
}
```

**方案 3: 收集更多数据** ✅
- 增加到 30-50 张图
- 多种视角（俯视、平视、仰视、特写）
- 多种场景（宫殿、园林、山水、街道）

---

### 🔵 欠拟合 (Underfitting)

**定义**: 模型没学到足够的特征，效果微弱。

#### 症状识别：

1. **特征不明显**
   - ✗ 古风特征很淡
   - ✗ 与基础模型差别小
   - ✗ 需要很高强度（>1.2）才有效果

2. **触发词效果弱**
   - ✗ 有无触发词差异 < 30%
   - ✗ 触发词可有可无

3. **细节缺失**
   - ✗ 应该有的特征没出现
   - ✗ 图像模糊、缺乏细节

#### 原因分析：

| 原因 | 说明 | 权重 |
|------|------|------|
| 学习率太低 | 学不到东西 | ⭐⭐⭐ |
| Epoch 太少 | 训练不充分 | ⭐⭐⭐ |
| Rank 太低 | 网络容量太小 | ⭐⭐ |
| 数据质量差 | 图片模糊、标签错误 | ⭐⭐ |
| Repeats 太少 | 每张图见的次数少 | ⭐ |

#### 解决方案：

**方案 1: 提高学习强度** ✅
```json
{
  "learning_rate": 1e-04,      // 提高学习率
  "text_encoder_lr": 5e-05,
  "max_train_epochs": 20-25,   // 增加 epoch
  "network_dim": 128           // 增加 Rank
}
```

**方案 2: 优化数据** ✅
- 使用高质量图片（高分辨率、清晰）
- 精确标注（详细描述特征）
- 增加 Repeats（20 → 30）

---

### ⚖️ 最佳平衡点

**理想状态**:
```
✅ 古风特征明显（strength 0.8 有效）
✅ 构图多样化（改提示词，图变化大）
✅ 能生成新场景（没见过的也能生成）
✅ 触发词有效（有/无差异 > 50%）
✅ 细节丰富（建筑纹理清晰）
```

**判断方法**:
1. 生成 10 张图，看多样性（构图应该多变）
2. 对比有/无触发词（差异应 > 50%）
3. 测试新场景（训练集没有的场景）
4. 检查细节（放大看纹理）

---

## 3. 训练参数详解

### 🎯 关键参数速查表

| 参数 | 推荐值 | 说明 | 影响 |
|------|--------|------|------|
| **learning_rate** | 6e-05 ~ 1e-04 | 主学习率 | 学习速度和深度 |
| **text_encoder_lr** | 3e-05 ~ 5e-05 | 文本编码器学习率 | 触发词控制力 |
| **unet_lr** | 6e-05 ~ 1e-04 | UNet 学习率 | 图像特征学习 |
| **max_train_epochs** | 15-20 | 训练轮数 | 总训练量 |
| **network_dim** | 64-128 | LoRA Rank | 模型容量 |
| **network_alpha** | 32-64 | LoRA Alpha | 学习稳定性 |
| **network_dropout** | 0.1-0.2 | Dropout 率 | 防过拟合 |
| **train_batch_size** | 2-4 | 批次大小 | 训练速度 |
| **keep_tokens** | 1-2 | 保留前 N 个词 | 触发词固定 |
| **shuffle_caption** | true | 打乱标签 | 增加泛化 |

---

### 📊 核心参数详解

#### 1. **Learning Rate (学习率)**

**作用**: 控制每次训练调整权重的幅度

```
太低 (< 3e-05):
  ✗ 学习太慢，欠拟合
  ✗ 需要更多 epoch

适中 (6e-05 ~ 8e-05):
  ✅ 平衡学习速度和质量
  ✅ 推荐初学者使用

太高 (> 1.5e-04):
  ✗ 学得太快，过拟合
  ✗ 训练不稳定
```

**调整建议**:
- 过拟合 → 降低到 4e-05 ~ 6e-05
- 欠拟合 → 提高到 8e-05 ~ 1e-04
- 文本编码器学习率通常是主学习率的 50%

---

#### 2. **Network Dim (Rank)**

**作用**: LoRA 网络的容量/复杂度

```
低 Rank (32-64):
  ✅ 文件小
  ✅ 泛化好
  ✗ 细节可能不够

中 Rank (64-128):
  ✅ 平衡容量和泛化 ⭐ 推荐

高 Rank (128-256):
  ✅ 细节丰富
  ✗ 容易过拟合
  ✗ 文件大
```

**选择建议**:
- **风格 LoRA**: 64 就够了
- **角色 LoRA**: 64-128
- **复杂概念**: 128-256

**Alpha 值**: 通常设为 Rank 的一半（Rank=64 → Alpha=32）

---

#### 3. **Epoch & Repeats**

**Epoch**: 完整遍历数据集的次数
**Repeats**: 每张图重复的次数（文件夹名 `20_gufeng` 中的 20）

```
总训练步数 = (图片数 × Repeats × Epoch) / Batch Size

示例: 17 张图 × 20 repeats × 15 epoch ÷ 2 batch
     = 2550 步
```

**调整建议**:
- **图片少 (< 20)**: Repeats 20-30, Epoch 15-20
- **图片多 (> 50)**: Repeats 10-15, Epoch 10-15
- 总训练步数建议: **2000-4000 步**

---

#### 4. **Keep Tokens & Shuffle Caption**

**keep_tokens**: 保持前 N 个词固定位置

```json
"keep_tokens": 0    → 所有词都可能被打乱 ❌
"keep_tokens": 1    → 第 1 个词固定（触发词） ✅
"keep_tokens": 2    → 前 2 个词固定
```

**shuffle_caption**: 打乱标签顺序

```json
"shuffle_caption": false   → 标签顺序固定 ❌
"shuffle_caption": true    → 打乱提高泛化 ✅
```

**最佳组合** ⭐:
```json
{
  "keep_tokens": 1,           // 固定触发词
  "shuffle_caption": true     // 打乱其他词
}
```

这样既保证触发词有效，又增加训练多样性！

---

#### 5. **Dropout**

**作用**: 随机"关闭"部分神经元，防止过拟合

```json
"network_dropout": 0         → 无 dropout
"network_dropout": 0.1       → 10% dropout ✅ 轻度防护
"network_dropout": 0.2       → 20% dropout ✅ 中度防护
"network_dropout": 0.3       → 30% dropout ⚠️ 可能太强
```

**使用建议**:
- 数据少 (< 20 张) → 0.15-0.2
- 数据多 (> 50 张) → 0.05-0.1
- 如果过拟合严重 → 逐步增加

---

#### 6. **Batch Size**

**作用**: 每次训练使用的图片数量

```
RTX 4090 (24GB VRAM):
  SDXL: batch_size = 2-4
  SD 1.5: batch_size = 4-8

RTX 3090 (24GB VRAM):
  SDXL: batch_size = 2-3
  SD 1.5: batch_size = 4-6

RTX 3060 (12GB VRAM):
  SDXL: batch_size = 1
  SD 1.5: batch_size = 2-3
```

**影响**:
- 大 batch size → 训练稳定，但显存占用高
- 小 batch size → 显存友好，但可能不稳定

---

### 🔧 数据增强参数

#### Flip Aug (水平翻转)
```json
"flip_aug": false   → 默认，不翻转
"flip_aug": true    → 50% 概率水平翻转
```

**适用**: 对称场景（山水、建筑正面）
**不适用**: 有文字、人物方向重要的图

---

#### Color Aug (颜色增强)
```json
"color_aug": false   → 默认
"color_aug": true    → 轻微调整色调/饱和度
```

**适用**: 增加色彩多样性
**慎用**: 特定色彩风格的 LoRA

---

#### Noise Offset (噪声偏移)
```json
"noise_offset": 0              → 默认
"noise_offset": 0.05-0.1       → 改善暗部/亮部细节
"noise_offset_type": "Multires" → 多分辨率噪声 ✅
```

**作用**: 提高图像动态范围，改善暗部和亮部细节

---

### ⚙️ 优化器参数

#### Optimizer (优化器)
```json
"optimizer": "AdamW8bit"   → 省显存 ✅ 推荐
"optimizer": "AdamW"       → 标准版本
"optimizer": "Lion"        → 新型优化器
"optimizer": "Prodigy"     → 自适应学习率
```

**推荐**:
- **显存紧张**: AdamW8bit
- **效果优先**: AdamW
- **实验性**: Prodigy

---

#### LR Scheduler (学习率调度器)
```json
"lr_scheduler": "cosine"      → 余弦退火 ✅ 推荐
"lr_scheduler": "constant"    → 恒定学习率
"lr_scheduler": "polynomial"  → 多项式衰减
```

**Cosine 调度器**:
```
学习率变化: 高 → 逐渐降低 → 低
         ︵
        /   \
       /     \
      /       \_____
```

**Warmup**: 前几步逐渐提高学习率
```json
"lr_warmup": 10    → 前 10% 步数为 warmup
```

---

## 4. 常见问题与解决

### 🔥 问题 1: 触发词无效

**症状**: 有无触发词生成图几乎一样

**原因排查**:
1. ✗ `keep_tokens = 0` → 触发词被打乱
2. ✗ 标签文件没有触发词
3. ✗ `caption_dropout_rate > 0` → 触发词被随机丢弃

**解决方案**:
```json
{
  "keep_tokens": 1,                  // ✅ 固定触发词
  "caption_dropout_rate": 0,         // ✅ 不丢弃标签
  "caption_dropout_every_n_epochs": 0
}
```

**验证方法**:
```bash
# 检查所有标签文件
head -1 train_data/20_gufeng/*.txt

# 应该都是 "gufeng, ..." 开头
```

---

### 🔥 问题 2: 显存不足 (CUDA OOM)

**错误信息**: `CUDA out of memory`

**解决方案** (按优先级):

1. **降低 Batch Size** ⭐⭐⭐
```json
"train_batch_size": 1    // 从 2 降到 1
```

2. **开启 Gradient Checkpointing** ⭐⭐⭐
```json
"gradient_checkpointing": true   // 省显存但慢 10-20%
```

3. **降低分辨率** ⭐⭐
```json
"max_resolution": "768,768"   // 从 1024 降到 768
```

4. **使用 8bit Optimizer** ⭐⭐
```json
"optimizer": "AdamW8bit"   // 省约 30% 显存
```

5. **缓存 Latents** ⭐
```json
"cache_latents": true,
"cache_latents_to_disk": true
```

---

### 🔥 问题 3: 训练速度慢

**症状**: 每步 > 5 秒

**优化方法**:

1. **开启 xFormers** ⭐⭐⭐
```json
"xformers": "xformers"   // 加速 30-40%
```

2. **使用 bf16 精度** ⭐⭐
```json
"mixed_precision": "bf16"   // 比 fp16 稳定
```

3. **缓存到磁盘** ⭐⭐
```json
"cache_latents_to_disk": true   // 首次慢，后续快
```

4. **增加 Batch Size** ⭐
```json
"train_batch_size": 4   // 显存够的话
```

---

### 🔥 问题 4: Loss 不下降

**症状**: Loss 一直在 0.1 以上

**原因 & 解决**:

1. **学习率太低**
```json
"learning_rate": 1e-04   // 提高学习率
```

2. **数据问题**
- 检查图片是否模糊
- 检查标签是否准确
- 确认图片与标签匹配

3. **网络容量不够**
```json
"network_dim": 128   // 增加 Rank
```

---

### 🔥 问题 5: Loss 突然暴增

**症状**: Loss 从 0.03 突然升到 0.5+

**原因**: 学习率太高，梯度爆炸

**解决**:
```json
{
  "learning_rate": 5e-05,      // 降低学习率
  "max_grad_norm": 1.0,        // 梯度裁剪
  "lr_scheduler": "cosine"     // 使用调度器
}
```

---

### 🔥 问题 6: 生成图模糊

**可能原因**:

1. **VAE 问题**
```json
"vae": "path/to/sdxl_vae.safetensors"   // 指定 VAE
"sdxl_no_half_vae": true                // SDXL 专用
```

2. **训练图模糊**
- 使用高质量训练图（至少 1024×1024）

3. **LoRA 强度太低**
- 在 ComfyUI 中提高强度到 0.9-1.0

---

### 🔥 问题 7: 颜色异常

**症状**: 生成图颜色怪异、偏色

**原因 & 解决**:

1. **训练图色彩单一**
- 收集更多样化色彩的图

2. **Color Aug 过强**
```json
"color_aug": false   // 关闭颜色增强
```

3. **标签中颜色冲突**
- 检查标签，移除矛盾的颜色描述

---

## 5. 细节控制技巧

### 🎨 标签策略

#### 反向思维策略 (你在用的)

**原理**: 删除想学的特征，保留通用词

```
原始: ancient chinese palace, red walls, golden roof, ...
处理: scenery, building, architecture, ...  (删除古风词)
```

**效果**: LoRA 学到"缺失的特征" = 古风元素

**适用**: 风格 LoRA、建筑 LoRA

---

#### 正向详细策略

**原理**: 详细描述想学的特征

```
标签: ancient chinese palace, red walls, golden roof,
      curved eaves, ornate decorations, stone lions, ...
```

**效果**: LoRA 学到详细特征映射

**适用**: 角色 LoRA、物体 LoRA

---

#### 混合策略 ⭐ 推荐

```
触发词 + 通用词 + 关键特征

gufeng, scenery, building, curved roof, red color
```

**平衡**: 既有风格控制，又有细节学习

---

### 🔍 细节增强技巧

#### 1. 提高 Network Rank
```json
"network_dim": 128    // 从 64 提高
```
更大容量 = 更多细节，但也更易过拟合

---

#### 2. 使用高分辨率训练
```json
"max_resolution": "1024,1024"   // SDXL
"bucket_reso_steps": 64         // 分辨率桶步长
```

---

#### 3. Min SNR Gamma
```json
"min_snr_gamma": 5   // 平衡不同噪声级别的学习
```
改善细节和整体平衡

---

#### 4. 分辨率桶
```json
"enable_bucket": true,
"min_bucket_reso": 256,
"max_bucket_reso": 2048
```
自动适配不同比例的图片

---

### 📐 构图多样性技巧

#### 1. 数据多样性
收集不同视角：
- 俯视 (bird's eye view)
- 平视 (eye level)
- 仰视 (low angle)
- 特写 (close-up)
- 远景 (wide shot)

---

#### 2. Shuffle Caption
```json
"shuffle_caption": true,
"keep_tokens": 1
```
打乱词序 = 打破固定模式

---

#### 3. Caption Dropout
```json
"caption_dropout_rate": 0.1,        // 10% 概率丢弃标签
"caption_dropout_every_n_epochs": 0  // 每个 epoch 都可能丢
```

⚠️ **注意**: keep_tokens 的词不会被丢弃

---

### 🎯 特定场景优化

#### 角色 LoRA
```json
{
  "network_dim": 128,              // 高 Rank 学习细节
  "network_alpha": 64,
  "learning_rate": 5e-05,          // 较低学习率
  "text_encoder_lr": 3e-05,
  "max_train_epochs": 15-20,
  "keep_tokens": 2,                // 保留触发词+人名
  "shuffle_caption": true
}
```

---

#### 风格 LoRA
```json
{
  "network_dim": 64,               // 中等 Rank
  "network_alpha": 32,
  "learning_rate": 8e-05,          // 较高学习率
  "max_train_epochs": 12-15,
  "keep_tokens": 1,                // 只保留触发词
  "shuffle_caption": true,
  "network_dropout": 0.15          // 防过拟合
}
```

---

#### 概念 LoRA (如"玻璃质感")
```json
{
  "network_dim": 96,
  "learning_rate": 6e-05,
  "max_train_epochs": 20-25,
  "min_snr_gamma": 5,              // 改善细节
  "multires_noise_iterations": 10  // 多尺度噪声
}
```

---

## 📊 推荐配置模板

### 🌟 平衡配置 (推荐初学者)
```json
{
  "network_dim": 64,
  "network_alpha": 32,
  "network_dropout": 0.1,
  "learning_rate": 6e-05,
  "text_encoder_lr": 3e-05,
  "unet_lr": 6e-05,
  "max_train_epochs": 15,
  "train_batch_size": 2,
  "keep_tokens": 1,
  "shuffle_caption": true,
  "optimizer": "AdamW8bit",
  "lr_scheduler": "cosine",
  "lr_warmup": 10,
  "min_snr_gamma": 5,
  "mixed_precision": "bf16",
  "xformers": "xformers"
}
```

---

### ⚡ 快速测试配置
```json
{
  "network_dim": 32,               // 小 Rank 快速训练
  "learning_rate": 1e-04,          // 高学习率快速收敛
  "max_train_epochs": 8,           // 少 epoch
  "train_batch_size": 4,           // 大 batch
  "cache_latents": true,
  "cache_latents_to_disk": true
}
```

---

### 🎨 高质量配置 (显卡好的话)
```json
{
  "network_dim": 128,              // 高容量
  "network_alpha": 64,
  "network_dropout": 0.05,
  "learning_rate": 5e-05,          // 温和学习
  "text_encoder_lr": 2e-05,
  "max_train_epochs": 20,
  "train_batch_size": 4,
  "gradient_checkpointing": true,
  "min_snr_gamma": 5,
  "multires_noise_iterations": 10,
  "noise_offset": 0.05
}
```

---

## 🔬 高级技巧

### 1. 多阶段训练

**思路**: 先高学习率快速学习，再低学习率精修

```bash
# 阶段 1: 快速学习 (Epoch 1-10)
learning_rate: 1e-04

# 阶段 2: 精修 (Epoch 11-20)
learning_rate: 5e-05
```

**实现**:
- 先训练 10 epoch，保存
- 修改配置，resume 继续训练

---

### 2. 渐进式分辨率

**思路**: 从低分辨率到高分辨率逐步训练

```bash
# 阶段 1: 512×512 (Epoch 1-5)
"max_resolution": "512,512"

# 阶段 2: 768×768 (Epoch 6-10)
"max_resolution": "768,768"

# 阶段 3: 1024×1024 (Epoch 11-15)
"max_resolution": "1024,1024"
```

---

### 3. LoRA 合并

**训练多个 LoRA，然后合并**:

```python
# 伪代码
lora_final = lora_style * 0.6 + lora_detail * 0.4
```

可使用工具：
- sd-webui-model-toolkit
- LoRA merger scripts

---

### 4. 标签工程

**结构化标签**:
```
触发词, 主体, 动作/姿态, 环境, 细节, 质量词

gufeng, palace, (empty), courtyard mountains, red walls, masterpiece
```

**权重标签** (WebUI 支持):
```
gufeng, (ancient architecture:1.2), (red walls:1.1), scenery
```

---

## 📈 训练监控

### 观察指标

1. **Loss 曲线**
```
健康: 稳定下降，最终稳定在 0.02-0.05
警告: 震荡剧烈、暴增、不下降
```

2. **生成样本** (如果开启)
```json
"sample_every_n_epochs": 5,
"sample_prompts": "path/to/prompts.txt"
```
每 5 epoch 生成测试图

3. **显存使用**
```
稳定: 90-95% 使用率
警告: 100% (容易 OOM)
```

---

### 日志关键信息

```bash
# 好的训练日志示例
epoch 1/15
steps: 100%|█████| 170/170 [02:15<00:00, 1.25it/s, loss=0.0823]

epoch 5/15
steps: 100%|█████| 170/170 [02:12<00:00, 1.28it/s, loss=0.0456]

epoch 10/15
steps: 100%|█████| 170/170 [02:14<00:00, 1.27it/s, loss=0.0312]

epoch 15/15
steps: 100%|█████| 170/170 [02:13<00:00, 1.27it/s, loss=0.0278]
training complete.
```

**关键点**:
- ✅ Loss 稳定下降
- ✅ 速度稳定 (1.25it/s 左右)
- ✅ 最终 loss 0.02-0.04

---

## 🎓 学习路线

### 初级 (第 1-2 个 LoRA)
1. 使用推荐配置模板
2. 理解基本参数（学习率、epoch、rank）
3. 学会判断过拟合/欠拟合
4. 掌握触发词设置

### 中级 (第 3-10 个 LoRA)
1. 调整学习率找最佳值
2. 尝试不同 rank 和 dropout
3. 掌握数据增强技巧
4. 学习标签工程

### 高级 (10+ LoRA)
1. 多阶段训练
2. 自定义采样器和调度器
3. LoRA 合并和编辑
4. 为不同用途优化参数

---

## 📚 参考资源

### 官方文档
- Kohya_ss: https://github.com/kohya-ss/sd-scripts
- LoRA 论文: https://arxiv.org/abs/2106.09685

### 社区资源
- Civitai 教程: https://education.civitai.com
- Reddit r/StableDiffusion
- Discord 社区

### 工具
- Kohya GUI: 训练界面
- WD14 Tagger: 自动打标签
- Dataset Tag Editor: 标签编辑器

---

## ✅ 检查清单

### 训练前
- [ ] 图片质量好（清晰、高分辨率）
- [ ] 标签准确（触发词在首位）
- [ ] 配置参数合理
- [ ] 显存足够（batch size 合适）

### 训练中
- [ ] Loss 稳定下降
- [ ] 无显存溢出
- [ ] 速度正常（1-3 it/s）

### 训练后
- [ ] 触发词有效（对比测试）
- [ ] 无严重过拟合（多样性测试）
- [ ] 细节质量好（放大检查）
- [ ] 可用强度范围合理（0.6-1.0）

---

**祝你训练顺利！🚀**

有问题随时参考这份指南，或查看 Kohya 官方文档。
