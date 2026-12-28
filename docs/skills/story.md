# Story Flow

> **Last updated:** 2026-12-28 Asia/Bangkok (UTC+07:00)

`/story` เป็นตัวเชื่อม skill ไม่มีขั้นตอนพัฒนาของตัวเอง มันอ่านคำขอกับโค้ดแล้วเลือกเส้นทาง จากนั้นส่งสิ่งที่ skill หนึ่งได้ให้ skill ถัดไปจนได้ PR หนึ่งอันต่อหนึ่ง spec แต่ละ skill ทำตามขั้นตอนของตัวเองเหมือนตอนเรียกเดี่ยว ส่วน Story มีหน้าที่ 4 อย่าง:

1. เลือกเส้นทางจากคำขอ
2. จดสถานะไว้ใน `.story/<slug>/progress.md` เฉพาะ pointer และการตัดสินใจ
3. ส่งงานต่อระหว่าง skill โดยไม่เพิ่มขั้นขออนุมัติ คุณตอบเฉพาะสิ่งที่ skill ถัดไปถามเอง
4. ทำขั้นส่งงาน: ภาพ → ตรวจสุดท้าย → wiki → commit → PR → รายงาน

## สั่งงาน

- ไอเดีย, bug หรืองานแก้: `/story <สิ่งที่ต้องการ>` (OpenCode พิมพ์ `@story`, Codex พิมพ์ `$story`)
- มี spec หรือ issue แล้ว: `/story #<issue>` หรือ `/story <path ของ spec>`
- ทำต่อจากงานค้าง: สั่ง `/story` อ้างงานเดิม Story จะทำต่อจากช่อง `Next` ใน `progress.md`
- ขอแค่ภาพของงานที่เสร็จแล้ว: ใช้ `/screenshot` ได้เลย ถ้าสั่ง `/story` ก็ถ่ายแล้วจบ
- บังคับเรื่องภาพ before/after: เติม `compare` หรือ `no-compare`
- ให้ทำต่อโดยไม่ถาม: บอกในคำสั่ง Story จะใช้คำตอบที่ skill แนะนำและจดไว้เป็นสมมติฐานใน `progress.md` แต่ `pr` ยังถามก่อน push ทุกครั้ง

## เส้นทาง

Story อ่านคำขอกับโค้ดที่เกี่ยวข้องแล้วเลือกแถวแรกที่ตรง บอกคุณหนึ่งบรรทัดว่าเลือกทางไหน และเปลี่ยนทางเมื่อพบว่างานกระทบกว้างกว่าที่คิด คำขอหลายเรื่องที่ไม่เกี่ยวกันในข้อความเดียวแยกเป็นคนละ run

| คำขอ | วางแผน | ต่อจากนั้น |
| --- | --- | --- |
| ดูงานที่ทำเสร็จแล้ว | `screenshot` | จบ |
| bug: พัง, error, test fail หรือช้า | ไม่ต้อง | branch → พัฒนาด้วย `diagnosing-bugs` → รีวิว → ส่งงาน |
| งานเล็ก: พฤติกรรมเดียวเฉพาะจุด บน component และ contract เดิม | short spec | branch → พัฒนาด้วย `tdd` → รีวิว → ส่งงาน |
| มี spec ที่ระบุพฤติกรรมครบแล้ว (issue หรือไฟล์) | grill เฉพาะเรื่องที่ยังเปิด → `to-tickets` ถ้าใหญ่เกิน 1 slice และยังไม่มี ticket | branch → พัฒนาด้วย `tdd` ทีละ slice → รีวิว → ส่งงาน |
| ไอเดีย, task list หรือ issue ที่ยังไม่ชัด | grill → `to-spec` → `to-tickets` ถ้าใหญ่เกิน 1 slice | เหมือนแถวบน |
| อยากให้โค้ดแก้ง่ายขึ้น ไม่ได้ขอพฤติกรรมใหม่ | `improve-codebase-architecture` ซึ่ง grill ข้อที่คุณเลือก → `to-spec` → `to-tickets` ถ้าใหญ่เกิน 1 slice | เหมือนแถวบน |

