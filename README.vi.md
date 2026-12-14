<p align="center">
  <img src="assets/logo.png" width="96" height="96" alt="unslop-mind logo" />
</p>

# Unslop Mind

> **Một file thả-vào-là-chạy thay thế kiểu đoán mò 1 luồng của AI bằng 5 luồng tư duy song song — chắt lọc từ Linus Torvalds, Elon Musk, Charlie Munger, John Carmack và Richard Feynman.**

[![License: MIT](https://img.shields.io/badge/License-MIT-black.svg)](LICENSE)
[![Agents](https://img.shields.io/badge/Hỗ%20trợ-Claude%20Code%20%7C%20Cursor%20%7C%20Codex%20%7C%20Gemini%20%7C%20Copilot-blue.svg)](#cài-đặt)
[![CI](https://github.com/khoadev-vn/unslop-mind/actions/workflows/ci.yml/badge.svg)](https://github.com/khoadev-vn/unslop-mind/actions/workflows/ci.yml)

[English](README.md) · [Tiếng Việt](README.vi.md) · [Ví dụ Trước vs. Sau](examples/BEFORE_AFTER.md)

---

## Vấn đề

Hầu hết AI coding agent chỉ có **1 luồng suy nghĩ**: nghe yêu cầu → cắm đầu gõ code ngay.

Hệ quả quen thuộc trong mọi dự án:

- **Sai cấu trúc dữ liệu** → `if/else` lồng 5 tầng và đống cờ boolean dễ sinh trạng thái vô lý.
- **Thiên kiến viết thêm** → đẻ ra hàng loạt Factory/Wrapper/Service cho việc chỉ cần 1 hàm 20 dòng.
- **Lạc quan mù & nịnh bợ** → khen cả ý tưởng có lỗ hổng rõ ràng, vá triệu chứng thay vì sửa gốc.
- **Không đọc ngữ cảnh thật** → tự viết hàm trùng lặp mà không xem codebase đã có gì.
- **Nói suông** → bảo *"xong rồi, chắc chạy ổn"* dù chưa chạy lệnh kiểm chứng nào.

---

## 5 Luồng Tư Duy Song Song

Thay vì checklist dài dòng, **Unslop Mind** chạy **5 luồng tư duy độc lập cùng lúc** trước khi chạm vào code:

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
| **`[DATA]`** | **Linus Torvalds** | Cấu trúc dữ liệu / state nào khiến trạng thái sai không thể tồn tại? |
| **`[CUT]`** | **Elon Musk** | Wrapper, flag, class hay yêu cầu nào xóa/gộp được trước khi code? |
| **`[INVERT]`** | **Charlie Munger** | Đoạn này sẽ nổ kiểu gì? Có đang vá ngọn hoặc nịnh ý tưởng sai không? |
| **`[GROUND]`** | **John Carmack** | Repo đã có sẵn gì để tái sử dụng trong 1 hàm phẳng, dễ đọc? |
| **`[PROOF]`** | **Richard Feynman** | Cái gì đã kiểm chứng, cái gì đang đoán? Lệnh nào chứng minh cả path lỗi? |

---

## 5 Dòng Stream Trace Trước Khi Sửa Code

Với mọi task đáng kể, AI xuất đúng **5 dòng ngắn gọn** trước khi chạm vào file:

```text
[DATA]   OrderStatus = "pending" | "paid" | "failed" | "cancelled" (bỏ 4 cờ rời rạc)
[CUT]    Không tạo RetryManagerFactory — viết đúng 1 hàm retryOrder() 24 dòng
[INVERT] Webhook gọi trùng 2 lần? Chặn bằng idempotency key + từ chối nếu đã paid
[GROUND] Dùng lại withTx() trong src/db/tx.ts theo đúng style lỗi của repo
[PROOF]  Chạy unit test: retry 2 lần chỉ trừ tiền 1 lần
```

Bạn đọc toàn bộ hướng đi của AI trong **5 giây** và chặn ngay giả định sai *trước* khi nó sửa 10 file.

Xem đủ 4 tình huống thực tế trong [examples/BEFORE_AFTER.md](examples/BEFORE_AFTER.md).

---

## Cài đặt

### Cách A — Claude Code Plugin (dùng global)
```text
/plugin marketplace add khoadev-vn/unslop-mind
/plugin install unslop-mind@unslop-mind
```

### Cách B — Thả file trực tiếp vào dự án

| Agent / IDE | Đường dẫn trong dự án của bạn |
|-------------|-------------------------------|
| **Claude Code** | `CLAUDE.md` (và/hoặc `.claude/skills/unslop-mind/SKILL.md`) |
| **Codex / OpenCode / Aider / Windsurf** | `AGENTS.md` (và/hoặc `.agents/skills/unslop-mind/SKILL.md`) |
| **Gemini CLI / Antigravity** | `GEMINI.md` (và/hoặc `.agents/skills/unslop-mind/SKILL.md`) |
| **Cursor** | `.cursor/rules/unslop-mind.mdc` |
| **GitHub Copilot** | `.github/copilot-instructions.md` |

### Cách C — Cài tự động (an toàn, không tự ghi đè file cũ)

Mặc định từ chối ghi đè nếu dự án đã có file rule (trừ khi thêm `--force` hoặc `--backup`), và hỗ trợ chọn riêng 1 agent bằng `--agent`:

**Windows (PowerShell):**
```powershell
.\scripts\install.ps1 -Target C:\duong-dan\toi\du-an
.\scripts\install.ps1 -Target C:\duong-dan\toi\du-an -Backup -Agent claude
```

**macOS / Linux:**
```bash
./scripts/install.sh /duong-dan/toi/du-an
./scripts/install.sh /duong-dan/toi/du-an --backup --agent claude
```

---

## Dấu hiệu nhận biết AI đang hoạt động đúng

- **Diff ngắn và phẳng hơn** — ít đẻ file mới, wrapper hay helper thừa.
- **Chốt dữ liệu rõ trước khi viết nhánh `if/else`**.
- **Dám phản biện thẳng** khi yêu cầu có lỗi thiết kế rõ ràng.
- **Sửa đúng chỗ cần sửa**, tái sử dụng hàm sẵn có của repo.
- **Luôn có bằng chứng chạy thật** trước khi báo xong.

---

## CLI & Hook kiểm soát đi kèm (`unslop`)

Ngoài bộ file rule, `unslop-mind` có sẵn CLI Python 0 dependency (`scripts/unslop.py`) và hook tùy chọn cho Git / Claude Code:

```bash
# 1. Quét git diff tìm dấu hiệu code rác (nuốt lỗi catch{}, print/console.log sót, TODO, đẻ nhiều file)
python scripts/unslop.py audit --staged --strict

# 2. Kiểm tra dự án đã cài đủ rule cho những agent nào
python scripts/unslop.py doctor /duong-dan/toi/du-an

# 3. Xuất mẫu Stream Trace 5 dòng hoặc kiểm tra tính hợp lệ
python scripts/unslop.py trace --template
```

Ép kiểm tra tự động (tùy chọn):
- **Git pre-commit hook:** copy `hooks/pre-commit` vào `.git/hooks/pre-commit` (`chmod +x`).
- **Claude Code Stop hook:** xem `hooks/claude-settings.example.json` để tự chạy `unslop audit` mỗi khi Claude làm xong task.

---

## Kiểm tra tính nhất quán repo

```bash
python scripts/verify_repo.py
```

---

## Ghi nhận đóng góp

- Cảm ơn [@DongDuong2001](https://github.com/DongDuong2001) đã test kỹ và mở [#1](https://github.com/khoadev-vn/unslop-mind/issues/1) chỉ ra lỗi installer `v1.0.0` và đường dẫn `SKILL.md`.

---

## Giấy phép

MIT — xem [LICENSE](LICENSE). Phát triển bởi **Nguyen Vo Anh Khoa**.
