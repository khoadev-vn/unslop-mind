# Five Minds

> **5 luồng tư duy song song chắt lọc từ Linus Torvalds, Elon Musk, Charlie Munger, John Carmack và Richard Feynman — đóng gói gọn nhẹ thả thẳng vào mọi AI Coding Agent.**

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Works With](https://img.shields.io/badge/Agents-Claude%20Code%20%7C%20Cursor%20%7C%20Codex%20%7C%20Gemini%20%7C%20Copilot-blue.svg)](#cài-đặt)
[![CI](https://img.shields.io/badge/CI-verified-success.svg)](.github/workflows/ci.yml)

AI bình thường chỉ có **1 luồng**: nghe yêu cầu → cắm đầu gõ code.

**Five Minds** ép AI chạy **5 luồng tư duy song song** trước khi chạm vào file — và thể hiện toàn bộ suy nghĩ trong đúng **5 dòng Stream Trace**.

[English (README.md)](README.md) · [Ví dụ Trước vs. Sau](examples/BEFORE_AFTER.md)

---

## 5 Luồng Tư Duy Song Song

```mermaid
flowchart LR
    P["Task / Bug"] --> D["[DATA] Linus Torvalds<br/>Dữ liệu trước, code sau"]
    P --> C["[CUT] Elon Musk<br/>Nguyên lý gốc & cắt bỏ"]
    P --> I["[INVERT] Charlie Munger<br/>Tư duy ngược & phản biện"]
    P --> G["[GROUND] John Carmack<br/>Ngữ cảnh thật & tối giản"]
    P --> F["[PROOF] Richard Feynman<br/>Trung thực & kiểm chứng"]
    D --> T["5-Line Stream Trace"]
    C --> T
    I --> T
    G --> T
    F --> T
    T --> O["Code gọn, đúng gốc, có bằng chứng"]
```

| Luồng | Tư duy từ | Câu hỏi cốt lõi |
|-------|-----------|-----------------|
| **`[DATA]`** | **Linus Torvalds** | Cấu trúc dữ liệu / state nào khiến đống `if/else` tự biến mất? |
| **`[CUT]`** | **Elon Musk** | Wrapper, flag, class hay yêu cầu nào xóa được trước khi code? |
| **`[INVERT]`** | **Charlie Munger** | Đoạn này sẽ nổ kiểu gì? Có đang vá ngọn hoặc nịnh ý tưởng sai không? |
| **`[GROUND]`** | **John Carmack** | Repo đã có sẵn gì để tái sử dụng trong 1 hàm phẳng, dễ đọc? |
| **`[PROOF]`** | **Richard Feynman** | Cái gì đã kiểm chứng, cái gì đang đoán? Lệnh nào chứng minh cả path lỗi? |

---

## Nhìn thực tế khi AI trả lời

Thay vì đẻ ra 4 file boilerplate rối rắm, AI chạy đúng 5 dòng tư duy rồi mới sửa gọn:

```text
[DATA]   OrderStatus = "pending" | "paid" | "failed" | "cancelled" (bỏ cờ boolean rời rạc)
[CUT]    Không tạo RetryManagerFactory — viết đúng 1 hàm retryOrder() 24 dòng
[INVERT] Webhook gọi trùng 2 lần? Chặn bằng idempotency key + từ chối nếu đã paid
[GROUND] Dùng lại withTx() trong src/db/tx.ts theo đúng style lỗi của repo
[PROOF]  Chạy unit test: retry 2 lần chỉ trừ tiền 1 lần
```

Xem đủ 4 tình huống thực tế trong [examples/BEFORE_AFTER.md](examples/BEFORE_AFTER.md).

---

## Cài đặt

**Windows (PowerShell):**
```powershell
.\scripts\install.ps1 -Target C:\duong-dan\toi\du-an
```

**macOS / Linux:**
```bash
./scripts/install.sh /duong-dan/toi/du-an
```

| Agent / IDE | File sử dụng |
|-------------|--------------|
| **Claude Code** | `CLAUDE.md` (hoặc `.claude-plugin/plugin.json` / `skills/five-minds/SKILL.md`) |
| **Codex / OpenCode / Aider / Windsurf** | `AGENTS.md` |
| **Gemini CLI / Antigravity** | `GEMINI.md` hoặc `skills/five-minds/SKILL.md` |
| **Cursor** | `.cursor/rules/five-minds.mdc` |
| **GitHub Copilot** | `.github/copilot-instructions.md` |

---

## Kiểm tra tính nhất quán repo

```bash
python scripts/verify_repo.py
```

---

## Giấy phép

MIT — xem [LICENSE](LICENSE). Phát triển bởi **Astrix**.