- **grill** คือเรียก `grilling` คู่กับ `domain-modeling` แบบเดียวกับ `grill-with-docs` ศัพท์ที่ตกลงกันจึงลง `GLOSSARY.md` ทันที
- **slice** คืองานที่จบได้ใน context window ใหม่หนึ่งอัน เกณฑ์เดียวกับ `to-tickets`
- งานที่แตะสิทธิ์, การแยก tenant, วิธีคำนวณหรือเก็บเงิน, การลบข้อมูล, schema หรือ data migration หรือ trust boundary เช่น upload ไม่นับเป็นงานเล็ก และเพิ่มการตรวจ security ในขั้นรีวิว
- **ทางแยก** ระหว่างวางแผน: คำถามที่ต้องลองทำถึงจะรู้ (logic นี้ใช้ได้ไหม หน้าตาควรเป็นแบบไหน) ไป `prototype` คำตอบที่ได้ลง spec ไม่ใช่ลงโค้ด และโค้ดของ prototype อยู่บน branch ทิ้งของมัน ส่วนเรื่องที่คนอื่นต้องตัดสินไป `to-questionnaire` ซึ่งเก็บไฟล์ใน `.story/<slug>/` แล้ว Story หยุดรอคำตอบ
- **short spec** มี Problem, Seam (interface ที่พฤติกรรมเปลี่ยน, test อยู่ตรงไหน และ test นั้นจับอะไรได้หรือพลาดอะไร ตามที่ `tdd` ขอ), Acceptance criteria (`AC1`, `AC2`, …) และ Out of scope อยู่ใน `.story/<slug>/spec.md` คุณยืนยันในข้อความเดียว และนับเป็นการยืนยัน seam ที่ `tdd` ต้องการด้วย

```mermaid
flowchart LR
  R[อ่านคำขอและโค้ด] --> P{เส้นทาง}
  P -->|ดูภาพ| S[screenshot แล้วจบ]
  P -->|bug| B[branch]
  P -->|งานเล็ก| SS[short spec] --> B
  P -->|มี spec| G1[grill ส่วนที่ยังเปิด] --> T{เกิน 1 slice}
  P -->|ไอเดีย| G2[grill] --> SP[to-spec] --> T
  P -->|architecture| IA[improve-codebase-architecture] --> SP
  T -->|ใช่| TK[to-tickets] --> B
  T -->|ไม่| B
  B --> D[พัฒนา: tdd หรือ diagnosing-bugs, commit ทีละ slice]
  D --> RV[รีวิว: เทียบกับคำขอ, code-review หรือ scrutinize, security เมื่อเสี่ยง]
  RV --> DL[ส่งงาน: screenshot → ตรวจสุดท้าย → wiki → commit → pr]
```

## วิธีเรียก skill

| Skill | Story เรียกอย่างไร |
| --- | --- |
| `grilling`, `domain-modeling`, `prototype`, `tdd`, `diagnosing-bugs`, `screenshot`, `verification-before-completion`, `wiki`, `commit`, `pr`, `scrutinize`, `best-practices` | Skill tool |
| `code-review`, `security-review` | Skill tool ของ Claude Code (มากับ Claude Code ไม่มีไฟล์ในเครื่อง) |
| `to-spec`, `to-tickets`, `setup-matt-pocock-skills`, `to-questionnaire`, `improve-codebase-architecture` | อ่าน `../<name>/SKILL.md` แล้วทำตามใน session นี้ เพราะ skill ที่ตั้ง `disable-model-invocation: true` เรียกผ่าน Skill tool ไม่ได้ |

skill tool ของ OpenCode รับแค่ชื่อ Story จึงเขียน argument เช่น `no-push` หรือ `compare` ไว้ในข้อความก่อนเรียก ถ้าเครื่องมือไม่มี Skill tool Story อ่าน `SKILL.md` ของทุก skill แบบแถวสุดท้าย ถ้าขาด skill ตัวไหน Story จะหยุดที่ขั้นนั้นและบอกชื่อ

### ส่วนที่ Story ต่อให้ระหว่าง skill

