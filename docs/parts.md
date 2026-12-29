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
| TVS VIN | SMCJ60CA | VRWM 60 V, VBR 66.7–73.7 V, kẹp 96.8 V ở 15.5 A. Hàng thật của mã LCSC này là BORN, xem mục 1.1 | C511910 / 7037 / 0.20 | [Bourns](https://www.bourns.com/docs/Product-Datasheets/SMCJ.pdf) |
| MOSFET P ×2 (Q1, Q2) | IRFR5410TRPBF | −100 V, VGS ±20 V, 205 mΩ ở −10 V, DPAK. Thay ZXMP10A18GTA, xem mục 5 | C3018 | [Infineon](https://www.infineon.com/dgdl/irfr5410pbf.pdf?fileId=5546d462533600a40153563296ee20e8) |
| Bus switch | SN74CBTLV3245APWR | Ioff khi VCC = 0; Ron tối đa 7 Ω ở VI = 0 và 15 Ω ở VI = 2.4 V, VCC = 3 V (tr. 7) | C7156 / 1815 / 0.64 | [TI](https://www.ti.com/lit/ds/symlink/sn74cbtlv3245a.pdf) |
| Giám sát VTREF | TPS3808G30DBVR | Ngưỡng 2.79 V ±1.5 %, SENSE 0–6.5 V không phụ thuộc VDD (tr. 3, 5, 6) | C189211 / 11260 / 0.85 | [TI](https://www.ti.com/lit/ds/symlink/tps3808.pdf) |
| Giám sát 3V3 | TLV803EA29DBZR | 2.93 V, cực máng hở, trễ 200 ms | C1852114 / 2088 / 0.44 | [TI](https://www.ti.com/lit/ds/symlink/tlv803e.pdf), chung với TLV809E |
| Buffer NRST | SN74LVC1G07DCKR | Cực máng hở, không đảo, có Ioff. Hàng thật là TECH PUBLIC, xem mục 1.1 | C19829628 / 2082 / 0.06 | [TI](https://www.ti.com/lit/ds/symlink/sn74lvc1g07.pdf) |
| CAN FD controller | MCP2518FDT-E/SL | 2.7–5.5 V, SPI tối đa 17 MHz (tr. 81) | C626758 / 6083 / 1.51 | [Microchip](https://ww1.microchip.com/downloads/en/DeviceDoc/External-CAN-FD-Controller-with-SPI-Interface-DS20006027B.pdf) |
| CAN transceiver | TCAN3413DR | 3.3 V, 8 Mbit/s, bus ±58 V, rò 5 µA khi mất nguồn (tr. 1, 7) | C22433320 / 1207 / 1.09 | [TI](https://www.ti.com/lit/ds/symlink/tcan3413.pdf) |
| ESD CAN | ESD2CANFD24DBZR | ±24 V, 2.5 pF (tối đa 4.2 pF, tr. 6) | C20345391 / 2409 / 0.18 | [TI, bản -Q1](https://www.ti.com/lit/ds/symlink/esd2can24-q1.pdf) |
| ESD tín hiệu ×2 | TPD4E05U06DQAR | VRWM 5.5 V, khoảng 0.5 pF | C138714 / 93527 / 0.08 | [TI](https://www.ti.com/lit/ds/symlink/tpd4e05u06.pdf) |
| ESD USB | USBLC6-2SC6 | USB 2.0. Hàng thật là UMW, xem mục 1.1 | C2687116 / 134639 / 0.05 | [ST](https://www.st.com/resource/en/datasheet/usblc6-2.pdf) |
| MOSFET N cho OE# | BSS138 (hãng R+O) | VGS(th) 0.8–1.6 V | C7420339 / 508262 / 0.03 | [R+O](https://www.lcsc.com/datasheet/C7420339.pdf) |
| USB-C | TYPE-C-31-M-12 (HRO) | Có footprint KiCad; bảng chân đã đối chiếu | C165948 / 193486 / 0.19 | [LCSC](https://www.lcsc.com/datasheet/C165948.pdf) |
| Thạch anh 40 MHz | X322540MMB4SI (YXC) | 3225, 10 pF, ESR ≤ 40 Ω. Thay loại 15 pF, xem mục 5 | C5210647 | [LCSC](https://www.lcsc.com/datasheet/C5210647.pdf) |
| Cuộn chống nhiễu CAN (không lắp) | ACT45B-510-2P-TL003 | Hai cuộn 1–4, 2–3 | C76584 | [TDK](https://product.tdk.com/system/files/dam/doc/product/emc/emc/cmf_cmc/catalog/cmf_automotive_signal_act45b_en.pdf) |
| Cuộn cảm 3.3 V | SWPA4030S3R9MT (Sunlord) | 3.9 µH, Isat 3.0 A, Irms 2.1 A, DCR ≤ 74 mΩ | C96899 | [Sunlord, bản 2016 trên diễn đàn TI](https://e2e.ti.com/cfs-file/__key/communityserver-discussions-components-files/196/Inductor.pdf) tr. 8, 19; pad khớp |
| Zener cổng | BZT52C12 (GOODWORK) | 12 V, giới hạn VGS | C2932744 | [LCSC](https://www.lcsc.com/datasheet/C2932744.pdf) |
| Tụ hóa VIN | RVT2A100M0607 (ROQANG) | 10 µF, 100 V | C72482 | [LCSC](https://www.lcsc.com/datasheet/C72482.pdf) |
| J1 trên board | Molex 43045-1600 | Micro-Fit 2×8, dây ra vỏ: [j1-harness.md](j1-harness.md) | C277731 | Bản vẽ SD-43045-001, đã đối chiếu footprint |
| J2 STDC14 | Samtec FTSH-107-01-L-DV-K | 1.27 mm, 2×7 | C5307809 | [Samtec](https://suddendocs.samtec.com/catalog_english/ftsh_smt.pdf); pad theo [bản vẽ footprint](https://suddendocs.samtec.com/prints/ftsh-1xx-xx-xxx-dv-xxx-footprint.pdf) rev H |
| Nút bấm | TS-1187A-B-A-B (XKB) | Pad 1-1 và 2-2 đã đối chiếu | C318884 | [LCSC](https://www.lcsc.com/datasheet/C318884.pdf) |

Cầu chì: I²t 3.65 A²s đọc từ bảng bị lệch cột, cần đối chiếu lại bản gốc của Littelfuse.

Mã của mọi điện trở, tụ, LED và header nằm trong trường `MPN` của schematic. Điện trở 1 %; tụ nhỏ X7R, X5R hoặc C0G. Các mã R và C chung này lấy từ dữ liệu nhà phân phối, chưa mở từng datasheet.

### 1.1 Mã LCSC không phải hàng của hãng ghi trong BOM

Đối chiếu tên hãng trên LCSC cho mọi dòng BOM, ngày 2026-12-29. L2 (C96899) không tra được. Ba mã khác hãng; `bom.csv` và schematic **chưa sửa**:

| Ref | BOM ghi | Hàng thật | Datasheet đã đọc | So với bản gốc |
|---|---|---|---|---|
| D1 | Bourns | BORN | [C511910](https://datasheet.lcsc.com/datasheet/pdf/2fbf12c65b5205f8a570dec2e320393c.pdf?productCode=C511910) tr. 3 | VBR 66.7–73.7 V, kẹp 96.8 V ở 15.5 A: giống |
| D3 | STMicroelectronics | UMW | [C2687116](https://datasheet.lcsc.com/datasheet/pdf/cb339b3dae40ca0f3986b4e9f6690755.pdf?productCode=C2687116) tr. 1, 3 | Thứ tự chân giống; 5 V, tối đa 1 pF |
| U8 | Texas Instruments | TECH PUBLIC | [C19829628](https://datasheet.lcsc.com/datasheet/pdf/6c39ccd5d46e4d1652f05f4c084d954e.pdf?productCode=C19829628) tr. 1–3 | Thứ tự chân giống; cực máng hở, chịu 5.5 V khi mất nguồn, rò tối đa 10 µA |

Mạch vẫn đúng với cả ba. Chưa thử độ bền xung và ESD của các hãng này.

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

**Đã duyệt A ở Cổng 1.** Lý do: áp và số lần cắm đã xác minh, khóa nhanh, chịu rung. Đổi lại phải có dây từ vỏ vào board. Chọn C nếu ưu tiên hàn thẳng lên board, nhưng phải nới cạnh ngắn hoặc xác nhận được kích thước.

Cả ba đều không có tài liệu nào cho thấy chân GND tiếp xúc trước. Cắm nóng dựa vào khởi động mềm và ESD. Phoenix ghi rõ không cắm rút khi đang có tải.

## 4. Thư viện KiCad 10.0.7

- Có sẵn symbol: LM5164DDA, MCP2518FD, TPS2116DRL, AP63203WU, 74LVC1G07, TPS3808, TPD4E05U06, USBLC6-2, ESP32-S3-WROOM-1 (dùng với footprint -1U).
- Tự vẽ trong `lib/service_probe.kicad_sym`: SN74CBTLV3245A, TCAN3413, TLV803E, ESD2CANFD24, ACT45B, IRFR5410, MCP2518FD (vỏ SOIC), J1. Footprint tự vẽ: ACT45B.
- Bảng đối chiếu chân datasheet ↔ symbol ↔ pad: [pin-crosscheck.md](pin-crosscheck.md).

## 5. Thay đổi so với Cổng 1

| Linh kiện | Ở Cổng 1 | Bây giờ | Lý do |
|---|---|---|---|
| Q1, Q2 | ZXMP10A18GTA | IRFR5410TRPBF | Datasheet cũ ghi "not recommended for new design", chỉ còn 12 con |
| Y1 | X322540MPB4SI, 15 pF | X322540MMB4SI, 10 pF | Loại 15 pF cần gm khoảng 3.3 mA/V, MCP2518FD chỉ bảo đảm 2.04 mA/V |
| Q3 | Datasheet Diodes | Datasheet R+O | C7420339 là hàng R+O, không phải Diodes |
| R5 | 0402 (thêm sau Cổng 2) | 0603 | Chịu tới khoảng 55 V khi VIN = 60 V; 0402 chỉ định mức 50 V |
| J5, R44, C41 | Chưa có | Pad hàn dây, 1 MΩ, CC1206KKX7RCBB472 (C107198) | Nối vỏ PT với GND, duyệt ở Cổng 2 |
