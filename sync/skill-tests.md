# ทดสอบ skill

> **Last updated:** 2026-12-28 Asia/Bangkok (UTC+07:00)

เทสต์ของ `commit`, `pr`, `screenshot` และ `workload` อยู่ใน `tests/` ใช้แค่ Python standard library (3.9 ขึ้นไป) และสร้าง repo ชั่วคราวเอง จึงไม่แตะ repo จริง ไม่ push และไม่เรียก GitHub/GitLab รันจาก root ของ repo นี้

```sh
python3 -B -m unittest discover -s tests                                        # skill ใน repo นี้
SKILLS_ROOT=~/.agents/skills python3 -B -m unittest discover -s tests           # ชุดที่ติดตั้งแล้ว หลัง sync
RUN_BROWSER=1 python3 -B -m unittest discover -s tests -p 'test_screenshot*'    # ถ่ายภาพจริงด้วย playwright-cli
```

`test_shared.py` ตรวจว่า `find_repo.py` ทั้งสามชุดเหมือนกันทุกไบต์ และ `SKILL.md` ของ `commit`, `pr`, `screenshot`, `story` และ `workload` มี `name` ตรงกับโฟลเดอร์ คำอธิบายไม่เกิน 1,024 ตัวอักษร และไฟล์ใน `scripts/` กับ `references/` ที่อ้างถึงมีอยู่จริง
