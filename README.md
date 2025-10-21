# 古风风景 LoRA 训练项目

本项目用于训练一个专门生成古风风景图像的LoRA模型。通过17张精心准备的古风风景图，训练出的LoRA能够生成具有古风特色的风景图像。

## 📋 项目概述

- **项目名称**：古风风景LoRA (Gufeng Landscape LoRA)
- **训练模型**：基于SDXL 1.0的LoRA模型
- **训练数据**：17张古风风景图片
- **触发词**：`gufeng`
- **模型类型**：Standard LoRA
- **网络维度**：64
- **输出格式**：safetensors

## 📁 项目结构

```
LoRA_Training/
├── config_gufeng_sdxl.json          # 训练配置文件 (JSON)
├── config_gufeng_sdxl.json.backup   # 训练配置备份文件
├── config_gufeng_sdxl.toml          # 训练配置文件 (TOML)
├── config_gufeng_sdxl_fixed.toml    # 修复后的配置文件
├── README.md                        # 本说明文件
├── .gitignore                       # Git忽略配置
├── optimize_config.py              # 配置文件优化脚本
├── fix_oom.py                      # OOM问题修复脚本
├── 优化配置说明.md                  # 配置优化说明文档
├── docs/                           # 文档目录
│   ├── 古风风景LoRA训练操作手册.md
│   ├── 训练配置说明.md
│   ├── 测试指南_开始测试.md
│   └── 训练前检查清单.md
├── scripts/                        # 脚本目录
│   ├── process_tags.py             # 标签处理脚本
│   └── rename_and_organize.py      # 文件重命名和整理脚本
├── train_data/                     # 训练数据目录
├── output/                         # 输出目录
├── output_v1/                      # 输出目录 (V1)
└── logs/                           # 日志目录
```

## ⚙️ 训练配置

### 主要参数
- **基础模型**: SDXL Base 1.0 (约6.9GB)
- **网络维度**: 64
- **卷积维度**: 64
- **学习率**: 8e-5 (UNet), 4e-5 (Text Encoder)
- **批次大小**: 1
- **分辨率**: 1024x1024
- **训练轮数**: 20
- **优化器**: AdamW8bit
- **混合精度**: bf16
- **缓存**: 启用latents和text encoder输出缓存

### 特殊设置
- 启用多分辨率噪声 (Multires noise)
- 使用余弦学习率调度器
- 网络dropout设置为0.1防止过拟合
- Clip skip设置为2 (SDXL推荐)

## 🚀 快速开始

### 环境要求
- Python 3.10+
- PyTorch 2.0+
- Kohya_ss 训练工具
- RTX 4090或类似显卡 (至少24GB VRAM)
- SDXL Base 1.0模型文件

### 训练步骤

1. **准备环境**:
   ```bash
   # 安装kohya_ss (如果尚未安装)
   git clone https://github.com/bmaltais/kohya_ss.git
   cd kohya_ss
   pip install -r requirements.txt
   ```

2. **准备数据**:
   - 将训练图片放在 `train_data/` 目录
   - 确保每张图片都有相应的 `.txt` 描述文件
   - 在每个描述文件开头添加触发词 `gufeng`

3. **修改配置文件**:
   - 编辑 `config_gufeng_sdxl.toml` 中的基础模型路径
   - 确认 `pretrained_model_name_or_path` 为你的SDXL模型路径
   - 确认 `image_dir` 为你的训练数据路径

4. **启动训练**:
   ```bash
   # 启动kohya_ss GUI
   cd kohya_ss
   .\gui.bat
   
   # 在GUI中加载配置文件 config_gufeng_sdxl.toml
   # 点击 "Start training" 开始训练
   ```

## 🧰 实用脚本

- `optimize_config.py`: 优化配置文件参数
- `fix_oom.py`: 解决显存溢出问题
- `scripts/process_tags.py`: 处理标签文件
- `scripts/rename_and_organize.py`: 文件重命名和整理

## 💡 使用技巧

### 触发词使用
- 在生成图像时使用 `gufeng` 作为触发词激活古风风格
- 推荐强度: 0.6-1.0
- 示例提示词: `gufeng, scenery, mountain, temple, waterfall, sunrise, masterpiece, best quality`

### 选择最佳Epoch
- 推荐使用第10-15个epoch的模型获得最佳平衡
- 早期epoch (5-7): 古风特征较轻，适合混合风格
- 晚期epoch (15-20): 古风特征强烈，可能过拟合

## 🔧 故障排除

### 显存不足 (OOM)
- 降低批次大小至1
- 启用梯度检查点 (`gradient_checkpointing`)
- 使用混合精度 (`bf16`)

### 训练速度慢
- 确保已启用缓存选项
- 使用SSD存储训练数据
- 确认混合精度设置为`bf16`

### 模型效果不佳
- 检查标签是否正确编辑
- 确认触发词`gufeng`在所有标签文件中存在且位置正确
- 考虑调整网络维度或学习率

## 📄 许可证

本项目遵循CC BY-NC 4.0许可证。

## 🤝 贡献

如需改进本项目，请提交PR或Issue。

## 📞 支持

如有问题，请查阅 `docs/` 目录下的详细文档或在相关社区寻求帮助。