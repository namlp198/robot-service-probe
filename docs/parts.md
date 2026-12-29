# Linh kiện chính, board A

Đã mở đọc datasheet, trừ mục ghi `CHƯA XÁC MINH`. "Tr." là số trang trong file PDF. Tồn kho và giá lấy ngày 2026-12-29 từ jlcsearch.tscircuit.com, không phải từ JLCPCB trực tiếp; kiểm lại trước khi đặt.

## 1. Bảng chọn

| Chức năng | Mã đầy đủ | Lý do chính (trang) | LCSC / tồn / USD | Datasheet |
|---|---|---|---|---|
| Module | ESP32-S3-WROOM-1U-N16R2 | 85 °C, PSRAM quad, không chiếm GPIO35–37 (tr. 3) | C3013945 / 2471 / 5.16 | [Espressif](https://www.espressif.com/sites/default/files/documentation/esp32-s3-wroom-1_wroom-1u_datasheet_en.pdf) |
| Buck 5 V | LM5164DDAR | VIN 6–100 V, 1 A, tON min 50 ns (tr. 4, 12) | C477928 / 1560 / 2.36 | [TI](https://www.ti.com/lit/ds/symlink/lm5164.pdf) |
| Cuộn cảm buck | SRN6045TA-330M | 33 µH, 145 mΩ, Isat 2.0 A, Irms 1.6 A | C2044311 / **231** / 0.62 | [Bourns](https://www.bourns.com/docs/Product-Datasheets/SRN6045TA.pdf) |
| Buck 3.3 V | AP63203WU-7 | 3.8–32 V, 2 A, ngõ ra 3.3 V cố định (tr. 1, 5) | C780769 / 646 / 1.27 | [Diodes](https://www.diodes.com/assets/Datasheets/AP63200-AP63201-AP63203-AP63205.pdf) |
| Chọn nguồn 5 V / USB | TPS2116DRLR | 2.5 A, chặn dòng ngược, ưu tiên VIN1 (tr. 1, 6). Chịu tối đa 6 V | C3235557 / 21207 / 0.38 | [TI](https://www.ti.com/lit/ds/symlink/tps2116.pdf) |
| Cầu chì | 045201.5MRL | 1.5 A chậm, 125 V DC, cắt 50 A | C151122 / 4777 / 0.33 | [Littelfuse, bản RS](https://docs.rs-online.com/de6f/0900766b8002c943.pdf) |
| TVS VIN | SMCJ60CA | VRWM 60 V, VBR 66.7–73.7 V, kẹp 96.8 V ở 15.5 A | C511910 / 7037 / 0.20 | [Bourns](https://www.bourns.com/docs/Product-Datasheets/SMCJ.pdf) |
| MOSFET P ×2 | ZXMP10A18GTA | −100 V, VGS ±20 V, 190 mΩ ở −6 V | C154718 / **12** / 1.66 | [Diodes](https://www.diodes.com/assets/Datasheets/ZXMP10A18G.pdf) |
| Bus switch | SN74CBTLV3245APWR | Ioff khi VCC = 0; Ron tối đa 7 Ω ở VI = 0 và 15 Ω ở VI = 2.4 V, VCC = 3 V (tr. 7) | C7156 / 1815 / 0.64 | [TI](https://www.ti.com/lit/ds/symlink/sn74cbtlv3245a.pdf) |
| Giám sát VTREF | TPS3808G30DBVR | Ngưỡng 2.79 V ±1.5 %, SENSE 0–6.5 V không phụ thuộc VDD (tr. 3, 5, 6) | C189211 / 11260 / 0.85 | [TI](https://www.ti.com/lit/ds/symlink/tps3808.pdf) |
| Giám sát 3V3 | TLV803EA29DBZR | 2.93 V, cực máng hở, trễ 200 ms | C1852114 / 2088 / 0.44 | [TI](https://www.ti.com/lit/ds/symlink/tlv803e.pdf), chung với TLV809E |
| Buffer NRST | SN74LVC1G07DCKR | Cực máng hở, không đảo, có Ioff | C19829628 / 2082 / 0.06 | [TI](https://www.ti.com/lit/ds/symlink/sn74lvc1g07.pdf) |
| CAN FD controller | MCP2518FDT-E/SL | 2.7–5.5 V, SPI tối đa 17 MHz (tr. 81) | C626758 / 6083 / 1.51 | [Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/External-CAN-FD-Controller-with-SPI-Interface-DS20006027B.pdf) |
| CAN transceiver | TCAN3413DR | 3.3 V, 8 Mbit/s, bus ±58 V, rò 5 µA khi mất nguồn (tr. 1, 7) | C22433320 / 1207 / 1.09 | [TI](https://www.ti.com/lit/ds/symlink/tcan3413.pdf) |
| ESD CAN | ESD2CANFD24DBZR | ±24 V, 2.5 pF (tối đa 4.2 pF, tr. 6) | C20345391 / 2409 / 0.18 | [TI, bản -Q1](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf) |
| ESD tín hiệu ×2 | TPD4E05U06DQAR | VRWM 5.5 V, khoảng 0.5 pF | C138714 / 93527 / 0.08 | [TI](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf) |
| ESD USB | USBLC6-2SC6 | USB 2.0 | C2687116 / 134639 / 0.05 | [ST](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) |
| MOSFET N cho OE# | BSS138 | VGS(th) 0.5–1.5 V | C7420339 / 508262 / 0.03 | [Diodes](https://www.diodes.com/assets/Datasheets/ds30144.pdf) |
| USB-C | TYPE-C-31-M-12 | Có footprint KiCad | C165948 / 193486 / 0.19 | `CHƯA XÁC MINH` |
| Thạch anh 40 MHz | X322540MPB4SI | 3225, ±10 ppm, 15 pF | C9010 / 80172 / 0.11 | `CHƯA XÁC MINH` |

Cầu chì: I²t 3.65 A²s đọc từ bảng bị lệch cột, cần đối chiếu lại bản gốc của Littelfuse.

MOSFET P: chỉ còn 12 con. Ứng viên thay thế CJT03P10 (SOT-223, C22396827, tồn 16610) `CHƯA XÁC MINH`. Cần chốt trước Cổng 2.

## 2. Controller CAN FD: hai phương án

| | MCP2518FD + TCAN3413 | MCP251863 |
|---|---|---|
| Nguồn | Chỉ 3.3 V | VDD 3.3 V **và VCC 5 V** cho transceiver (mục 1.3) |
| Số IC | 2 | 1 |
| Khớp yêu cầu transceiver 3.3 V | Có | Không |

Chọn phương án rời. Errata DS80000789F (đọc từ [bản sao](https://file.aichiplink.com/static/microchip/documents/2025-06-21/b75b0eb1d51973ef7f505165f6b64cd7.pdf), Microchip chặn tải) có hai điểm phần mềm phải theo: SCK ≤ 0.85 × FSYSCLK/2, và chỉ đọc bằng `READ_CRC`, thử lại khi sai CRC.

## 3. J1: ba đề xuất

Cần 16 tiếp điểm. Phía robot luôn là **cái**, để không hở chân có điện.

| | A. MIL-DTL-26482, 14-19 | B. M23, 16+3 | C. D-sub HD-26 kín nước |
|---|---|---|---|
| Phía robot (cái) | Amphenol PT02E-14-19S | Phoenix 1339341 (M23-19S1N12W500S) | EDAC 634-W26-662-012 |
| Phía máy (đực) | Amphenol PT06E-14-19P(SR) | Phoenix 1718399 (M23-19P1N8A8004S), `CHƯA XÁC MINH` cặp | EDAC 633-W26-662-012 |
| Khóa | Bayonet, 5 rãnh định vị | Ren hoặc ONECLICK, mã N | Hai vít 4-40, vỏ chữ D |
| Áp định mức | 600 V AC / 850 V DC (tr. 124) | 150 V (tr. 3) | Chỉ có áp thử 1000 V AC; áp làm việc `CHƯA XÁC MINH` |
| Dòng mỗi tiếp điểm | 7.5 A | 8 A tín hiệu, 10 A nguồn | 3 A, ghép song song cho nguồn |
| Số lần cắm | **≥ 500** | 100 | Datasheet không ghi |
| Kín nước | 48 giờ ở 6 feet nước (1.8 m) | IP66/IP68 | IP67 |
| Nhiệt độ | −55 đến 125 °C | −40 đến 105 °C | −25 đến 85 °C |
| Gắn vào board | Dây ngắn từ vỏ vào board | Dây ngắn | Hàn thẳng cạnh board |
| Giá phía robot | khoảng 25–46 USD | loại hàn tương tự 1619957: 61 USD | bản 15 chân: 23 USD |
| Giá phía máy | 24–27 GBP (RS, từ 10 cái) | chưa có | bản 15 chân: 22 USD |
| Nguồn | [Amphenol PT](https://mm.digikey.com/Volume0/opasdata/d220001/medias/docus/6375/Amphenol%20PT%20Series%20MIL-DTL-26482%20Series%20I.pdf) | [Phoenix](https://docs.rs-online.com/878e/A700000013606390.pdf) | [EDAC 633W/634W](https://atta.szlcsc.com/upload/public/pdf/source/20231218/4E5F5228B044F6D8052CDE75A5217A58.pdf) |

Giá lấy từ kết quả tìm kiếm của nhà phân phối, chưa mở trang đặt hàng.

Phương án C chưa chắc vừa cạnh 45 mm: loại kín nước tương tự của Amphenol (MDB-A26PE-860, chân thẳng) có mặt bích rộng 47.7 mm ([bản vẽ](https://nonprod.docs.rs-online.com/1b7a/0900766b80fae0a7.pdf)). Chưa có bản vẽ kích thước 26 chân của EDAC.

**Đề xuất A:** áp và số lần cắm đã xác minh, khóa nhanh, chịu rung. Đổi lại phải có dây từ vỏ vào board. Chọn C nếu ưu tiên hàn thẳng lên board, nhưng phải nới cạnh ngắn hoặc xác nhận được kích thước.

Cả ba đều không có tài liệu nào cho thấy chân GND tiếp xúc trước. Cắm nóng dựa vào khởi động mềm và ESD. Phoenix ghi rõ không cắm rút khi đang có tải.

## 4. Thư viện KiCad 10.0.7

- Có sẵn symbol: LM5164DDA, MCP2518FD, TPS2116DRL, AP63203WU, 74LVC1G07, TPS3808, TPD4E05U06, USBLC6-2, ESP32-S3-WROOM-1 (dùng với footprint -1U).
- Phải tự vẽ symbol: SN74CBTLV3245A, TCAN3413, và có thể ZXMP10A18G, TLV803E, ESD2CANFD24.
- Bảng đối chiếu chân datasheet ↔ symbol ↔ pad sẽ lập ở Giai đoạn 2, trước khi vẽ dây.
