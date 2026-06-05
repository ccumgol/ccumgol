import os
import re
from datetime import datetime

src_dir = "/Users/gihyunpark/Library/Mobile Documents/iCloud~md~obsidian/Documents/ccumgolWiki/raw/ai-trends/reports"
dest_dir = "/Users/gihyunpark/Desktop/Playground/ChurchHome/content/korean/blog"

if not os.path.exists(dest_dir):
    os.makedirs(dest_dir)

files = [f for f in os.listdir(src_dir) if f.endswith('.md')]

pattern1 = re.compile(r'(?:\*\*|)?(?:작성일|작성 기준일|보고서 작성일|기준일|발행일)(?:\*\*|)?\s*:\s*\*?(\d{4})년\s*(\d{1,2})월\s*(\d{1,2})일')
pattern2 = re.compile(r'(?:\*\*|)?(?:작성일|작성 기준일|보고서 작성일|기준일|발행일)(?:\*\*|)?\s*:\s*\*?(\d{4})-(\d{2})-(\d{2})')

for filename in files:
    src_path = os.path.join(src_dir, filename)
    with open(src_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Remove existing frontmatter if present
    cleaned_content = content
    if content.startswith('---'):
        parts = content.split('---', 2)
        if len(parts) >= 3:
            cleaned_content = parts[2].strip()
    
    # Title from first H1 if available, otherwise filename without extension
    title = filename[:-3]
    h1_match = re.search(r'^#\s+(.+)$', cleaned_content, re.MULTILINE)
    if h1_match:
        title = h1_match.group(1).strip()
        # Strip first H1 line to avoid title duplication in Hugo
        cleaned_content = re.sub(r'^#\s+.+$', '', cleaned_content, count=1, flags=re.MULTILINE).strip()
    
    # Extract date
    date_str = ""
    match1 = pattern1.search(content)
    match2 = pattern2.search(content)
    
    if match1:
        year, month, day = match1.groups()
        date_str = f"{year}-{int(month):02d}-{int(day):02d}T00:00:00Z"
        date_obj = datetime.strptime(f"{year}-{int(month):02d}-{int(day):02d}", "%Y-%m-%d")
    elif match2:
        year, month, day = match2.groups()
        date_str = f"{year}-{int(month):02d}-{int(day):02d}T00:00:00Z"
        date_obj = datetime.strptime(f"{year}-{int(month):02d}-{int(day):02d}", "%Y-%m-%d")
    else:
        # Fallback to date pattern in filename, e.g. "2026년 4월 1주차"
        num_matches = re.findall(r'\d+', filename)
        if len(num_matches) >= 2:
            year = num_matches[0]
            month = num_matches[1]
            date_str = f"{year}-{int(month):02d}-01T00:00:00Z"
            date_obj = datetime.strptime(f"{year}-{int(month):02d}-01", "%Y-%m-%d")
        else:
            date_str = datetime.utcnow().strftime("%Y-%m-%dT%H:%M:%SZ")
            date_obj = datetime.utcnow()

    # Form new slug filename
    slug = f"weekly-ai-trend-{date_obj.strftime('%Y-%m-%d')}"
    dest_filename = f"{slug}.md"
    dest_path = os.path.join(dest_dir, dest_filename)
    
    # Build new frontmatter
    new_frontmatter = f"""---
title: "{title}"
meta_title: "{title}"
description: "{title} - 주간 AI 트렌드 리포트"
date: {date_str}
image: "/images/image-placeholder.png"
categories: ["주간 AI 트렌드"]
tags: ["AI 트렌드", "테크 트렌드", "인공지능"]
draft: false
---

"""
    final_output = new_frontmatter + cleaned_content
    
    with open(dest_path, 'w', encoding='utf-8') as f:
        f.write(final_output)
    
    print(f"Imported: {filename} -> {dest_filename}")
