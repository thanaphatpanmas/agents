# ไฟล์และโฟลเดอร์ที่ skill อาจสร้าง

> **Last updated:** 2026-12-28 Asia/Bangkok (UTC+07:00)

<table>
  <thead>
    <tr><th>Skill</th><th>ไฟล์/โฟลเดอร์</th><th>เกิดเมื่อ</th></tr>
  </thead>
  <tbody>
    <tr><td>design-taste-frontend</td><td><code>.taste-skill/</code>, <code>assets/</code> (คัดลอกจาก skill รวม <code>assets/img/credits.json</code> และ <code>assets/icons/icons-credits.json</code>), <code>shots/</code>, <code>names.json</code></td><td>สร้างหน้าเว็บ ดึงรูปหรือ icon และตรวจหน้าเว็บ</td></tr>
    <tr><td>playwright-cli</td><td><code>.playwright-cli/</code>, screenshot, trace, video</td><td>ใช้ browser CLI แม้เปิดเว็บ UAT</td></tr>
    <tr><td>post-mortem</td><td><code>docs/postmortems/&lt;ticket&gt;.md</code></td><td>เฉพาะเมื่อเลือกบันทึกร่างจากแชตเป็นไฟล์ใน repo ถ้าเลือกโพสต์ลง Jira ต้องยืนยันก่อนส่ง</td></tr>
    <tr><td>setup-matt-pocock-skills</td><td><code>docs/agents/issue-tracker.md</code>, <code>docs/agents/domain.md</code>, หัวข้อ <code>## Agent skills</code> ใน <code>CLAUDE.md</code> หรือ <code>AGENTS.md</code></td><td>ตั้งค่า repo ครั้งแรก</td></tr>
    <tr><td>domain-modeling</td><td><code>GLOSSARY.md</code> (<code>GLOSSARY-MAP.md</code> เมื่อมีหลาย context), <code>docs/adr/NNNN-&lt;slug&gt;.md</code></td><td>ตกลงศัพท์คำแรกได้ หรือตัดสินใจเรื่องที่ย้อนยากและมีทางเลือกจริง ในโปรเจกต์ที่มี wiki การตัดสินใจลง <code>decisions/</code> ของ wiki แทน <code>docs/adr/</code></td></tr>
    <tr><td>to-questionnaire</td><td><code>to-questionnaire-&lt;slug&gt;.md</code> ในโฟลเดอร์ปัจจุบัน</td><td>สั่ง <code>/to-questionnaire</code> ถ้าผ่าน <code>story</code> จะอยู่ใน <code>.story/&lt;slug&gt;/</code></td></tr>
    <tr><td>improve-codebase-architecture</td><td><code>architecture-review-&lt;timestamp&gt;.html</code> ใน <code>$TMPDIR</code> (ถ้าไม่มีใช้ <code>/tmp</code>) นอกโปรเจกต์</td><td>สั่ง <code>/improve-codebase-architecture</code></td></tr>
    <tr><td>diagnosing-bugs</td><td>log ชั่วคราวที่ติด tag <code>[DEBUG-…]</code>, harness หรือ script ทดลอง เช่นสำเนาของ <code>hitl-loop.template.sh</code></td><td>ระหว่าง debug ขั้น cleanup ลบ log ที่ติด tag และต้นแบบที่ทิ้งได้ หรือย้ายไปที่ที่บอกชัดว่าเป็นของ debug</td></tr>
    <tr><td>setup-wiki</td><td><code>wiki/</code> (<code>index.md</code>, <code>_templates/</code>, <code>project/README.md</code>), หัวข้อ <code>## Wiki</code> ใน <code>AGENTS.md</code>, <code>CLAUDE.md</code></td><td>ตั้งค่าโปรเจกต์ครั้งแรก ถ้ารันซ้ำอาจเพิ่ม area หรือ sub-area, ย้ายไฟล์ไปโฟลเดอร์ปี หรือแก้กฎ <code>## Wiki</code> ตามที่ผู้ใช้ตกลง</td></tr>
    <tr><td>wiki</td><td>ไฟล์ใน <code>wiki/</code> ที่ setup-wiki ตั้งไว้: ไฟล์เรื่องใน <code>decisions/</code>, <code>experiments/</code>, <code>traps/</code>, หน้าสรุปใน <code>sources/</code> และ <code>README.md</code> ของ area</td><td>save หรือ ingest และเมื่อผู้ใช้ตกลงตามที่ lint หรือ ingest เสนอ ingest ลิงก์จะโหลดลงโฟลเดอร์ชั่วคราวนอกโปรเจกต์</td></tr>
    <tr><td>handoff</td><td>เอกสาร handoff ใน <code>$TMPDIR</code> (ถ้าไม่มีใช้ <code>/tmp</code>) นอกโปรเจกต์</td><td>สั่ง <code>/handoff</code></td></tr>
    <tr><td>story</td><td><code>.story/&lt;issue&gt;-&lt;slug&gt;/</code> (<code>progress.md</code>, <code>spec.md</code> ของงานเล็ก และไฟล์ของ <code>to-questionnaire</code>), <code>.story/.gitignore</code> และบรรทัด output ของ Playwright ใน <code>.git/info/exclude</code> รวมถึงไฟล์ที่ skill ที่ Story เรียกสร้างตามแถวของ skill นั้น</td><td>เริ่ม <code>/story</code> ใน repo</td></tr>
    <tr><td>screenshot</td><td><code>.story/&lt;slug&gt;/</code> (<code>capture/</code> รวมบันทึกรอบถ่าย <code>*.run.json</code> และ <code>compare.pairs.json</code>, <code>screenshots/</code> รวม <code>index.html</code>, <code>evidence.md</code>), <code>.gitignore</code> ใน <code>.story/</code> และ <code>.playwright-cli/</code> เฉพาะที่ยังไม่มี</td><td>ขอดูผลงานเป็นภาพ (<code>evidence.md</code> เฉพาะเมื่อใช้เป็นหลักฐาน)</td></tr>
    <tr><td>to-spec, to-tickets</td><td><code>.scratch/&lt;feature&gt;/</code></td><td>เลือก issue tracker แบบไฟล์ local (ถ้าเลือก GitHub/GitLab จะสร้างเป็น issue แทน)</td></tr>
    <tr><td>impeccable</td><td><code>.impeccable/</code>, <code>PRODUCT.md</code>, <code>DESIGN.md</code>, hook config</td><td>ใช้ workflow ออกแบบ, live หรือเปิด hooks</td></tr>
    <tr><td>prototype</td><td>ไฟล์ HTML เดียวข้างโมดูลที่ลอง (logic), component <code>VariantA</code>, <code>VariantB</code>, … กับ <code>PrototypeSwitcher</code> ในหน้าเดิม หรือ route ใหม่ที่ชื่อมีคำว่า <code>prototype</code> เช่น <code>/prototype/&lt;name&gt;</code> เมื่อไม่มีหน้าที่ใส่ได้ (UI), DB หรือไฟล์ทดลองที่ชื่อบอกว่าลบได้ถ้าคำถามเกี่ยวกับฐานข้อมูล และ branch ที่ทิ้งได้ไว้เก็บต้นแบบ</td><td>ทำต้นแบบ ตอนจบจะ commit ต้นแบบลง branch นั้นแทน main แล้วฝากลิงก์ไว้ใน issue</td></tr>
    <tr><td>skill-creator</td><td><code>&lt;skill-name&gt;-workspace/</code>, <code>evals/</code>, <code>*.skill</code></td><td>สร้าง skill, รัน eval หรือ package</td></tr>
    <tr><td>find-skills</td><td>โฟลเดอร์ skill และไฟล์ติดตั้งของ agent</td><td>ติดตั้งหรือสร้าง skill แบบ project scope</td></tr>
  </tbody>
</table>
