# Compaction

> **Last updated:** 2026-12-28 Asia/Bangkok (UTC+07:00)

Claude Code และ Codex ตั้งให้ compact ที่ราว 400k token เพื่อไม่ให้ context ยาวจนแต่ละเทิร์นใช้ token มาก ส่วน OpenCode ใช้ค่าเริ่มต้นที่คิดจาก window ของแต่ละโมเดล ส่วนที่หายตอน compact กลับมาอ่านจาก `wiki/` ได้ เพราะกฎ `## Wiki` ให้จดทันทีและอ่านใหม่หลัง compact

- **Claude Code** ตั้ง `"autoCompactWindow": 400000` ใน `~/.claude/settings.json` ใช้กับทุกโมเดล และไม่เกิน window ของแต่ละโมเดล ขนาดที่บันทึกรายโมเดลไว้ใน `modelSettings` ด้วย `/autocompact` จะมาก่อนค่านี้ ค่าเริ่มต้น `auto` ของโมเดล 1M รุ่นปัจจุบันเป็น 400k อยู่แล้ว ค่านี้กันไว้เผื่อ `auto` ของรุ่นหลังเปลี่ยน ที่ 400k จะ compact จริงที่ราว 367k ตรวจด้วย `/autocompact` แบบไม่ใส่ค่า [เอกสาร Claude Code](https://code.claude.com/docs/en/model-config#set-the-auto-compact-window)
- **Codex** ตั้ง `model_auto_compact_token_limit = 400000` ใน `~/.codex/config.toml` ต้องวางก่อนหัวข้อ `[...]` แรก ไม่อย่างนั้นจะกลายเป็นค่าของหัวข้อนั้น Codex ไม่ให้ค่านี้เกิน 90% ของ window เอง `gpt-6.2-sol` (500k) จึง compact ที่ 400k แทน 450k ส่วนโมเดล 272k ยังใช้ค่าเดิมที่ราว 245k [เอกสาร Codex](https://developers.openai.com/codex/config-reference)
- **OpenCode** กันที่ว่าง `compaction.buffer` ไว้ 32,000 token ใน [global.jsonc](../config/opencode/global.jsonc) แล้ว compact เมื่อใช้ input window ส่วนที่เหลือจนเต็ม Claude ผ่าน `claude-agent` (window 432,000) จึง **compact ที่ 400,000** ส่วนโมเดลอื่นขึ้นกับ window ของตัวเองตามตารางด้านล่าง ดู [วิธีติดตั้งและตรวจค่า](opencode.md) และ [วิธีคำนวณของ OpenCode](https://opencode.ai/docs/compaction/#window)

| โมเดลใน OpenCode | Input ที่ใช้คำนวณ | จุดเริ่ม compact |
| --- | ---: | ---: |
| Claude Opus / Sonnet ผ่าน `claude-agent` | 432,000 | **400,000** |
| GPT-6.2 Sol, GPT-6.1 Sol / Terra รวมรุ่น Fast | 500,000 | 468,000 |
| GPT-6.3 Astra | 272,000 | 240,000 |

OpenCode ใช้ `limit.input` โดยมี `limit.context` เป็นเพดาน แล้วหัก `buffer` ออก template ไม่จำกัด input รายโมเดล เพราะรายชื่อโมเดลเปลี่ยนตามการอัปเดต โมเดลที่ window ใหญ่กว่า 432,000 จึง compact ช้ากว่า 400,000 และรุ่นที่ window เล็กกว่าจะ compact เร็วกว่า
