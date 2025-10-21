# 古风风景LoRA训练操作手册
## 17张图片完整训练流程

---

## 📋 前提检查清单

在开始之前，确认以下条件：

- [x] **图片已准备**：17张古风风景图已放在LoRA目录
- [ ] **kohya_ss已安装**：本地部署完成
- [ ] **基础模型已下载**：SDXL Base 1.0（约6.9GB）
- [ ] **显卡**：RTX 4090（24GB显存）

**预计总耗时**：数据准备 2-3小时 + 训练 2-3小时 = **4-6小时**

---

## 步骤一：自动打标（30分钟）

### 1.1 启动 kohya_ss

**Windows操作：**
```bash
# 方法1：双击运行
双击 kohya_ss 目录下的 gui.bat

# 方法2：命令行启动
cd [你的kohya_ss路径]
.\gui.bat
```

启动后浏览器会自动打开界面（通常是 `http://127.0.0.1:7860`）

---

### 1.2 进入打标界面

1. 点击顶部 **"Utilities"** 标签页
2. 点击左侧 **"Captioning"** 子标签

界面应显示打标工具选项。

---

### 1.3 配置 WD14 Tagger

**填写以下参数：**

| 参数名称 | 设置值 | 说明 |
|---------|--------|------|
| **Model** | `WD14 Tagger` | 适合风景/插画风格 |
| **Image folder** | `[你的图片文件夹路径]` | 点击浏览按钮选择 |
| **Threshold** | `0.35` | 置信度阈值，越低标签越多 |
| **Remove underscore** | ✅ 勾选 | 将 `blue_sky` 转为 `blue sky` |
| **Recursive** | 根据需要 | 如图片在子文件夹则勾选 |
| **Caption extension** | `.txt` | 默认即可 |

---

### 1.4 执行自动打标

1. 点击页面下方 **"Caption images"** 按钮
2. 等待处理完成（17张图约1-2分钟）
3. 观察终端输出，确认无错误

**完成标志：**
- 每张图片旁生成同名 `.txt` 文件
- 例如：`image01.jpg` → `image01.txt`

---

### 1.5 验证打标结果

随机打开一个 `.txt` 文件查看内容，示例：

```
scenery, no humans, outdoors, tree, mountain, cloud, sky, east asian architecture, building, bridge, water, river, sunset, fog, traditional
```

✅ **确认有内容且标签合理即可进入下一步**

---

## 步骤二：编辑标签（1-2小时，核心步骤）

### 2.1 理解标签编辑原则

**🔑 核心原则：反向思维**
- **删除你想让LoRA学习的特征** → 让模型把这些特征绑定到触发词
- **保留你希望灵活变化的元素** → 保持通用性

---

### 2.2 古风风景标签处理策略

#### ❌ 需要删除的标签（古风特征）

删除以下类型的标签，让模型学习古风风格：

**建筑风格类：**
- `east asian architecture`
- `ancient chinese architecture`
- `chinese style`
- `traditional`
- `asian architecture`

**古风元素类：**
- `pagoda`（塔）
- `pavilion`（亭）
- `temple`（寺庙）
- `shrine`（神社）
- `torii`（鸟居）
- `lantern`（灯笼）

**艺术风格类：**
- `ink painting`
- `sumi-e`（水墨画）
- `chinese painting`
- `traditional media`

---

#### ✅ 需要保留的标签（通用元素）

保留这些标签，让生成结果更灵活：

**场景基础类：**
- `scenery`
- `outdoors` / `indoors`
- `no humans` / `1girl` / `1boy`

**自然元素类：**
- `mountain`, `tree`, `water`, `river`, `lake`
- `sky`, `cloud`, `sun`, `moon`
- `flower`, `grass`, `stone`

**构图/视角类：**
- `wide shot`, `from above`, `depth of field`
- `blurry background`, `bokeh`

**天气/光线类：**
- `sunset`, `sunrise`, `night`, `day`
- `fog`, `mist`, `rain`, `snow`
- `blue sky`, `cloudy sky`

---

### 2.3 添加触发词

在每个 `.txt` 文件的**最前面**添加触发词：

**推荐触发词选择：**
- `gufeng`（拼音，简洁）
- `cnstyle`（中国风格）
- `gfw`（古风简写）
- `ancientcn`（古代中国）

**选择原则：**
- 稀有token（避免与常见词冲突）
- 易记、简短
- 统一使用一个触发词

---

