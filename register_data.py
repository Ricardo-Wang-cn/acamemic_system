import json, os
  
LLAMA_PATH = "/root/autodl-tmp/LLaMA-Factory"
INFO_PATH = os.path.join(LLAMA_PATH, "data", "dataset_info.json")

# 读取现有配置
with open(INFO_PATH, "r", encoding="utf-8") as f:
    dataset_info = json.load(f)

# 添加我们的数据集
dataset_info["campus_qa"] = {
    "file_name": "campus_qa.json",
    "formatting": "alpaca",
    "columns": {
        "prompt": "instruction",
        "query": "input",
        "response": "output"
    }
}

# 写回文件
with open(INFO_PATH, "w", encoding="utf-8") as f:
    json.dump(dataset_info, f, ensure_ascii=False, indent=2)

print("✅ 数据集 campus_qa 已注册到 LlamaFactory！")
print(f"配置文件：{INFO_PATH}")

# 验证注册
with open(INFO_PATH, "r") as f:
    check = json.load(f)
if "campus_qa" in check:
    print("✅ 验证成功：campus_qa 已在配置文件中")
else:
    print("❌ 注册失败，请手动编辑文件")