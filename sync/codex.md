# Codex

> **Last updated:** 2026-12-27 Asia/Bangkok (UTC+07:00)

ต้นฉบับเก็บเฉพาะค่าหลักที่ทุกเครื่องต้องเหมือนกัน ค่าอื่นรวมถึง sandbox และ approval ปล่อยตาม default ของ Codex เมื่อเปลี่ยนค่าหลักให้แก้ต้นฉบับใน repo และระบุค่า ขอบเขต และวิธีตรวจในไฟล์นี้พร้อมกัน

| ขอบเขต | ต้นฉบับ | ตำแหน่งที่ Codex อ่าน |
| --- | --- | --- |
| กฎทุกโปรเจกต์ | [AGENTS.md](../AGENTS.md) | `~/.codex/AGENTS.md` (symlink) |
| ทุกโปรเจกต์ | [config.toml](../config/codex/config.toml) | `~/.codex/config.toml` |

## ค่าที่ใช้

| ค่า | ผล | เหตุผล |
| --- | --- | --- |
| `model_auto_compact_token_limit = 400000` | compact ที่ราว 400k token | [Compaction](compaction.md) |
| `memories = false` ใต้ `[features]` | ปิด memories | [Memory](memory.md) |

## ติดตั้งและซิงก์

รันจาก root ของ repo นี้ ถ้าตั้ง `CODEX_HOME` ไว้ ให้ใช้ค่านั้นแทน `~/.codex`

```sh
mkdir -p ~/.codex
cp -n config/codex/config.toml ~/.codex/config.toml
```

ถ้ามีไฟล์เดิม `cp -n` จะไม่เขียนทับ ให้เพิ่มค่าจากต้นฉบับเข้าไปเองและเก็บค่าประจำเครื่องไว้ เช่น model, `[projects]`, plugin และ MCP วาง `model_auto_compact_token_limit` ไว้ก่อนหัวข้อ `[...]` แรก ถ้ามี `[features]` อยู่แล้วให้เพิ่ม `memories = false` ในหัวข้อเดิม เพราะ TOML ไม่ให้ประกาศหัวข้อซ้ำ ห้ามคัดลอก `auth.json` หรือ credential เข้า repo

## ตรวจหลังซิงก์

```sh
awk '/^\[/ {exit} /^model_auto_compact_token_limit/ {print}' ~/.codex/config.toml
codex features list | grep '^memories '
```

- คำสั่งแรกต้องพิมพ์ `model_auto_compact_token_limit = 400000` ถ้าไม่พิมพ์อะไร แปลว่าไม่มีค่านี้หรือวางไว้ใต้หัวข้อ
- แถว `memories` ต้องแสดง `false`