### 2.4 标签编辑实例

**原始标签（自动生成）：**
```
scenery, no humans, outdoors, tree, mountain, cloud, sky, east asian architecture, building, bridge, water, river, sunset, fog, traditional, ancient chinese architecture, pagoda
```

**编辑后（推荐版本）：**
```
gufeng, scenery, no humans, outdoors, tree, mountain, cloud, sky, building, bridge, water, river, sunset, fog
```

**删除了：**
- `east asian architecture`
- `traditional`
- `ancient chinese architecture`
- `pagoda`

**保留了：**
- 通用场景词（`scenery`, `outdoors`）
- 自然元素（`tree`, `mountain`, `water`）
- 天气光线（`sunset`, `fog`）
- 通用建筑词（`building`, `bridge`）

---

### 2.5 批量编辑方法

#### 方法1：手动编辑（推荐新手）

1. 使用 **Notepad++** 或 **VSCode** 打开所有 `.txt` 文件
2. 对每个文件执行：
   - 在最前面添加 `gufeng, `
   - 删除古风特征标签
   - 保存文件

#### 方法2：正则表达式批量替换（高效）

在 VSCode/Notepad++ 中：

**步骤1：添加触发词**
- 查找：`^`（行首）
- 替换为：`gufeng, `
- 全部替换

**步骤2：删除古风标签**
- 查找：`(east asian architecture|ancient chinese architecture|traditional|pagoda|pavilion|temple|chinese style|ink painting), ?`
- 启用正则表达式模式
- 替换为：空
- 全部替换

#### 方法3：使用专业工具（推荐进阶用户）

**BooruDatasetTagManager（独立工具）：**
- 下载地址：https://github.com/starik222/BooruDatasetTagManager
- 可视化批量编辑、排序、过滤标签
- 支持正则表达式搜索替换

**Dataset Tag Editor（A1111扩展）：**
- 如果你安装了 Stable Diffusion WebUI
- Extensions → Dataset Tag Editor
- 图形化批量管理

---

### 2.6 质量检查

编辑完成后，随机抽查3-5个文件确认：

- [ ] 所有文件都以 `gufeng,` 开头
- [ ] 已删除古风特征标签
- [ ] 保留了通用场景和元素标签
- [ ] 标签之间用英文逗号+空格分隔
- [ ] 无拼写错误

---

## 步骤三：组织数据集文件夹（15分钟）

### 3.1 创建训练文件夹结构

**标准结构：**
```
train_data/
└── 20_gufeng/
    ├── image01.jpg
    ├── image01.txt
    ├── image02.jpg
    ├── image02.txt
    ├── image03.jpg
    ├── image03.txt
    └── ... (共17对文件)
```

---

### 3.2 文件夹命名规则

**格式：** `[重复次数]_[触发词或描述]`

**示例：**
- `20_gufeng` ✅ 推荐
- `15_cnstyle` ✅
- `25_ancient_chinese_landscape` ✅

**重复次数选择：**
- **17张图推荐：** 15-25次
- 建议值：**20次**
- 计算逻辑：重复次数 × 图片数 = 每个epoch的训练步数

---

### 3.3 整理文件

**步骤：**
1. 在合适位置创建 `train_data` 文件夹
2. 在其中创建 `20_gufeng` 子文件夹
3. 将17张图片和对应的17个 `.txt` 文件移入
4. 确认文件配对正确

**快速验证命令（可选）：**
```bash
cd train_data/20_gufeng
dir  # Windows
ls   # Linux/Mac
```

确认输出显示34个文件（17图片 + 17文本）

---

### 3.4 文件命名建议

**推荐规范命名：**
- `001.jpg`, `001.txt`
- `002.jpg`, `002.txt`
- ...
- `017.jpg`, `017.txt`

**重命名工具推荐：**
- Windows: **Bulk Rename Utility**
- 跨平台: **PowerRename**（Windows PowerToys）

---

## 步骤四：配置 kohya_ss 训练参数（30分钟）

### 4.1 打开训练界面

1. 返回 kohya_ss GUI
2. 点击顶部 **"LoRA"** 标签页
3. 准备填写配置参数

---

### 4.2 基础设置（Folders）

**必填项：**

| 参数 | 路径/名称 | 示例 |
|------|-----------|------|
| **Image folder** | `train_data` 目录的完整路径 | `D:\AI\train_data` |
| **Output folder** | LoRA保存目录 | `D:\AI\output\gufeng_lora` |
| **Model output name** | 模型文件名前缀 | `gufeng_style_v1` |
| **Logging folder** | 日志目录（可选） | 留空或自定义 |

