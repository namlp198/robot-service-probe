# Architecture

## Context

Máy chẩn đoán Wi-Fi cầm tay (board A). Cắm vào cổng dịch vụ của robot (board B, repo `robot-service-port`) qua ổ
MIL-DTL-26482, lấy nguồn 9-48 V từ robot hoặc 5 V từ USB-C, rồi debug SWD, đọc SWO/UART và nói chuyện CAN FD với
STM32 của robot qua Wi-Fi. Sơ đồ khối: [block-diagram.md](block-diagram.md).

## Modules

| Khối | File schematic | Trách nhiệm |
|---|---|---|
| Nguồn | `power.kicad_sch` | Bảo vệ đầu vào, buck 5 V và 3.3 V, chọn nguồn |
| ESP32 | `esp32.kicad_sch` | Module ESP32-S3, giám sát reset |
| CAN | `can.kicad_sch` | MCP2518FD, TCAN3413, kết thúc bus, ESD |
| Target | `target.kicad_sch` | SWD, SWO, NRST, UART tới robot qua bus switch |
| USB và giao diện | `usb_ui.kicad_sch` | USB-C, nút, LED |

Sheet gốc `robot-service-probe.kicad_sch` nối các sheet.

## Folder structure

| Thư mục | Nội dung |
|---|---|
| gốc | Project KiCad: schematic, board, luật DRC |
| `lib/` | Footprint riêng của project |
| `tools/` | Script dựng schematic, board, đi dây, xuất file sản xuất |
| `checks/` | Script kiểm tra và dữ liệu đối chiếu viết tay |
| `docs/` | Tài liệu |
| `outputs/` | PDF, ảnh, báo cáo ERC/DRC, `fab/` chứa file sản xuất |

## Internal communication

Trên mạch: ESP32-S3 nói chuyện với MCP2518FD bằng SPI 16 MHz, MCP2518FD nối TCAN3413 bằng TXD/RXD, IO38 điều khiển
standby của transceiver. Bus switch chỉ nối tín hiệu SWD/UART khi VTREF của robot hợp lệ. Chi tiết:
[block-diagram.md](block-diagram.md).
