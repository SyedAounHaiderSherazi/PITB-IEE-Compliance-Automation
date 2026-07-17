from ollama import chat
from PIL import Image

# ==================================================
# CHANGE THIS TO YOUR IMAGE
# ==================================================

IMAGE_PATH = r"AL_MIR_QASIM_images\page_115.png"

# ==================================================
# DEBUG IMAGE SIZE
# ==================================================

img = Image.open(IMAGE_PATH)

print(f"\nImage Size: {img.width} x {img.height}")

# ==================================================
# QWEN TEST
# ==================================================

# prompt = """
# You are an expert chart and table extraction system.

# Analyze the entire page.

# For EACH chart on the page:

# 1. Extract chart title.
# 2. Extract X-axis label.
# 3. Extract Y-axis label.
# 4. Extract all visible values.
# 5. Extract values written on bars or lines.
# 6. Estimate values from axis/gridlines only if exact labels are missing.

# Return structured text.

# Format:

# CHART 1
# Title:
# X Axis:
# Y Axis:

# Data:
# year/value pairs

# ----------------

# CHART 2
# Title:
# X Axis:
# Y Axis:

# Data:
# year/value pairs

# Do NOT summarize.
# Do NOT explain trends.
# Only extract data.
# """

print("\nSending image to Qwen...\n")

# response = chat(
#     model="qwen2.5vl:7b",
#     messages=[
#         {
#             "role": "user",
#             "content": prompt,
#             "images": [IMAGE_PATH]
#         }
#     ],
#     options={
#         "num_ctx": 8192
#     }
# )


response = chat(
    model="qwen2.5vl:7b",
    messages=[
        {
            "role": "user",
            "content": """
You are an expert multilingual document extraction system.

The document contains Urdu and English text.

Instructions:

1. Read every visible piece of text.
2. Preserve Urdu exactly as written.
3. Preserve English exactly as written.
4. Preserve all numbers exactly.
5. Preserve dates exactly.
6. Preserve IDs exactly.
7. Preserve the table structure.
8. If multiple rows exist, extract every row.
9. Do NOT translate.
10. Do NOT summarize.
11. Do NOT infer missing values.

Return ONLY valid JSON.

Use this structure:

{
  "document_title": "",
  "document_type": "",
  "language": ["Urdu","English"],

  "metadata": {
  },

  "main_table": [
    {
    }
  ],

  "footer": {
  },

  "other_text": []
}

If a field does not exist, leave it empty.

Output ONLY JSON.""",
            "images": [IMAGE_PATH]
        }
    ],
    options={
        "temperature": 0,
        "num_ctx": 4096
    }
)
print("\n==========================")
print("MODEL OUTPUT")
print("==========================\n")

print(response["message"]["content"])