---

### 4.3 模型设置（Model）

| 参数 | 值 | 说明 |
|------|-----|------|
| **Pretrained model name or path** | `D:\ComfyUI\models\checkpoints\SDXL\sd_xl_base_1.0.safetensors` | SDXL基础模型路径 |
| **VAE** | `D:\ComfyUI\models\vae\sdxl_vae.safetensors` | 可选，留空则使用模型内置VAE |
| **Train model type** | `SDXL` | 自动识别 |

---

### 4.4 训练参数（Parameters）

#### 分辨率和批次

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **Resolution** | `1024,1024` | SDXL标准分辨率 |
| **Train batch size** | `2` | RTX 4090 推荐值 |
| **Epochs** | `20` | 建议20个epoch，后期选最佳 |
| **Save every N epochs** | `1` | 每个epoch保存一次 |

---

#### 学习率（Learning Rate）

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **Learning rate** | `8e-5` 或 `0.00008` | 风格LoRA可稍低 |
| **UNet learning rate** | `8e-5` | 同上 |
| **Text Encoder learning rate** | `4e-5` | 一般是UNet的一半 |
| **LR Scheduler** | `cosine` | 余弦退火，平滑降低学习率 |
| **LR warmup (% of steps)** | `10` | 前10%步数预热 |

---

#### 网络结构

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **Network Rank (Dim)** | `64` | 风格推荐64或128 |
| **Network Alpha** | `32` | 通常是Rank的一半 |
| **Conv Rank (Dim)** | `64` | 与Network Rank相同 |
| **Conv Alpha** | `32` | 与Network Alpha相同 |

**Rank选择参考：**
- Rank 32: 文件约40MB，适合简单风格
- Rank 64: 文件约70MB，**推荐古风风景**
- Rank 128: 文件约140MB，适合复杂风格

---

#### 优化器（Optimizer）

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **Optimizer** | `AdamW8bit` | 节省30% VRAM，效果好 |
| **Optimizer extra arguments** | 留空 | 使用默认值 |

**其他可选优化器：**
- `AdamW`: 标准优化器，VRAM占用高
- `Prodigy`: 自适应学习率（需设置LR=1）

---

### 4.5 精度设置（Precision）

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **Mixed precision** | `bf16` | RTX 4090原生支持，数值稳定 |
| **Save precision** | `fp16` | 节省文件大小 |
| **Full bf16 training** | ❌ 不勾选 | 混合精度已足够 |

---

### 4.6 高级设置（Advanced Configuration）

#### 缓存优化（强烈推荐全部开启）

| 参数 | 勾选 | 效果 |
|------|------|------|
| **Cache latents** | ✅ | 加速40%，必开 |
| **Cache latents to disk** | ✅ | 减少内存占用 |
| **Cache text encoder outputs** | ✅ | 加速编码过程 |

---

#### 训练优化

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **Gradient checkpointing** | ❌ 不勾选 | RTX 4090 24GB不需要，开启反而降速 |
| **Gradient accumulation steps** | `1` | Batch size=2已足够 |
| **Min SNR gamma** | `5` | 改善训练稳定性 |
| **Network dropout** | `0.1` | 防止过拟合，17张图建议开启 |
| **Scale weight norms** | `1` | 权重归一化 |

---

#### Noise Offset（噪声偏移）

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **Noise offset type** | `Multires` | 多分辨率噪声 |
| **Multires noise iterations** | `8` | 迭代次数 |
| **Multires noise discount** | `0.3` | 衰减系数 |

---

#### CLIP Skip

| 参数 | 推荐值 | 说明 |
|------|--------|------|
| **Clip skip** | `2` | SDXL推荐值 |

---

### 4.7 完整参数速查表

**快速配置清单（复制填写）：**

