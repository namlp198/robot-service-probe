# robot-service-probe

## Purpose

Board A: máy chẩn đoán Wi-Fi cầm tay cho robot (ESP32-S3, KiCad 10).

Trạng thái: Cổng 4 đã duyệt, đã xuất file sản xuất rev 0.5 (lùi đồng lớp trong quanh lỗ vít, sửa BOM). Chưa đặt hàng, chưa thử trên phần cứng.

- [Schematic (PDF)](outputs/schematic.pdf), [báo cáo ERC](outputs/erc.rpt)
- [Yêu cầu và mâu thuẫn](docs/requirements.md)
- [Linh kiện](docs/parts.md), [đối chiếu chân](docs/pin-crosscheck.md)
- [Đặt linh kiện, stackup, luật thiết kế](docs/layout.md)
- [Review độc lập](docs/review.md), [báo cáo DRC](outputs/drc.rpt), [các lớp đồng (PDF)](outputs/board-copper.pdf)
- [File sản xuất](docs/fabrication.md), [bring-up](docs/bringup.md)
- [Dây nối J1](docs/j1-harness.md)
- [Tính toán](docs/calculations.md)
- [Sơ đồ khối](docs/block-diagram.md)

## Build and run

Repo phần cứng, không có bước biên dịch: "build" là chạy lại các phép kiểm dưới đây. CI chạy chúng trên mỗi push và PR ([ci.yml](.github/workflows/ci.yml)).

Cần Python 3 với PyYAML và KiCad 10.

| Lệnh | Việc |
|---|---|
| `python checks/calc.py` | Tính lại các giá trị |
| `python checks/check_netlist.py` | So mọi chân với `checks/expected_nets.yaml` |
| `python checks/test_check_netlist.py` | Cố ý nối sai trên bản sao để chứng minh script bắt được lỗi |
| `python checks/check_erc_full.py` | ERC với cả 4 loại kiểm KiCad mặc định bỏ qua; in lý do của cảnh báo được chấp nhận |
| `python checks/check_bom.py` | Mọi linh kiện có hãng, mã, số LCSC; điện trở 1 % |
| `python checks/check_fab.py` | Dựng lại net từ Gerber, so với schematic; so BOM và vị trí lắp (cần Node.js) |
| `python checks/check_drc_full.py` | DRC với mọi loại kiểm |
| `<KiCad>\bin\python.exe checks/check_routing.py` | Đo GND, SWD, USB, CAN, điện trở đường nguồn (cần Node.js) |
| `node checks/impedance.mjs` | Tính trở kháng cặp USB và CAN |
| `<KiCad>\bin\python.exe checks/check_placement.py` | Đo khoảng cách các linh kiện quan trọng |
| `python checks/check_pins.py --write` | So chân datasheet, symbol và pad |

`checks/expected_nets.yaml` viết tay từ đề bài. Không sinh nó từ schematic.

`tools/gen_schematic.py` vẽ lại toàn bộ schematic và **ghi đè** các file `.kicad_sch`. Nếu đã sửa tay trong KiCad thì không chạy lại script này. `tools/gen_board.py` cũng vậy với file `.kicad_pcb`; nó tự dừng khi board đã có dây. Muốn đi dây lại từ đầu: `gen_board.py --discard-tracks`, rồi `route_board.py` (khoảng 1 phút). `tools/render_board.py` tạo lại ảnh, `tools/export_fab.py` tạo lại file sản xuất.
