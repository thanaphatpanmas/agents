# Skills (`~/.agents/skills`)

> **Last updated:** 2026-12-28 Asia/Bangkok (UTC+07:00)

**[OpenCode](https://opencode.ai/docs/skills/)** อ่าน `~/.agents/skills` ได้โดยตรง ดูสถานะได้จากคอลัมน์ Agents ไม่ต้องคัดลอกไป `~/.config/opencode/skills` อีกชุด ใช้ `@ชื่อ-skill` เพื่อเรียกเอง เช่น `@story`

`story`, `setup-wiki`, `grill-me`, `grill-with-docs`, `to-spec`, `to-tickets`, `to-questionnaire`, `setup-matt-pocock-skills`, `improve-codebase-architecture`, `retro` และ `handoff` ตั้ง `disable-model-invocation: true` ใน `SKILL.md` อยู่แล้ว OpenCode จึงไม่ใส่คำอธิบายในรายการที่ส่งให้โมเดลทุกเทิร์น แต่ยังเรียกด้วยชื่อได้ ถ้าต้องการซ่อนเฉพาะใน OpenCode ให้ตั้ง `opencode/autoinvoke: false` ใต้ `metadata` ของ skill นั้น

## Sync และ Token

<details>
<summary>ความหมายของคอลัมน์ Agents, Claude และ Codex</summary>

คอลัมน์เหล่านี้บอกว่า skill อยู่ครบทุกที่ที่ควรอยู่หรือยัง

- **Agents**: `~/.agents/skills` เป็นที่เก็บหลัก `npx skills` ติดตั้ง skill ลงที่นี่ ✅ = มี skill แล้ว
- **Claude**: Claude อ่าน skill จาก `~/.claude/skills` จึงต้องมี symlink ชี้มาที่ `~/.agents/skills` ✅ (symlink) = มี symlink แล้ว
- **Codex**: Codex อ่าน `~/.agents/skills` เองได้ จึงไม่ต้องมีอะไรใน `~/.codex/skills` ➖ = ไม่มี ซึ่งถูกต้อง ถ้าเจอ symlink ในนั้นแปลว่าเกินมา
- แถว `AGENTS.md` แสดง symlink ในสามคอลัมน์นี้ ส่วน OpenCode มี symlink แยกอีกหนึ่งจุด (ดู [Global](instructions.md#global))

</details>

ตัวเลข token ประมาณด้วย `o200k_base` เฉพาะรายการในตาราง ไม่รวม skill ที่มากับ OpenCode หรือที่ติดตั้งเพิ่มเฉพาะเครื่อง

- **Tokens เริ่มต้น**: `name` กับ `description` ที่ agent โหลดทุก session แม้ไม่ได้ใช้ skill นั้น ถ้า skill เริ่มได้เฉพาะเมื่อผู้ใช้พิมพ์คำสั่ง จะเป็น 0 เพราะไม่ถูกโหลด ส่วนแถว `AGENTS.md` นับทั้งไฟล์
- **Tokens เมื่อเรียกใช้**: `SKILL.md` ทั้งไฟล์ที่โหลดเพิ่มเมื่อ skill ถูกเรียก ไม่รวมไฟล์ใน `references/` ที่อ่านภายหลังตามขั้นตอน

<table>
  <thead>
    <tr><th>Skill</th><th>Agents</th><th>Claude</th><th>Codex</th><th>ลิงก์ติดตั้ง</th><th>Tokens เริ่มต้น</th><th>Tokens เมื่อเรียกใช้</th></tr>
  </thead>
  <tbody>
    <tr><th colspan="7" align="left">Instruction file</th></tr>
    <tr><td>AGENTS.md</td><td>✅ (symlink)</td><td>✅ (symlink)</td><td>✅ (symlink)</td><td><a href="https://github.com/thanaphatpanmas/agents/blob/main/AGENTS.md">AGENTS.md</a></td><td>1,121</td><td>—</td></tr>
    <tr><th colspan="7" align="left">วางแผนและจัดการงาน</th></tr>
    <tr><td>grill-me</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/grill-me">grill-me</a></td><td>0</td><td>36</td></tr>
    <tr><td>grilling</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/grilling">grilling</a></td><td>49</td><td>405</td></tr>
    <tr><td>grill-with-docs</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/grill-with-docs">grill-with-docs</a></td><td>0</td><td>60</td></tr>
    <tr><td>domain-modeling</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/domain-modeling">domain-modeling</a></td><td>48</td><td>867</td></tr>
    <tr><td>to-spec</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/to-spec">to-spec</a></td><td>0</td><td>632</td></tr>
    <tr><td>to-tickets</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/to-tickets">to-tickets</a></td><td>0</td><td>1,262</td></tr>
    <tr><td>to-questionnaire</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/to-questionnaire">to-questionnaire</a></td><td>0</td><td>632</td></tr>
    <tr><td>setup-matt-pocock-skills</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/setup-matt-pocock-skills">setup-matt-pocock-skills</a></td><td>0</td><td>1,881</td></tr>
    <tr><td>setup-wiki</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thanaphatpanmas/agents/tree/main/skills/setup-wiki">setup-wiki</a></td><td>0</td><td>1,347</td></tr>
    <tr><td>wiki</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thanaphatpanmas/agents/tree/main/skills/wiki">wiki</a></td><td>78</td><td>833</td></tr>
    <tr><td>handoff</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/handoff">handoff</a></td><td>0</td><td>243</td></tr>
    <tr><td>story</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thanaphatpanmas/agents/tree/main/skills/story">story</a></td><td>0</td><td>2,219</td></tr>
    <tr><td>screenshot</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thanaphatpanmas/agents/tree/main/skills/screenshot">screenshot</a></td><td>165</td><td>2,214</td></tr>
    <tr><td>commit</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thanaphatpanmas/agents/tree/main/skills/commit">commit</a></td><td>119</td><td>1,958</td></tr>
    <tr><td>pr</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thanaphatpanmas/agents/tree/main/skills/pr">pr</a></td><td>118</td><td>2,112</td></tr>
    <tr><td>workload</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thanaphatpanmas/agents/tree/main/skills/workload">workload</a></td><td>123</td><td>2,729</td></tr>
    <tr><td>short-notes</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thanaphatpanmas/agents/tree/main/skills/short-notes">short-notes</a></td><td>148</td><td>1,032</td></tr>
    <tr><th colspan="7" align="left">ออกแบบและพัฒนา Frontend</th></tr>
    <tr><td>design-taste-frontend</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/Leonxlnx/taste-skill">taste-skill</a></td><td>234</td><td>8,232</td></tr>
    <tr><td>impeccable</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/pbakaus/impeccable">impeccable</a></td><td>143</td><td>2,897</td></tr>
    <tr><td>prototype</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/prototype">prototype</a></td><td>52</td><td>577</td></tr>
    <tr><td>ui-ux-pro-max</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/nextlevelbuilder/ui-ux-pro-max-skill/ui-ux-pro-max">ui-ux-pro-max</a></td><td>130</td><td>4,419</td></tr>
    <tr><td>modern-web-guidance</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/googlechrome/modern-web-guidance/modern-web-guidance">modern-web-guidance</a></td><td>226</td><td>2,308</td></tr>
    <tr><td>typescript-magician</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mcollina/skills/typescript-magician">typescript-magician</a></td><td>123</td><td>1,050</td></tr>
    <tr><td>vercel-react-best-practices</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/vercel-labs/agent-skills/vercel-react-best-practices">vercel-react-best-practices</a></td><td>85</td><td>1,764</td></tr>
    <tr><td>vercel-composition-patterns</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/vercel-labs/agent-skills/vercel-composition-patterns">vercel-composition-patterns</a></td><td>75</td><td>626</td></tr>
    <tr><th colspan="7" align="left">ฐานข้อมูล</th></tr>
    <tr><td>supabase-postgres-best-practices</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/supabase/agent-skills/supabase-postgres-best-practices">supabase-postgres-best-practices</a></td><td>202</td><td>707</td></tr>
    <tr><th colspan="7" align="left">คุณภาพ ประสิทธิภาพ และ SEO</th></tr>
    <tr><td>scrutinize</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thananon/9arm-skills/blob/main/skills/engineering/scrutinize/SKILL.md">scrutinize</a></td><td>128</td><td>1,087</td></tr>
    <tr><td>best-practices</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://officialskills.sh/addyosmani/skills/best-practices">best-practices</a></td><td>65</td><td>2,990</td></tr>
    <tr><td>performance</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://officialskills.sh/addyosmani/skills/performance">performance</a></td><td>62</td><td>3,291</td></tr>
    <tr><td>seo</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://officialskills.sh/addyosmani/skills/seo">seo</a></td><td>59</td><td>3,234</td></tr>
    <tr><th colspan="7" align="left">Debug ทดสอบ และวิเคราะห์ระบบ</th></tr>
    <tr><td>diagnosing-bugs</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/diagnosing-bugs">diagnosing-bugs</a></td><td>53</td><td>2,034</td></tr>
    <tr><td>post-mortem</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/thananon/9arm-skills/blob/main/skills/engineering/post-mortem/SKILL.md">post-mortem</a></td><td>135</td><td>3,157</td></tr>
    <tr><td>tdd</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/tdd">tdd</a></td><td>46</td><td>833</td></tr>
    <tr><td>codebase-design</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/codebase-design">codebase-design</a></td><td>71</td><td>1,349</td></tr>
    <tr><td>improve-codebase-architecture</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/improve-codebase-architecture">improve-codebase-architecture</a></td><td>0</td><td>1,343</td></tr>
    <tr><td>verification-before-completion</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/obra/superpowers/tree/main/skills/verification-before-completion">verification-before-completion</a></td><td>59</td><td>854</td></tr>
    <tr><td>playwright-cli</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://github.com/microsoft/playwright-cli/tree/main/skills/playwright-cli">playwright-cli</a></td><td>32</td><td>3,863</td></tr>
    <tr><th colspan="7" align="left">ค้นหาเอกสาร</th></tr>
    <tr><td>find-docs</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/upstash/context7/find-docs">find-docs</a></td><td>185</td><td>1,781</td></tr>
    <tr><th colspan="7" align="left">จัดการและสร้าง skill</th></tr>
    <tr><td>find-skills</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/vercel-labs/skills/find-skills">find-skills</a></td><td>80</td><td>1,303</td></tr>
    <tr><td>skill-creator</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/anthropics/skills/skill-creator">skill-creator</a></td><td>79</td><td>7,241</td></tr>
    <tr><td>writing-for-agents</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/writing-for-agents">writing-for-agents</a></td><td>44</td><td>2,349</td></tr>
    <tr><td>retro</td><td>✅</td><td>✅ (symlink)</td><td>➖ (ใช้ ~/.agents)</td><td><a href="https://skills.sh/mattpocock/skills/retro">retro</a></td><td>0</td><td>955</td></tr>
    <tr><th colspan="7" align="left">รวม</th></tr>
    <tr><td colspan="5">รวม skills 42 ตัว</td><td>3,216</td><td>—</td></tr>
    <tr><td colspan="5">ข้อความครอบ AGENTS และ mapping path</td><td>31</td><td>—</td></tr>
    <tr><th colspan="5" align="left">รวมทั้งหมด (ประมาณ, o200k_base)</th><th>4,368</th><th>—</th></tr>
  </tbody>
</table>

## จัดการ skill

ติดตั้งและดูแล skill ด้วย [`npx skills`](https://github.com/vercel-labs/skills)