```
【Folders】
Image folder: D:\AI\train_data
Output folder: D:\AI\output\gufeng_lora
Model output name: gufeng_style_v1

【Model】
Pretrained model: D:\ComfyUI\models\checkpoints\SDXL\sd_xl_base_1.0.safetensors
VAE: D:\ComfyUI\models\vae\sdxl_vae.safetensors

【Parameters】
Resolution: 1024,1024
Train batch size: 2
Epochs: 20
Save every N epochs: 1

Learning rate: 8e-5
UNet LR: 8e-5
Text Encoder LR: 4e-5
LR Scheduler: cosine
LR warmup: 10

Network Rank: 64
Network Alpha: 32
Conv Rank: 64
Conv Alpha: 32

Optimizer: AdamW8bit

【Precision】
Mixed precision: bf16
Save precision: fp16

【Advanced】
✅ Cache latents
✅ Cache latents to disk
✅ Cache text encoder outputs
❌ Gradient checkpointing

Min SNR gamma: 5
Network dropout: 0.1
Scale weight norms: 1

Noise offset type: Multires
Multires noise iterations: 8
Multires noise discount: 0.3

Clip skip: 2
```

---

## 步骤五：开始训练（2-3小时）

### 5.1 训练前最后检查

**确认清单：**
- [ ] `train_data/20_gufeng/` 包含 17 张图片 + 17 个 txt 文件
- [ ] 所有 txt 文件已编辑（触发词 + 删除特征标签）
- [ ] Output folder 路径正确且有写入权限
- [ ] SDXL 基础模型路径正确
- [ ] RTX 4090 驱动最新（Studio 555.xx+ 或 Game Ready 最新版）

---

### 5.2 启动训练

1. 滚动到页面最底部
2. 点击 **"Start training"** 按钮
3. 观察终端输出

**正常启动标志：**
```
Loading model: D:\ComfyUI\models\checkpoints\SDXL\sd_xl_base_1.0.safetensors
Loading VAE...
Preparing dataset...
Found 17 images in 20_gufeng
Starting training...
Epoch 1/20, Step 1/170: loss=0.0852
```

---

### 5.3 训练时长估算

**计算公式：**
- 总步数 = (图片数 × 重复次数 × Epochs) / Batch Size
- 总步数 = (17 × 20 × 20) / 2 = **3,400 步**

**RTX 4090 速度：**
- SDXL 1024×1024, batch=2, dim=64: 约 **2-4 秒/步**
- 预计总时间：3,400 × 3秒 ≈ **10,200秒 ≈ 2.8小时**

**实际时间：2-3.5小时**（首次加载模型需额外时间）

---

### 5.4 监控训练进度

#### 终端输出关键信息

**正常Loss曲线：**
```
Epoch 1/20, Step 10/170: loss=0.0823
Epoch 1/20, Step 20/170: loss=0.0764
Epoch 1/20, Step 30/170: loss=0.0698
...
Epoch 5/20, Step 100/170: loss=0.0421
Epoch 10/20, Step 200/170: loss=0.0312
Epoch 20/20, Step 3400/170: loss=0.0198
```

**Loss值参考：**
- 初始值：0.06-0.10（正常）
- 训练中期：0.03-0.05
- 训练后期：0.01-0.03
- **过低（<0.01）可能过拟合**

---

#### 使用 TensorBoard（可选）

如果 kohya_ss 配置了日志目录：

```bash
# 新开终端
cd kohya_ss
tensorboard --logdir=[logging folder路径]
```

浏览器访问 `http://localhost:6006` 查看可视化曲线

---

### 5.5 训练期间注意事项

**可以做的事：**
- ✅ 浏览网页、看视频（不要开硬件加速）
- ✅ 轻量办公（文档编辑）
- ✅ 监控GPU温度（保持<85°C）

**不要做：**
- ❌ 运行其他GPU密集任务（游戏、3D渲染）
- ❌ 关闭训练终端窗口
- ❌ 电脑进入睡眠模式
- ❌ 断开kohya_ss的GUI网页（可最小化但不要关闭浏览器）

**建议设置：**
- Windows电源计划 → 高性能
- 屏幕保护程序 → 关闭
- 系统睡眠 → 从不

---

### 5.6 训练完成标志

**终端输出：**
```
Epoch 20/20 finished.
Saving model: gufeng_style_v1-000020.safetensors
Training complete!
Time taken: 2h 47m 32s
```

**输出文件夹内容：**
```
output/gufeng_lora/
├── gufeng_style_v1-000001.safetensors  (约70MB)
├── gufeng_style_v1-000002.safetensors
├── ...
├── gufeng_style_v1-000020.safetensors
└── last-state/  (最后状态文件，用于继续训练)
```

共20个LoRA文件（每个epoch一个）

---

## 步骤六：测试 LoRA（1小时）

### 6.1 复制 LoRA 文件到 ComfyUI