- **tracker** ก่อนเรียก `to-spec` หรือ `to-tickets` เท่านั้น: สอง skill นี้ต้องมี tracker ที่ `setup-matt-pocock-skills` ตั้งไว้ ถ้ายังไม่มี `docs/agents/issue-tracker.md` Story ทำ setup ก่อน งานเล็กและ bug จึงไม่ต้องตั้ง tracker
- **`## Agent skills` ลง `AGENTS.md`**: setup เขียนลง `CLAUDE.md` ถ้ามีไฟล์นี้ แต่ในโปรเจกต์ที่ `CLAUDE.md` มีแค่ `@AGENTS.md` (setup-wiki สร้างไว้) Codex และ OpenCode จะไม่เห็นข้อความนั้น Story จึงให้ setup เขียนลง `AGENTS.md`
- **ไม่ติด triage label**: `to-spec` และ `to-tickets` ติด label `ready-for-agent` แต่ label นี้มากับ `triage` ซึ่งไม่ได้ลง ถ้าไม่มี `docs/agents/triage-labels.md` Story จึงสร้าง issue โดยไม่ติด label
- **seam ที่ยืนยันแล้ว**: seam ที่ยืนยันใน `to-spec` หรือ short spec ส่งต่อให้ `tdd` ว่ายืนยันแล้ว จึงไม่ถามซ้ำ ยกเว้น seam ใหม่
- **ไฟล์ของ `to-questionnaire`** อยู่ใน `.story/<slug>/` แทนโฟลเดอร์ปัจจุบัน

### skill ของคุณยังใช้เดี่ยวได้เหมือนเดิม

Story ส่งให้ `commit`, `pr` และ `screenshot` แค่ argument กับไฟล์ที่ skill รู้จักอยู่แล้ว คือ `.story/<slug>/spec.md` และ `.story/<slug>/evidence.md` ตัว skill ไม่มีเงื่อนไขเฉพาะสำหรับ Story และเทสต์ใน `tests/` ยังตรวจการทำงานแบบเดี่ยว

## ขั้นตอน

### 1. เริ่ม

- หยุดและบอกคุณ ถ้าไม่ใช่ git repo หรือมี merge/rebase ค้าง
- เริ่มใหม่แต่มีไฟล์ที่ยังไม่ commit: ถามก่อนว่าจะ commit หรือ stash เพราะ `commit` stage ทุกไฟล์
- สร้าง `.story/<slug>/progress.md` ก่อนเรียก skill แรก หรือทำต่อจากไฟล์เดิมถ้ามีโฟลเดอร์ที่ตรงกับคำขอ

`progress.md` เก็บแค่ pointer และการตัดสินใจ: คำขอเดิมตามคำของคุณ, เส้นทางและเหตุผล, branch และ base, ที่อยู่ของ spec, ticket ที่ commit แล้ว, before/after, ขั้นถัดไป, สมมติฐานที่เลือกเองเมื่อสั่งไม่ให้ถาม และคำถามที่ค้าง ก่อนสร้าง issue จะเขียนชื่อไว้ในช่อง `Next` ถ้า run ถูกตัดกลางทาง รอบหน้าจะค้นใน tracker ก่อน เพื่อไม่สร้างซ้ำ ส่วน PR นั้น `pr` หาจาก branch เอง

### 2. เลือกเส้นทางและวางแผน

ตามตารางข้างบน จบเมื่อ spec ลง tracker แล้วหรือคุณยืนยัน short spec แล้ว และ ticket ลงแล้วถ้ามี

### 3. Branch และพัฒนา

