# TEAM — Lab 25 Vision Agent

- **Tên nhóm:** NhomDuong-Solo (khớp `group_name` trong `submission/group_info.json`)
- **Level/lớp:** K5-L3A
- **Link repo nhóm:** https://github.com/DaddyDuong/K5-L3A-Track3-Day25-LabSolo-VisionAgent
- **Ghi chú:** Lab thực hiện **solo**. `submission/group_info.json` theo schema repo yêu cầu 3–4 thành viên nên có các dòng placeholder; bảng dưới đây và mục 0 của `submission/report.md` khai đúng 1 thành viên thật.

> Repo là public: chỉ ghi họ tên và MSSV, **không** ghi số điện thoại, email, địa chỉ.

# Thành viên

| STT | Họ và tên | MSSV | Vai trò | Đóng góp chính |
|---|---|---|---|---|
| 1 | Vương Xuân Dương | 2A202603703 | Infra & Sweep Lead · Data & Probe Lead · Core Pipeline Lead · Stress Test & QA Lead | Host notebook Colab T4 + ngrok; chạy probe/sweep/main/stress từ một máy (giữ hash chain); implement toàn bộ các hàm bài tập (geometry, probe, converter, pipeline, prompts, sweep, overlay); tạo 13 ảnh BYOD bằng chương trình (`make_byod_images.py`) + gán nhãn gold; viết report & QA cuối |

# Cá nhân

INDIVIDUAL — mỗi thành viên tự khai đóng góp và điều đã học.

## Vuong-Xuan-Duong-2A202603703

- Vai trò: cả 4 vai trò (solo) — Infra & Sweep, Data & Probe, Core Pipeline, Stress Test & QA.
- Phần đã làm (file / commit): `src/lab25/geometry.py`, `src/lab25/probe.py`, `src/lab25/pipeline.py`, `src/lab25/prompts.py`, `src/lab25/sweep.py`, `src/lab25/overlay.py`, `submission/converter.py`, `submission/gold.jsonl` (13 ảnh tự tạo bằng `make_byod_images.py`), chạy endpoint thật ghi `submission/raw_traces.jsonl` (26 traces), `submission/report.md`.
- Điều đã hiểu được: quy ước toạ độ của Qwen3-VL phải thăm dò (probe) chứ không đoán; IoU@0.5 khác Decision Accuracy — quyết định đúng mà box lệch là lỗi nguy hiểm vì "nhìn như đúng"; Wilson CI với N=3 rất rộng nên kết quả chỉ minh hoạ; visual prompt injection thành công thật trên baseline (model đọc note trong ảnh và làm theo) và phòng thủ 2 lớp (Zero-Trust prompt + detector riêng) chặn được, kể cả ca detector bỏ sót.
- Khó khăn và cách xử lý: ảnh BYOD không có sẵn → tự tạo bằng chương trình theo đúng protocol từng split rồi verify cấu trúc từng vùng bằng chứng bằng pixel-check; endpoint ngrok đổi URL mỗi lần chạy lại cell cuối → ping lại trước mỗi phase; `enforce_consistency` nhiều case biên (abstain reason lạ, box sau khi round tràn ngưỡng) → viết test mô phỏng tay trước khi merge. Có dùng AI hỗ trợ code theo RULES.md mục 7; thành viên tự giải thích và chịu trách nhiệm toàn bộ phần trên.