**方法1：测试单个 epoch**
```
复制: output/gufeng_lora/gufeng_style_v1-000010.safetensors
到: D:\ComfyUI\models\loras\gufeng_style_v1-e10.safetensors
```

**方法2：复制全部 epoch（推荐）**
```
复制: output/gufeng_lora/*.safetensors
到: D:\ComfyUI\models\loras\gufeng\
```

---

### 6.2 在 ComfyUI 中创建测试工作流

#### 基础测试工作流节点

**必需节点：**
1. **CheckpointLoaderSimple** → 加载 SDXL Base 模型
2. **LoraLoader** → 加载你的 LoRA
3. **CLIPTextEncode (Positive)** → 正向提示词
4. **CLIPTextEncode (Negative)** → 负向提示词
5. **EmptyLatentImage** → 设置为 1024×1024
6. **KSampler** → 采样器
7. **VAEDecode** → 解码图像
8. **SaveImage** → 保存结果

---

#### LoRA 节点配置

**Load LoRA 节点：**
- **lora_name**: 选择你的 LoRA 文件
- **strength_model**: `1.0`（全强度测试）
- **strength_clip**: `1.0`

---

### 6.3 测试提示词模板

#### 测试1：基础古风风景

**正向提示词：**
```
gufeng, scenery, mountain, temple on cliff, waterfall, mist, sunrise, dramatic lighting, masterpiece, best quality
```

**负向提示词：**
```
modern, contemporary, western architecture, people, text, watermark, low quality, blurry
```

**KSampler 设置：**
- Steps: 25
- CFG: 7.0
- Sampler: dpmpp_2m_sde_gpu
- Scheduler: karras
- Seed: 随机

---

#### 测试2：夜景古建筑

**正向提示词：**
```
gufeng, scenery, ancient pavilion, night, moon, stars, lanterns, river reflection, atmospheric, cinematic
```

---

#### 测试3：雨雾山林

**正向提示词：**
```
gufeng, scenery, misty mountains, rain, forest, stone bridge, wet ground, moody atmosphere, depth of field
```

---

#### 测试4：无触发词对比测试

**正向提示词（不含 gufeng）：**
```
scenery, mountain, temple, waterfall, sunrise
```

**目的：** 确认触发词 `gufeng` 是否有效激活古风特征

---

### 6.4 对比不同 Epoch

**推荐测试的 epoch：**
- Epoch 5（早期）
- Epoch 10（中期）
- Epoch 15（中后期）
- Epoch 20（最终）

**使用相同种子（seed）生成对比图**

**评估标准：**
- ✅ **最佳epoch**：古风特征明显，但构图灵活多样
- ❌ **过拟合**：生成图与训练图过于相似，缺乏变化
- ❌ **欠拟合**：古风特征不明显，与普通风景无区别

---

### 6.5 调整 LoRA 强度

如果 Epoch 选择正确但效果仍需调整：

**强度对比测试：**
- strength_model: `0.5` → 轻微古风化
- strength_model: `0.75` → 适中
- strength_model: `1.0` → 强烈古风
- strength_model: `1.2` → 过度增强（可能失真）

**推荐范围：** 0.6 - 1.0

---

### 6.6 问题诊断与解决

#### 问题1：古风特征不明显

**可能原因：**
- Epoch 太早（选择更晚的 epoch）
- LoRA 强度太低（提高到 1.0）
- 训练图片风格不统一

**解决方案：**
- 测试 epoch 15-20
- 检查是否正确使用触发词 `gufeng`
- 如需重新训练：提高学习率到 1e-4

---

#### 问题2：过拟合（生成图与训练图太像）

**症状：**
- 总是生成训练集中相似的构图
- 改变提示词效果不明显
- 细节与训练图几乎一致

**解决方案：**
- 选择更早的 epoch（5-12）
- 降低 LoRA 强度到 0.6-0.8
- 如需重新训练：
  - 降低学习率到 5e-5
  - 增加 network_dropout 到 0.2
  - 减少 epochs 到 15

---

#### 问题3：生成图质量差/模糊

**可能原因：**
- 训练图质量问题
- CFG 值不合适
- VAE 问题

**解决方案：**
- 调整 CFG（尝试 5.0-9.0）
- 确认使用 SDXL VAE
- 检查采样步数（增加到 30-40）

---

#### 问题4：触发词无效

**测试方法：**
1. 不用触发词生成一张图
2. 加上触发词生成对比图
3. 如果无区别，触发词未生效

