# robot-service-probe

Board A: máy chẩn đoán Wi-Fi cầm tay cho robot (ESP32-S3, KiCad 10).

Trạng thái: schematic xong, chờ duyệt Cổng 2. Chưa có PCB.

- [Schematic (PDF)](outputs/schematic.pdf), [báo cáo ERC](outputs/erc.rpt)
- [Yêu cầu và mâu thuẫn](docs/requirements.md)
- [Linh kiện](docs/parts.md), [đối chiếu chân](docs/pin-crosscheck.md)
- [Dây nối J1](docs/j1-harness.md)
- [Tính toán](docs/calculations.md)
- [Sơ đồ khối](docs/block-diagram.md)

## Kiểm tra

Cần Python 3 với PyYAML và KiCad 10.

| Lệnh | Việc |
|---|---|
| `python checks/calc.py` | Tính lại các giá trị |
| `python checks/check_netlist.py` | So mọi chân với `checks/expected_nets.yaml` |
| `python checks/test_check_netlist.py` | Cố ý nối sai trên bản sao để chứng minh script bắt được lỗi |
| `python checks/check_erc_full.py` | ERC với cả 4 loại kiểm KiCad mặc định bỏ qua; in lý do của cảnh báo được chấp nhận |
| `python checks/check_pins.py --write` | So chân datasheet, symbol và pad |

`checks/expected_nets.yaml` viết tay từ đề bài. Không sinh nó từ schematic.

`tools/gen_schematic.py` vẽ lại toàn bộ schematic và **ghi đè** các file `.kicad_sch`. Nếu đã sửa tay trong KiCad thì không chạy lại script này.
