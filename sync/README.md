# Agent Setup

> **Last updated:** 2026-12-28 Asia/Bangkok (UTC+07:00)

การตั้งค่าที่ใช้ร่วมกันของ Claude Code, Codex และ OpenCode แยกไฟล์ละเรื่อง

| ไฟล์ | เนื้อหา |
| --- | --- |
| [instructions.md](instructions.md) | `AGENTS.md` ต้นฉบับ, symlink ของแต่ละเครื่องมือ และไฟล์ instruction ระดับโปรเจกต์ |
| [memory.md](memory.md) | ใช้ `wiki/` แทน memory อัตโนมัติ และวิธีปิด memory ของ Claude Code กับ Codex |
| [compaction.md](compaction.md) | จุด compact ราว 400k token ของ Claude Code กับ Codex และค่าเริ่มต้นของ OpenCode |
| [opencode.md](opencode.md) | ต้นฉบับ config ของ OpenCode, ติดตั้งและซิงก์, ค่าที่ใช้ และวิธีตรวจหลังซิงก์ |
| [claude-code.md](claude-code.md) | ต้นฉบับค่าหลักของ Claude Code, ติดตั้งและซิงก์ และวิธีตรวจหลังซิงก์ |
| [codex.md](codex.md) | ต้นฉบับค่าหลักของ Codex, ติดตั้งและซิงก์ และวิธีตรวจหลังซิงก์ |
| [_agents.md](_agents.md) | agent `orchestrator` กับ `worker`: ต้นฉบับ, สำเนาที่ใช้งาน และโมเดล |
| [skills.md](skills.md) | ที่เก็บ skill, สถานะ sync, ลิงก์ติดตั้ง, จำนวน token และการจัดการด้วย `npx skills` |
| [skill-usage.md](skill-usage.md) | แต่ละ skill ทำอะไรและทำงานเมื่อไร |
| [skill-files.md](skill-files.md) | ไฟล์และโฟลเดอร์ที่ skill อาจสร้างในโปรเจกต์ |
| [mcp.md](mcp.md) | MCP ที่ติดตั้งในแต่ละเครื่องมือ และคำสั่งตรวจ |
| [skill-tests.md](skill-tests.md) | รันเทสต์ของ `commit`, `pr`, `screenshot` และ `workload` |
