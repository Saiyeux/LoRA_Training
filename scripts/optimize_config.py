#!/usr/bin/env python3
import json

# 读取配置文件
with open('D:/LoRA_Training/config_gufeng_sdxl.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

# 应用优化
config['learning_rate'] = 6e-05
config['text_encoder_lr'] = 3e-05
config['unet_lr'] = 6e-05

# 保存配置
with open('D:/LoRA_Training/config_gufeng_sdxl.json', 'w', encoding='utf-8') as f:
    json.dump(config, f, indent=2)

print("✅ 配置优化完成！")
print(f"learning_rate: {config['learning_rate']}")
print(f"text_encoder_lr: {config['text_encoder_lr']}")
print(f"unet_lr: {config['unet_lr']}")
print(f"max_train_epochs: {config['max_train_epochs']}")
print(f"shuffle_caption: {config['shuffle_caption']}")
print(f"keep_tokens: {config['keep_tokens']}")
