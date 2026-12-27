# MCP

> **Last updated:** 2026-12-27 Asia/Bangkok (UTC+07:00)

ตรวจด้วย `claude mcp list`, `codex mcp list` และ `opencode mcp list` (config อยู่ที่ `~/.claude.json`, `~/.codex/config.toml` และ `mcp.servers` ใน `~/.config/opencode/opencode.jsonc` ตามลำดับ) ไม่นับ connector จาก claude.ai เช่น Claude Docs เพราะไม่ได้ลงในเครื่อง

<table>
  <thead>
    <tr><th>MCP</th><th>Claude</th><th>Codex</th><th>OpenCode</th><th>ใช้กับ skill</th><th>คำสั่งติดตั้ง</th></tr>
  </thead>
  <tbody>
    <tr><td>Context7</td><td>❌</td><td>❌</td><td>❌</td><td>—</td><td>ไม่ลง: find-docs ใช้ <code>npx ctx7</code> ได้โดยไม่ต้องมี MCP</td></tr>
  </tbody>
</table>
