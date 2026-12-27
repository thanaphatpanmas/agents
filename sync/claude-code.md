# Claude Code

> **Last updated:** 2026-12-27 Asia/Bangkok (UTC+07:00)

ต้นฉบับเก็บเฉพาะค่าหลักที่ทุกเครื่องต้องเหมือนกัน ค่าอื่นรวมถึง permission ปล่อยตาม default ของ Claude Code เมื่อเปลี่ยนค่าหลักให้แก้ต้นฉบับใน repo และระบุค่า ขอบเขต และวิธีตรวจในไฟล์นี้พร้อมกัน

| ขอบเขต | ต้นฉบับ | ตำแหน่งที่ Claude Code อ่าน |
| --- | --- | --- |
| กฎทุกโปรเจกต์ | [AGENTS.md](../AGENTS.md) | `~/.claude/CLAUDE.md` (symlink) |
| ทุกโปรเจกต์ | [settings.json](../config/claude/settings.json) | `~/.claude/settings.json` |

## ค่าที่ใช้

| ค่า | ผล | เหตุผล |
| --- | --- | --- |
| `"autoCompactWindow": 400000` | compact ที่ราว 400k token | [Compaction](compaction.md) |
| `"autoMemoryEnabled": false` | ปิด auto memory | [Memory](memory.md) |

## ติดตั้งและซิงก์

รันจาก root ของ repo นี้

```sh
mkdir -p ~/.claude
cp -n config/claude/settings.json ~/.claude/settings.json
```

ถ้ามีไฟล์เดิม `cp -n` จะไม่เขียนทับ ให้เพิ่มค่าจากต้นฉบับเข้าไปเองและเก็บค่าประจำเครื่องไว้ ไฟล์นี้เป็น JSON แบบเคร่ง ใส่ comment หรือ comma ท้ายรายการไม่ได้ ห้ามคัดลอกค่าใน `env` หรือ credential เข้า repo

## ตรวจหลังซิงก์

```sh
jq '{autoCompactWindow, autoMemoryEnabled, perModel: ((.modelSettings // {}) | map_values(.autoCompactWindow) | with_entries(select(.value != null)))}' ~/.claude/settings.json
```

- ต้องได้ `autoCompactWindow: 400000` และ `autoMemoryEnabled: false`
- `perModel` ต้องว่างหรือเป็น `400000` ทุกตัว ค่าที่ `/autocompact` บันทึกไว้รายโมเดล เช่น `"auto"` จะมาก่อนค่าหลักของโมเดลนั้น
- ใน Claude Code ตรวจด้วย `/autocompact` แบบไม่ใส่ค่า และ `/memory`
