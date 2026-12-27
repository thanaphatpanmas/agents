# Memory

> **Last updated:** 2026-12-27 Asia/Bangkok (UTC+07:00)

ใช้ `wiki/` ของแต่ละโปรเจกต์แทน memory อัตโนมัติ เพราะอ่าน แก้ และลบเองได้ และทุกเครื่องมือใช้ไฟล์ชุดเดียวกัน ตั้งด้วย `/setup-wiki` ซึ่งเขียนกฎไว้ในหัวข้อ `## Wiki` ของ `AGENTS.md` ในโปรเจกต์ และรันซ้ำเมื่อจะขยายตามสัญญาณใน [scaling.md](../skills/setup-wiki/references/scaling.md)

ปิด Memory ทั้ง Claude Code และ Codex เมื่อตั้งค่าเครื่องใหม่ และข้ามไฟล์ Memory ที่สร้างอัตโนมัติเมื่อ sync การตั้งค่าระหว่างเครื่อง

- **Claude Code** ตั้ง `"autoMemoryEnabled": false` ใน `~/.claude/settings.json` และตรวจสวิตช์ Auto memory ด้วย `/memory` [เอกสาร Claude Code](https://code.claude.com/docs/en/memory#enable-or-disable-auto-memory)
- **Codex** ตั้ง `memories = false` ใต้ `[features]` ใน `~/.codex/config.toml` และตรวจด้วย `codex features list` โดยแถว `memories` ต้องแสดง `false` [เอกสาร Codex](https://learn.chatgpt.com/docs/customization/memories#configure-local-memories)
