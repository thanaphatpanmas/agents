# Instruction file

> **Last updated:** 2026-12-27 Asia/Bangkok (UTC+07:00)

แยก 2 ระดับ: Global ใช้กับทุกโปรเจกต์, Project อยู่ใน repo และใช้เฉพาะโปรเจกต์นั้น

## Global

- **Repo**: `~/Development/Projects/agents/AGENTS.md` — ไฟล์จริง (ต้นฉบับ)
- **Agents**: `~/.agents/AGENTS.md` — symlink → ต้นฉบับใน repo
- **Claude**: `~/.claude/CLAUDE.md` — symlink → ต้นฉบับใน repo
- **Codex**: `~/.codex/AGENTS.md` — symlink → ต้นฉบับใน repo
- **OpenCode**: `~/.config/opencode/AGENTS.md` — symlink → ต้นฉบับใน repo โดยตรง ([วิธีตั้งค่า](opencode.md))

แก้ที่ `AGENTS.md` ใน repo ไฟล์เดียว ทั้งสี่ที่เปลี่ยนตามอัตโนมัติ

## Project

- `AGENTS.md`: กฎการทำงานของ agent: อ่านอะไรก่อนแก้, ใช้ skill ไหน, คำสั่ง verify, วิธีอัปเดตเอกสาร
- `CLAUDE.md`: มีแค่ `@AGENTS.md` เพื่อให้ Claude Code อ่านไฟล์เดียวกับ agent อื่น
- `ARCHITECTURE.md`: โครงสร้าง package/module, ที่วางไฟล์, data flow, i18n ownership, API naming, มาตรฐาน UI
- `DESIGN.md`: token และสเปกภาพของดีไซน์ (ส่วนบน = ของที่ import มา, ส่วนล่าง = override ของโปรเจกต์)
- `wiki/`: ความจำของโปรเจกต์ คือการตัดสินใจ ผลการทดลอง กับดัก และ environment ที่โค้ด, Git และเอกสารไม่ได้บอก ตั้งด้วย `/setup-wiki`
- `docs/*.md`: เอกสารเฉพาะเรื่อง เช่น `overview.md`, `date-time.md`, `tech-stack.md` อ่านเมื่อแตะงานนั้น
- `.agents/skills/*/SKILL.md`: ขั้นตอนเฉพาะงาน เช่น สร้าง module, reports, permissions