- แตก branch ก่อนแก้โค้ดบรรทัดแรก base คือ branch ที่คุณบอก ถ้าไม่บอกใช้ branch ปัจจุบันเมื่อเป็น default branch หรือ `dev` ถ้าอยู่ branch อื่นจะถาม ชื่อ branch คือ `<type>/<issue>-<short-name>` หรือ `<type>/<short-name>` เมื่อไม่มี issue
- ถ้าขั้นวางแผนทิ้งไฟล์ไว้ เช่น `GLOSSARY.md` หรือเรื่องที่จดลง wiki จะ `commit no-push` แยกเป็น commit ของตัวเองทันทีหลังแตก branch ไม่ปนกับ commit ของ ticket แรก
- **before/after** ตัดสินตอนนี้ตามกฎของ `screenshot`: ถ้าคุณบอก `compare` หรือ `no-compare` ใช้ตามนั้น ไม่อย่างนั้นเปิดเมื่อเปลี่ยนพฤติกรรมหรือหน้าตาของที่มีอยู่ และเมื่อ refactor ที่หน้าตาต้องเหมือนเดิม ปิดเมื่อเป็นของใหม่หรือแก้ข้อความหรือ style บรรทัดเดียว ถ้าเปิด Story เรียก `screenshot` พร้อม `.story/<slug>/`, spec กับ ticket, `compare` และบอกว่าถ่ายแค่ฝั่ง before ก่อนแก้โค้ดบรรทัดแรก เพราะถ้าถ่ายทีหลังต้องเปิดโค้ดเก่าอีกชุด
  - bug ถ่ายหลัง `diagnosing-bugs` ย่อ repro ได้แล้ว เพราะต้องรู้ก่อนว่าข้อมูลแบบไหนทำให้พัง แต่ยังต้องก่อนแก้โค้ดที่แอปรัน
- **งานทั่วไป** ใช้ `tdd` ที่ seam ที่ยืนยันแล้ว งานแก้ข้อความหรือ style ใช้ check เดิม
- **bug** ใช้ `diagnosing-bugs` loop และ harness ที่ทิ้งได้อยู่ใน `.story/<slug>/` จึงไม่หลุดเข้า commit ถ้าผลที่ถูกเป็นกฎที่รายงาน bug ไม่ได้บอก เช่น ปัดเศษเงินแบบไหน หรือใครเห็นอะไรได้ Story จะถามคุณหลังยืนยันสาเหตุแล้วและก่อนแก้ พร้อมบอกว่าจุดอื่นที่เรียกโค้ดนี้จะเปลี่ยนด้วย
- **slice เดียว** (bug, งานเล็ก, spec ที่ไม่มี ticket) ทำใน session นี้ ถ้าใช้ orchestrator จะส่งให้ worker
- **หลาย ticket** ทำทีละ ticket ตามลำดับที่ต้องรอกัน บน branch เดียว ถ้ามี subagent จะส่งให้ตัวใหม่ทุก ticket
- **สิ่งที่ส่งให้ subagent**: ticket, short spec หรือรายงาน bug, ที่อยู่ของ spec, skill ที่ใช้สร้างพร้อม seam ที่ยืนยันแล้ว และคำสั่ง test ของ repo subagent ไม่ commit เอง และหยุดเมื่อมีเรื่องต้องถามคุณ Story ถามแทนแล้วส่งคำตอบกลับไปให้ตัวเดิม หรือให้ตัวใหม่พร้อม handoff เดิมและไฟล์ที่ยังไม่ commit subagent รายงานผล test, สาเหตุของ bug ที่ยืนยันแล้วหรือบอกว่าไม่มี seam ที่ถูกต้องสำหรับ regression test และการตัดสินใจ วิธีที่ทิ้ง หรือกับดักที่เจอ
- `commit no-push` ทีละ slice ก่อนเริ่ม slice ถัดไป โดยส่ง `Refs: #<n>` ของ ticket ใน tracker หรือสาเหตุของ bug เป็นโน้ตให้ `commit` ถ้า subagent ทำ Story อ่าน diff และผล test เองก่อน
- check ที่พังส่งกลับพร้อม output ถ้า 3 รอบยังพังจะหยุดและให้คุณดู

### 4. รีวิว

ทุกอย่าง commit แล้ว การตรวจทุกตัวจึงดู `<base>...HEAD`