**解决方案：**
- 检查所有 txt 文件是否都添加了触发词
- 确认触发词拼写一致（大小写敏感）
- 如需重新训练：确保触发词在 caption 最前面

---

### 6.7 最终选择

**测试完成后：**
1. 选择效果最佳的 epoch
2. 重命名为正式版本：
   ```
   gufeng_style_v1-000015.safetensors
   → gufeng_landscape_lora_v1.0.safetensors
   ```
3. 保留该文件，删除其他 epoch（可选）
4. 备份到安全位置

---

## 步骤七：迭代优化（可选）

### 7.1 何时需要重新训练

**满足以下条件之一：**
- [ ] 所有 epoch 都过拟合或欠拟合
- [ ] 古风特征不符合预期
- [ ] 想要更精细的风格控制
- [ ] 收集到更多高质量训练图

---

### 7.2 参数调整方向

#### 如果过拟合：

| 参数 | 原值 | 调整为 |
|------|------|--------|
| Learning rate | 8e-5 | 5e-5 或 6e-5 |
| Epochs | 20 | 15 |
| Network dropout | 0.1 | 0.2 或 0.3 |
| Network Rank | 64 | 32（降低复杂度）|

---

#### 如果欠拟合：

| 参数 | 原值 | 调整为 |
|------|------|--------|
| Learning rate | 8e-5 | 1e-4 |
| Epochs | 20 | 25 或 30 |
| Network Rank | 64 | 128（增加容量）|
| Repeat | 20 | 25 |

---

#### 如果想要更强风格：

**标签编辑策略：**
- 删除更多风格相关标签
- 只保留最基础的场景词（如 `scenery`, `outdoors`）
- 增强触发词权重（在 caption 中重复 2 次）

**示例：**
```
gufeng, gufeng, scenery, mountain, water
```

---

### 7.3 增加训练数据

**如果收集到更多图片：**

**建议图片数量：**
- 最优：30-50 张
- 可接受：20-30 张
- 当前：17 张（偏少）

**新增图片后调整：**
- Repeat 次数：降低到 15（避免过拟合）
- Epochs：可保持 20 或提高到 25

---

## 附录A：常见问题FAQ

### Q1: 训练中途中断怎么办？

**解决方案：**
- kohya_ss 不支持自动断点续训
- 可以使用已保存的 epoch 继续（如从 epoch 10 重新训练）
- 建议：训练前确保电脑不会休眠/断电

---

### Q2: VRAM 不足/OOM 错误

**报错示例：**
```
CUDA out of memory. Tried to allocate X GB
```

**解决方案：**
1. 降低 batch size 到 1
2. 降低分辨率到 768×768（SDXL 不推荐，会影响质量）
3. 确认关闭了其他占用 GPU 的程序
4. 启用 `gradient_checkpointing`（会降速但省VRAM）

---

### Q3: 训练速度很慢（>10秒/步）

**可能原因：**
- 未启用 cache 选项
- 使用了 fp32 精度
- 磁盘 I/O 瓶颈

**解决方案：**
- 确认 `Cache latents` 已勾选
- 使用 bf16 混合精度
- 将训练数据放到 SSD 而非 HDD

---

### Q4: 生成的图完全不像古风

**排查步骤：**
1. 检查是否使用了触发词 `gufeng`
2. 确认 LoRA 强度设置为 1.0
3. 测试更晚的 epoch（15-20）
4. 检查训练时终端是否有错误信息

**可能需要重新训练：**
- 标签编辑有误（未删除古风特征标签）
- 学习率太低
- Epochs 太少

---

### Q5: 可以在 SD 1.5 模型上使用吗？

**不可以！**
- SDXL LoRA 只能用于 SDXL 模型
- SD 1.5 LoRA 只能用于 SD 1.5 模型
- 如需 SD 1.5 版本，需使用 SD 1.5 base 重新训练

---

### Q6: 如何分享 LoRA？

**推荐平台：**
- **Civitai**: https://civitai.com （最大的 AI 模型社区）
- **HuggingFace**: https://huggingface.co
- **吐司**: https://tusiart.com （中文社区）

**分享建议：**
- 附上示例图（生成图 + 提示词）
- 说明触发词和推荐强度
- 标注训练参数和图片数量
- 提供使用指南

---

### Q7: 训练 LoRA 需要多少次才能成功？

