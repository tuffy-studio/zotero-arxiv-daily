#!/bin/bash
cd /Users/jielun/Desktop/customize-arxiv-daily

uv run python main.py \
    --categories cs.CV cs.AI \
    --model deepseek-ai/DeepSeek-V3.2 \
    --description description.txt \
    --max_entries 50 \
    --max_paper_num 20 \
    --num_workers 4 \
    --save
