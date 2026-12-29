# Repo rules

## Rules

- `checks/expected_nets.yaml` và `checks/datasheet_pins.yaml` viết tay từ đề bài và datasheet. Không sinh chúng từ schematic.
- Không tắt, hạ mức hay loại trừ lỗi ERC/DRC để cho qua. Cảnh báo được chấp nhận phải ghi kèm lý do.
- Mỗi IC, connector, module có mã nhà sản xuất và datasheet đã đọc; chưa xác minh thì ghi rõ `CHƯA XÁC MINH`.
- Không tự đặt hàng, không gửi file sản xuất ra dịch vụ ngoài.
- Đổi board hoặc BOM thì tăng rev, xuất lại bằng `tools/export_fab.py` và chạy `checks/check_fab.py`.

## Special handling

- `tools/gen_schematic.py`, `tools/gen_board.py` và `tools/route_board.py` **ghi đè** mọi sửa đổi làm tay trong KiCad.
- Không ghi đè file đang mở trong KiCad.
- `outputs/fab/` được commit nguyên byte (`.gitattributes`), không sửa tay.
- `checks/check_placement.py` và `check_routing.py` chạy bằng python của KiCad (có `pcbnew`).

## Exceptions

- `repo.manifest.json` ghi `type: firmware` vì chuẩn chưa có loại cho repo phần cứng.
