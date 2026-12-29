# Interfaces

## External interfaces

| Đối tác | Chiều | Mục đích | Spec |
|---|---|---|---|
| Board B (cổng dịch vụ) qua J1 | vào/ra | Nguồn, CAN, SWD, UART, VTREF, PLUG_DET | [j1-harness.md](j1-harness.md) |
| Target trên bàn qua J2 (STDC14) | vào/ra | Debug không qua J1 | [parts.md](parts.md) |
| Máy tính qua USB-C | vào/ra | Cấp nguồn, nạp và log ESP32 | |
| Máy tính qua Wi-Fi | vào/ra | Debug và CAN từ xa | do firmware quyết định, repo này không chứa firmware |

## Protocols

SWD và SWO (3.3 V, theo VTREF), UART, CAN FD (TCAN3413, 120 ohm chọn bằng jumper), USB 2.0, Wi-Fi 2.4 GHz.
Giao thức ứng dụng trên Wi-Fi: N/A: thuộc firmware, không nằm trong repo này.

## Ports and addresses

Chân J1 và chữ tiếp điểm PT: [j1-harness.md](j1-harness.md). Chân ESP32: [pin-crosscheck.md](pin-crosscheck.md).
Địa chỉ mạng, cổng TCP, CAN ID: N/A: thuộc firmware.

## Data formats

N/A: repo phần cứng, không định nghĩa bản tin. File sản xuất (Gerber, drill, BOM, CPL): [fabrication.md](fabrication.md).
