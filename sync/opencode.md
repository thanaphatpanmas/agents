# OpenCode

> **Last updated:** 2026-12-28 Asia/Bangkok (UTC+07:00)

ต้นฉบับเก็บเฉพาะค่าหลักที่ทุกเครื่องต้องเหมือนกัน ค่าอื่น เช่น provider และการตั้งค่า Terminal ใน `cli.json` ปล่อยตาม default ของ OpenCode เมื่อเปลี่ยนค่าหลักให้แก้ต้นฉบับใน repo และระบุค่า ขอบเขต และวิธีตรวจในไฟล์นี้พร้อมกัน

| ขอบเขต | ต้นฉบับ | ตำแหน่งที่ OpenCode อ่าน |
| --- | --- | --- |
| กฎทุกโปรเจกต์ | [AGENTS.md](../AGENTS.md) | `~/.config/opencode/AGENTS.md` (symlink) |
| ทุกโปรเจกต์ | [global.jsonc](../config/opencode/global.jsonc) | `~/.config/opencode/opencode.jsonc` |
| Agent ทุกโปรเจกต์ | [orchestrator.md](../agents/opencode/orchestrator.md), [worker.md](../agents/opencode/worker.md) | `~/.config/opencode/agents/` |

## ติดตั้งและซิงก์

เครื่องใหม่ให้รันจาก root ของ repo นี้ ถ้าตั้ง `XDG_CONFIG_HOME` ไว้ ให้ใช้ `$XDG_CONFIG_HOME/opencode` แทน `~/.config/opencode` ทุกจุด

```sh
mkdir -p ~/.config/opencode/agents
ln -s "$PWD/AGENTS.md" ~/.config/opencode/AGENTS.md
cp -n config/opencode/global.jsonc ~/.config/opencode/opencode.jsonc
cp -n agents/opencode/*.md ~/.config/opencode/agents/
```

ถ้ามีไฟล์เดิม `ln -s` และ `cp -n` จะไม่เขียนทับ (บน macOS อาจคืนสถานะ 1 เมื่อข้ามไฟล์) เมื่อซิงก์ครั้งถัดไปให้เทียบกับต้นฉบับแล้วรวมเฉพาะค่าที่เปลี่ยน เก็บค่าประจำเครื่องไว้ โดยเฉพาะ provider และ MCP ห้ามคัดลอก credential หรือ `service.json` เข้า repo

## ค่าที่ใช้

| [สิทธิ์](https://opencode.ai/docs/permissions/) | ผลที่ตั้งไว้ |
| --- | --- |
| `build` | ถามก่อนรัน `sudo`, `rm -rf`, `git push`, `git reset --hard` และก่อนแก้ `.env` หรือ `.env.*` รวม `.env.example` การอ่าน `.env.example` ยังทำได้ตามเดิม |
| `orchestrator`, `worker` | ห้าม `sudo`, `rm -rf` และ push ทั้งแบบ `git push` และ `git -C <repo> push` ที่ `commit` กับ `pr` ใช้ |
| `plan`, `explore` | คงข้อห้ามแก้ไฟล์ `.env` และ `.env.*` |
| `title`, `summary` | คงข้อห้ามใช้เครื่องมือทั้งหมด |

กฎสุดท้ายที่ตรงกับคำขอมีผล จึงต้องวาง `deny` ราย agent หลัง `ask` ส่วนกลาง ถ้าต้องการอนุมัติครั้งเดียวให้เลือก **Allow once** การเปิด `--auto` จะอนุมัติ `ask` อัตโนมัติ กฎ `shell` ตรวจข้อความคำสั่ง ส่วน `edit` ตรวจเครื่องมือแก้ไฟล์ จึงไม่ครอบคลุมทุกวิธีที่โปรแกรมภายนอกอาจใช้แก้ไฟล์

- **ค่าเริ่มต้นที่คงไว้**: ใช้ `build` เมื่อไม่ได้เลือก agent, เปิด snapshots และ background compaction, เว้นที่ว่าง 15% ของ window ก่อน compact, เก็บข้อความล่าสุดราว 15k token หลัง compact และปิด warming ดูจุดเริ่ม compact ของแต่ละโมเดลใน [Compaction](compaction.md)

## ตรวจหลังซิงก์

รันจาก root ของ repo นี้ด้วย `jq` เพื่อดูเฉพาะค่าที่เกี่ยวข้อง ระบุ `location[directory]` เพื่อให้ API อ่านโปรเจกต์ปัจจุบัน

```sh
realpath ~/.config/opencode/AGENTS.md
opencode api get "/api/config?location[directory]=$PWD" |
  jq '.[] | select(.type == "document") | {path, buffer: .info.compaction.buffer, rules: (.info.permissions | length)}'
opencode api get "/api/agent?location[directory]=$PWD" |
  jq -r '.data[] | select(.id == "build" or .id == "worker" or .id == "orchestrator") | [.id, ([.permissions[] | select(.resource == "git -C * push *").effect] | last)] | @tsv'
opencode api get "/api/skill?location[directory]=$PWD" |
  jq -r '.data[] | select(.autoinvoke == false) | .id'
```

- `realpath` ต้องชี้กลับมาที่ `AGENTS.md` ของ repo นี้
- ค่า global ชุดนี้มี `buffer: 32000` และกฎ 8 ข้อ
- สำหรับ `git -C … push` ต้องได้ `build: ask`, `orchestrator: deny`, `worker: deny`
- ตรวจรายชื่อ skill กับหัวข้อ [Skills](skills.md)

ตรวจจุดเริ่ม compact ของ session จริงจาก `compactionTrigger` เทียบกับตาราง [Compaction](compaction.md) รันใน shell ของ agent หรือกำหนด `OPENCODE_SESSION_ID` จาก **Copy session ID** ก่อนถ้ารันใน Terminal เอง

```sh
opencode api get "/api/experimental/session/${OPENCODE_SESSION_ID:?}/context/usage?topItems=1" |
  jq '(.data // .).window | {model: .model.id, limit, reserve, compactionTrigger}'
```