**现实情况：**
- 第一次很少完美成功
- 通常需要 2-3 次迭代
- 有经验后可以一次成功

**正常学习曲线：**
- 第1次：理解流程，效果不佳
- 第2次：调整参数，效果改善
- 第3次：精细调优，达到满意效果

**不要气馁！每次都是学习进步。**

---

## 附录B：工具和资源清单

### 必备工具

| 工具 | 用途 | 下载链接 |
|------|------|----------|
| **kohya_ss** | LoRA 训练 | https://github.com/bmaltais/kohya_ss |
| **ComfyUI** | 图像生成 | https://github.com/comfyanonymous/ComfyUI |
| **Notepad++** | 文本编辑 | https://notepad-plus-plus.org |
| **VSCode** | 代码编辑 | https://code.visualstudio.com |

---

### 可选工具

| 工具 | 用途 | 下载链接 |
|------|------|----------|
| **BooruDatasetTagManager** | 标签批量编辑 | https://github.com/starik222/BooruDatasetTagManager |
| **Bulk Rename Utility** | 批量重命名 | https://www.bulkrenameutility.co.uk |
| **GPU-Z** | 显卡监控 | https://www.techpowerup.com/gpuz/ |
| **MSI Afterburner** | GPU 超频/监控 | https://www.msi.com/Landing/afterburner |

---

### 学习资源

**文档：**
- kohya_ss 官方文档: https://github.com/bmaltais/kohya_ss/wiki
- ComfyUI 示例: https://comfyanonymous.github.io/ComfyUI_examples/

**社区：**
- Civitai 论坛: https://civitai.com/articles
- Reddit r/StableDiffusion: https://reddit.com/r/StableDiffusion
- Discord 社区: https://discord.gg/comfyui

**中文资源：**
- B站搜索："LoRA训练教程"
- 知乎话题："Stable Diffusion LoRA"

---

### 模型资源

**基础模型下载：**
- SDXL Base: https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0
- SDXL VAE: https://huggingface.co/stabilityai/sdxl-vae
- DreamShaper: https://civitai.com/models/4384

---

## 附录C：训练日志模板

**建议记录每次训练：**

```
=== LoRA 训练记录 ===

【基本信息】
训练日期：2025-XX-XX
模型名称：gufeng_style_v1
训练主题：古风风景

【数据集】
图片数量：17 张
分辨率范围：1024×1024
重复次数：20
触发词：gufeng

【训练参数】
基础模型：SDXL Base 1.0
Resolution：1024×1024
Batch Size：2
Epochs：20
Learning Rate：8e-5
Network Rank：64
Optimizer：AdamW8bit
Mixed Precision：bf16

【训练结果】
总时长：2h 45m
最终 Loss：0.0213
最佳 Epoch：15
问题：轻微过拟合

【测试评估】
古风特征：★★★★☆ (4/5)
多样性：★★★☆☆ (3/5)
图像质量：★★★★☆ (4/5)

【下次改进】
1. 降低学习率到 6e-5
2. 增加 dropout 到 0.2
3. 减少 epochs 到 15
```

---

## 总结

**完整流程回顾：**

1. ✅ **自动打标**：使用 WD14 Tagger（30分钟）
2. ✅ **编辑标签**：删除特征 + 添加触发词（1-2小时）
3. ✅ **组织数据集**：创建 `20_gufeng` 文件夹（15分钟）
4. ✅ **配置参数**：填写 kohya_ss 训练设置（30分钟）
5. ✅ **开始训练**：等待完成（2-3小时）
6. ✅ **测试 LoRA**：对比不同 epoch（1小时）
7. ✅ **迭代优化**：根据结果调整（可选）

**关键成功要素：**
- 🎯 **标签编辑**：删除想保留的特征
- 🎯 **触发词设计**：稀有、一致、易记
- 🎯 **参数配置**：RTX 4090 优化设置
- 🎯 **耐心测试**：对比多个 epoch 选最佳

**预期成果：**
- 生成古风风景图时使用触发词 `gufeng`
- LoRA 强度 0.6-1.0 可调节风格强度
- 保持构图和元素的灵活性
- 文件大小约 70MB（Rank 64）

---

**现在开始你的 LoRA 训练之旅吧！祝你成功！🚀**

---

## 文档版本信息

**版本**：v1.0
**创建日期**：2025年
**适用于**：RTX 4090 + kohya_ss + SDXL
**作者**：Claude Code

如有问题，请参考 routine.md 或在社区提问。
