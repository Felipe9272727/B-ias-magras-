#!/usr/bin/env python3
"""Mescla logs/reply_neon.json em logs/local_answers_01.json usando logs/pending_local.json."""
import json
from pathlib import Path

DIR_LOGS = Path(__file__).resolve().parent / "logs"
ARQ_PENDING = DIR_LOGS / "pending_local.json"
ARQ_REPLY = DIR_LOGS / "reply_neon.json"
ARQ_LOCAL = DIR_LOGS / "local_answers_01.json"

pending = json.loads(ARQ_PENDING.read_text(encoding="utf-8"))
lkey = pending["local_key"]
reply_txt = ARQ_REPLY.read_text(encoding="utf-8").strip()
reply_obj = json.loads(reply_txt)

local_data = {}
if ARQ_LOCAL.is_file():
    local_data = json.loads(ARQ_LOCAL.read_text(encoding="utf-8"))

local_data[lkey] = reply_obj
ARQ_LOCAL.write_text(json.dumps(local_data, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"Salvo {lkey} em {ARQ_LOCAL}")
