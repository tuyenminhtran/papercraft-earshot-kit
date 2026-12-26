# Papercraft + Earshot YouTube Shorts / TikTok Kit

Bộ skill & quy trình trọn gói để dựng video **3D pop-up papercraft 9:16 (`1080×1920`, 30fps, 60–65s)** kèm **âm thanh SFX/ambience CPU-local (`earshot`)**, tối ưu **low-RAM** và **bật kiếm tiền YouTube (YPP)** — tách riêng hoàn toàn khỏi dự án cá nhân để gửi cho bạn bè làm chung.

---

## Cấu trúc thư mục

```text
Papercraft-Earshot-Kit/
├── README.md                          # Hướng dẫn cài đặt & quy trình làm 1 tập
├── skills/
│   ├── papercraft/                    # Skill dựng 3D pop-up paper diorama (MIT, xikhar/papercraft)
│   ├── earshot/                       # Skill tạo SFX & ambience cục bộ bằng CPU (MIT, Leonxlnx/earshot)
│   ├── real-sound/                    # Skill hỗ trợ âm thanh thực tế đi kèm earshot
│   └── youtube-ypp-anti-repetition/   # Checklist tránh nội dung lặp lại, giữ bật kiếm tiền YPP
├── templates/
│   ├── lib/                           # Thư viện JS papercraft dùng chung (paperkit-2d/3d, motion, life)
│   ├── build_short_vo_lowram.py       # Script ghép voice + hook 0s + nhãn giấy + -16 LUFS (LOW-RAM!)
│   └── UPLOAD_TEMPLATE.txt            # Mẫu title/description/caption/pinned comment/checklist
└── setup/
    ├── requirements.txt               # Danh sách Python packages (cài earshot từ GitHub zip)
    └── setup_windows.ps1              # Script tự tạo .venv & cài đặt trên Windows
```

---

## 1. Cài đặt nhanh trên máy mới (Windows)

**Yêu cầu sẵn:** Python 3.11+, `ffmpeg` + `ffprobe` trong PATH, và Google Chrome (cho Playwright render).

```powershell
# 1) Copy cả 4 thư mục trong skills\ vào thư mục skills của AI agent
#    Ví dụ với Antigravity / Claude / Codex:
#    - C:\Users\<USER>\.agents\skills\
#    - hoặc C:\Users\<USER>\.gemini\config\skills\

# 2) Chạy script cài Python venv + earshot + playwright:
cd setup
.\setup_windows.ps1
```

> **Lưu ý quan trọng khi cài `earshot`:**
> Luôn cài từ **GitHub archive** (`https://github.com/Leonxlnx/earshot/archive/refs/heads/main.zip`), **KHÔNG** chạy `pip install earshot` trên PyPI (trùng tên project khác!). Bản gốc chạy 100% bằng CPU, không tải model, không cần GPU.

---

## 2. Quy chuẩn thư mục cho mỗi tập (cực gọn!)

```text
episodes/<XX-ten-tap>/
├── SOURCES.md           # Liệt kê nguồn kiểm chứng từng chi tiết trước khi dựng
├── index.html
├── harness.js
├── scene.js
├── make_labels.py       # Xuất hook0.png + scene1..scene6.png
├── audio/               # audio_spec.json, file SFX/bed earshot, voice 01.mp3..06.mp3
├── labels/
└── out/                 # CHỈ ĐỂ ĐÚNG FILE ĐĂNG:
    ├── <ten>_65s_final_vo.mp4
    ├── <ten>_en.srt
    ├── <ten>_vi.srt
    ├── thumb_<ten>.jpg
    ├── UPLOAD.txt
    └── _work/           # Toàn bộ *_raw.mp4, bản nháp, contact sheet kiểm tra
```

---

## 3. Quy tắc kỹ thuật bắt buộc (rút từ lỗi thực tế)

1. **Chống tràn RAM `ffmpeg` (quan trọng!):**
   - **KHÔNG** dùng `split=2` + `trim` muộn (ví dụ cắt `t=58s`) + `concat` → sẽ ngốn **7+ GB RAM** và treo máy!
   - **LUÔN** dùng 2 input `-ss`/`-t` riêng biệt + loop từng PNG nhãn đúng khoảng vài giây nó hiện + `-threads 4` (xem mẫu trong `templates/build_short_vo_lowram.py` — chỉ ~1 GB RAM, chạy 15–35s/tập).
2. **Render tuần tự 1 tập/lần:** Không mở 2 headless Chrome WebCodecs cùng lúc để tránh nghẽn GPU/RAM.
3. **Font nhãn tiếng Anh trên Windows (Georgia):** Không có glyph `→` / `↔` (sẽ hiện ô vuông `□`) → luôn dùng chữ **`TO`** hoặc dấu chấm giữa **`·`**.
4. **Hook giữ chân ≥ 60%:**
   - Giây `0.0–1.8s`: **Flash-forward cảnh cao trào** + **hook card đậm hiện NGAY frame 0** (không fade-in chậm!).
   - Voiceover bắt đầu ngay `t = 0.04s`, cắt bớt khoảng lặng đầu câu.
   - Safe area 9:16 `1080×1920`: đặt chữ/nhãn trong **`x: 120–888, y: 288–1248`**.
5. **Chống trùng lặp YPP (`youtube-ypp-anti-repetition`):**
   - Mỗi tập phải đổi **palette màu**, **bối cảnh kiến trúc**, **cơ chế chuyển động chính**, và **ambience `earshot`**.
   - Nếu dùng ElevenLabs để bật kiếm tiền thương mại: cần gói trả phí (**Starter+**).
   - `papercraft` (MIT) & `earshot` (MIT, audio tự sinh được phép dùng thương mại không cần credit).
6. **Upload phụ đề đa ngôn ngữ trên YouTube Studio:**
   - Khi upload video: gắn **`*_en.srt`** vào đúng ô ngôn ngữ gốc (`Tiếng Anh (Hoa Kỳ)`).
   - Sau khi lưu: vào **YouTube Studio → `Phụ đề` → `+ Thêm ngôn ngữ` → `Tiếng Việt`** → tải **`*_vi.srt`**.

---

## 4. Nguồn gốc & bản quyền skill
- `papercraft`: https://github.com/xikhar/papercraft (MIT License)
- `earshot` (+ `real-sound`): https://github.com/Leonxlnx/earshot (MIT License)
- `youtube-ypp-anti-repetition`: Checklist tổng hợp dựa trên chính sách YouTube Partner Program (Inauthentic Content / Reused Content).