1. **เทียบกับคำขอ**: ยกคำขอเดิมและ acceptance criteria ทีละข้อ ชี้ว่า diff ตอบตรงไหน แล้วแยกส่วนที่เหลือเป็น ขาด (ทำเพิ่ม หรือรายงานพร้อมเหตุผล), เกิน (เอาออก หรือถามถ้าอาจต้องการ) และไม่ตรง (แก้)
2. **โค้ด**: Claude Code ใช้ `code-review` ที่มากับ Claude Code โดยระบุ `<base>...HEAD` แล้วรอผล ที่อื่นใช้ `scrutinize` ใน subagent ตัวใหม่ถ้ามี เพราะ skill นี้ต้องอ่านแบบคนนอก แก้สิ่งที่งานนี้ทำให้เกิด (Nit แก้เฉพาะข้อที่เห็นด้วย) ทำ refactor ที่ `tdd` เว้นไว้ให้ขั้นรีวิว และจดปัญหาเดิมไว้ทำทีหลัง ถ้า `scrutinize` บอกให้รื้อ ปฏิเสธ หรือเสนอทางที่เปลี่ยนสิ่งที่ตกลงไว้ Story จะถามคุณก่อน
3. **security** เมื่องานเสี่ยงตามเกณฑ์ข้างบน: Claude Code ใช้ `security-review` เมื่อมี remote `origin` ที่อื่นใช้ `scrutinize` ใน subagent ตัวใหม่ โดยเจาะว่าใครเรียกจุดที่เปลี่ยนได้ เข้าถึงข้อมูลของใคร เชื่อ input อะไร และเปลี่ยนเงินหรือข้อมูลที่เก็บไว้อย่างไร ส่วน security ของ `best-practices` ตรวจ HTTPS, CSP, header และ dependency จึงเพิ่มเฉพาะเมื่อเปลี่ยน header, cookie, HTML ที่ render หรือ dependency
4. รัน check ที่ส่วนที่แก้กระทบใหม่ แล้ว `commit no-push`

### 5. ส่งงาน

1. **ภาพ** เมื่องานเห็นบนหน้าจอ หรือเปิด before/after ไว้: เรียก `screenshot` พร้อม `.story/<slug>/`, เกณฑ์ (acceptance criteria ของ ticket ถ้ามี ไม่อย่างนั้นของ spec หรือ short spec ส่วน bug ใช้อาการกับผลที่ถูก), `compare` (บอกว่าถ่ายฝั่ง before แล้ว) หรือ `no-compare` และผล test เมื่อภาพถูกแสดงแล้ว (โดย `screenshot` หรือโดย orchestrator เมื่อ worker ถ่าย) Story รอคุณยืนยัน ขอแก้ภาพไหนก็ถ่ายใหม่ ถ้าแก้โค้ดทีหลังจนหน้าจอเปลี่ยนก็ถ่ายใหม่และให้ดูอีกครั้ง
2. **`verification-before-completion`** กับโค้ดสุดท้าย พร้อม check ที่ repo บังคับ
3. **`wiki` save** ถ้า repo มี wiki จาก `setup-wiki` ทำก่อน commit รอบสุดท้าย เรื่องที่จดจึงเข้า PR เดียวกับโค้ด
4. **`commit no-push`** ส่วนที่เหลือ ถ้ามี
5. **`pr`**: ส่ง base, `Closes #<n>` ของทุก ticket ที่ PR นี้ทำเสร็จ และของ issue ของ spec เมื่อ PR นี้ทำครบทั้ง spec (ticket ใน `.scratch/` ไม่ใช่ issue จริง) และ `evidence.md` ถ้ามี `pr` จะถามก่อน push เสมอ
6. **รายงาน**: ไล่ตามรายการที่คุณขอทีละข้อ ตามลำดับและใกล้คำของคุณ ว่าทำแล้ว (พร้อม AC, ภาพ หรือ test), มีอยู่แล้ว (อยู่ที่ไหน) หรือยังไม่ได้ทำ (เหตุผลและสิ่งที่ต้องใช้) แล้วตามด้วย PR และเรื่องที่ยังค้าง เช่น bug ที่ไม่มี seam ที่ถูกต้องสำหรับ regression test ถ้า run นี้ติดขัดในจุดที่ check, pointer หรือกฎช่วยกันได้ จะแนะนำให้รัน `/retro`

## ใช้กับ orchestrator ของ OpenCode

สมมติ spec แตกเป็น #1 ตัวกรอง และ #2 ปุ่มยกเลิกที่ต้องรอ #1

