#!/usr/bin/env python3
import json

# 读取配置
with open('D:/LoRA_Training/config_gufeng_sdxl.json', 'r', encoding='utf-8') as f:
    config = json.load(f)

# 修复显存问题
config['train_batch_size'] = 1        # 降低 batch size
config['save_state'] = False           # 关闭 save_state (节省显存)

# 保存
with open('D:/LoRA_Training/config_gufeng_sdxl.json', 'w', encoding='utf-8') as f:
    json.dump(config, f, indent=2)

print("Fixed OOM issue:")
print(f"- optimizer: {config['optimizer']}")
print(f"- train_batch_size: {config['train_batch_size']}")
print(f"- save_state: {config['save_state']}")
