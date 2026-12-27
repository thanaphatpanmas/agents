# Agents

> **Last updated:** 2026-12-27 Asia/Bangkok (UTC+07:00)

`orchestrator` ถือเป้าหมาย แบ่งงาน และเป็น agent หลักที่จด wiki ตามกฎ `## Wiki` เฉพาะโปรเจกต์ที่ตั้งด้วย `/setup-wiki` แล้ว จบงานใช้ skill `wiki` เก็บตก ถ้าเป้าหมายบอกให้ทำไปเรื่อยๆ จะไม่หยุดถามจนถึงเงื่อนไขหยุด แต่ถ้าเป้าหมายไม่มีเงื่อนไขหยุด หรือให้ปรับตัวเลขแต่ไม่บอกคำสั่งวัด จะถามครั้งเดียวก่อนเริ่ม ส่วน `worker` ทำทีละงานแล้วรายงานผลพร้อมหลักฐานกลับ อ่าน wiki ได้แต่ถูกล็อกสิทธิ์ไม่ให้แก้ ต้นฉบับอยู่ใน repo นี้ ที่ใช้งานจริงคือสำเนา แก้แล้วต้องคัดลอกตาม

| ใช้กับ | ต้นฉบับ | สำเนาที่ใช้งาน | โมเดล (orchestrator / worker) |
| --- | --- | --- | --- |
| OpenCode | [agents/opencode/](../agents/opencode/) | `~/.config/opencode/agents/` | Claude Opus / Claude Sonnet high (สั่งให้ใช้ GPT Sol high ได้) |

ติดตั้งพร้อม [OpenCode](opencode.md) เมื่อแก้ agent ให้ซิงก์สำเนาของไฟล์ที่แก้ด้วย

เปลี่ยนโมเดลที่บรรทัด `model:` ถ้าอยากเปลี่ยนเฉพาะโปรเจกต์ใน OpenCode ให้วางไฟล์ชื่อเดียวกันไว้ที่ `.opencode/agents/` ของโปรเจกต์นั้น

`worker` ตั้งไว้เป็น Claude Sonnet high (`claude-agent/sonnet#high`) ถ้างานไหนอยากใช้ GPT Sol high ให้บอก orchestrator เช่น "ให้ worker ใช้ Sol high" แล้วมันจะส่ง `openai/gpt-6.2-sol#high` ตอนเรียก worker โดยไม่ต้องแก้ไฟล์