```text
orchestrator (รัน Story)                          worker
  วางแผนกับคุณ: grill → to-spec → to-tickets
  แตก branch แล้ว commit GLOSSARY.md
  ส่งงานถ่ายฝั่ง before ──────────────────────▶ screenshot (before side only)
  ส่ง #1 พร้อม spec และ seam ที่ตกลงแล้ว ──────▶ tdd → test → รายงานผล test, การตัดสินใจ
  อ่าน diff กับผล test แล้ว commit #1
  ส่ง #2 ให้ worker ตัวใหม่ ──────────────────▶ tdd → test → รายงาน
  อ่านแล้ว commit #2
  เทียบกับคำขอ แล้วส่งรีวิว ─────────────────▶ scrutinize → รายงาน finding
  ส่งงานแก้ แล้ว commit ─────────────────────▶ แก้ → test → รายงาน
  ส่งงานถ่ายภาพ ──────────────────────────────▶ screenshot → รายงาน path ของภาพ
  ให้คุณดูภาพ → ตรวจสุดท้าย → wiki save → commit
  หยุดก่อน pr และให้คำสั่ง @pr พร้อม argument
```

- worker ทำงานสร้าง งานแก้จากรีวิว และถ่ายภาพ ทุกอย่างที่ต้องถามคุณอยู่กับ orchestrator เพราะ worker ถามคุณไม่ได้ ถ้า worker เจอคำถาม เช่น seam ใหม่ของ `tdd` หรือขอเปิด server จะหยุดแล้วรายงาน orchestrator ถามคุณแล้วส่งคำตอบกลับไปให้ worker ตัวเดิม
- worker ไม่ commit เอง orchestrator อ่าน diff แล้ว commit ทีละ ticket
- orchestrator push ไม่ได้ (ตั้ง `deny` ไว้) Story จึงจดคำสั่ง `pr` พร้อม base, `Closes` และ `evidence.md` ไว้ในช่อง `Next` แล้วหยุดก่อน `pr` ให้คุณสลับไป agent `build` แล้วพิมพ์คำสั่งนั้น
- 1 branch และ 1 PR ต่อ spec ไม่แยก PR ตาม ticket
- ไม่ใช้ orchestrator (ใช้ `build` หรือ Claude Code): งาน slice เดียวทำใน session หลัก งานหลาย ticket ส่งให้ subagent ทีละตัวแบบเดียวกัน
- wiki: orchestrator จดตามกฎ `## Wiki` จากสิ่งที่ worker รายงาน ส่วน worker แก้ `wiki/` ไม่ได้

## สิ่งที่ไม่มีใน Story

| สิ่งที่ไม่มี | เหตุผล |
| --- | --- |
| โหมด `cli` ที่ส่งงานให้ `claude`/`codex` CLI | orchestrator และ subagent ทำหน้าที่นี้แล้ว |
| brief ของ Dev, E2E, Security และ Evidence agent | งานสร้างอยู่ใน `tdd`/`diagnosing-bugs` รีวิวอยู่ใน `code-review`/`scrutinize` และภาพอยู่ใน `screenshot` |
| ส่วนเติม spec (Selectors, Attack surface, กลุ่ม PR) | ticket จาก `to-tickets` มี acceptance criteria และลำดับแล้ว และใช้ 1 PR ต่อ spec |
| คิวคำสั่งหนักและจำกัดจำนวน worker ของ test | งานรันทีละ slice จึงไม่มี agent แย่งเครื่องกัน flag ของ test ควรอยู่ใน `AGENTS.md` ของโปรเจกต์ |
| จับเวลาแต่ละขั้น | ไม่ช่วยให้งานดีขึ้น และเพิ่ม tool call ทุกขั้น |
| `MEMORY.md` | ใช้ wiki แทน ดู [Memory](../../sync/memory.md) |

## ไฟล์ของ skill

| ไฟล์ | หน้าที่ |
| --- | --- |
| [`SKILL.md`](../../skills/story/SKILL.md) | วิธีเรียก skill, เส้นทาง, branch และพัฒนา, รีวิว |
| [`references/state.md`](../../skills/story/references/state.md) | `.story/<slug>/`, รูปแบบ `progress.md` และการทำต่อ |
| [`references/delivery.md`](../../skills/story/references/delivery.md) | ขั้นส่งงานและรายงาน |

จำนวน tokens ดูใน [sync/skills.md](../../sync/skills.md)
