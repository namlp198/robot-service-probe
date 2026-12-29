# Tính toán

Số liệu do [`checks/calc.py`](../checks/calc.py) sinh ra, kết quả đầy đủ ở [`calc-output.txt`](calc-output.txt). Mục ghi "giả định" chưa có số datasheet hoặc phụ thuộc layout.

## 1. Buck 5 V, LM5164

RON = 31.6 kΩ cho 396 kHz, L = 33 µH.

| VIN | Dòng vào ở 1 A | tON | Dòng đỉnh | Tổn hao IC | Tăng nhiệt IC |
|---|---|---|---|---|---|
| 9 V | 0.68 A | 1404 ns | 1.09 A | 0.90 W | 39 °C |
| 12 V | 0.50 A | 1053 ns | 1.11 A | 0.85 W | 37 °C |
| 24 V | 0.25 A | 527 ns | 1.15 A | 0.83 W | 36 °C |
| 48 V | 0.13 A | 263 ns | 1.17 A | 0.97 W | 42 °C |
| 60 V | 0.10 A | 211 ns | 1.18 A | 1.06 W | 46 °C |

- tON nhỏ nhất cho phép là 50 ns, còn dư hơn 4 lần.
- Giới hạn dòng nhỏ nhất của IC là 1.25 A, nên 1 A liên tục đạt nhưng dư ít. Tải thật ước tính 0.4–0.75 A.
- Tăng nhiệt dùng RθJA 43.4 °C/W của board chuẩn. Trong vỏ kín sẽ cao hơn.
- Giả định: Rds(on) nóng ×1.5, thời gian chuyển mạch 20 ns.
- UVLO: 432 kΩ / 100 kΩ, bật ở 7.98 V, tắt ở 7.45 V.

## 2. Đường 3.3 V

Tải đỉnh ước tính 565 mA (ESP32-S3 phát Wi-Fi 355 mA). AP63203 cấp 2 A. Khi 3V3 cấp đủ 1 A thì đường 5 V chịu 0.75 A.

Cổng USB chỉ bảo đảm 500 mA ở 5 V khi máy tính không cho phép dòng lớn hơn. Tải đỉnh quy về USB khoảng 0.42 A, vừa đủ.

## 3. Kẹp áp VIN, SMCJ60CA

- Không dẫn ở 60 V: VBR nhỏ nhất 66.7 V ở 25 °C, khoảng 62.4 V ở −40 °C.
- Kẹp 96.8 V ở 15.5 A, thấp hơn 100 V của LM5164, MOSFET và tụ. **Chỉ dư 3.2 V.**
- Ở 70 °C, đạt 90 V khi xung 8.7 A và 100 V khi xung 15.4 A. Giả định hệ số nhiệt 0.1 %/K.
- Muốn dư nhiều hơn phải hạ yêu cầu 60 V. Với đường 24 V của converter, mức này đủ.

## 4. Dòng cắm nóng

Tụ vào hiệu dụng khoảng 14 µF, năng lượng 16 mJ ở 48 V. Không có khởi động mềm, I²t tối đa 0.074 A²s, cầu chì chịu 3.65 A²s nên không đứt. Khởi động mềm vẫn cần để bảo vệ tiếp điểm: giới hạn 0.5 A, mất 1.3 ms ở 48 V. Kiểm MOSFET ở mục 7.

## 5. Bảng cho phép bus switch

| 3V3 | VTREF | Cơ chế | Kết quả |
|---|---|---|---|
| tắt | bất kỳ | CBTLV có Ioff khi VCC = 0; rò tối đa 40 µA | ngắt |
| đang lên hoặc xuống, dưới 2.93 V | bất kỳ | TLV803E kéo EN và MR xuống, RESET của TPS3808 thấp, BSS138 tắt, OE# lên cao | ngắt |
| có | dưới 2.748 V | Dưới ngưỡng thấp nhất của TPS3808G30 | ngắt |
| có | 2.748–2.916 V | Vùng dung sai và trễ | không xác định, nằm ngoài yêu cầu |
| có | 3.0–3.6 V | Trên ngưỡng lên lớn nhất 2.916 V | nối sau 180–420 ms |

TPS3808 bảo đảm RESET thấp từ VDD = 0.8 V với dòng 15 µA, nên pull-up của RESET phải từ 100 kΩ trở lên. Dưới 0.8 V, bus switch chưa đủ nguồn để dẫn (VCC tối thiểu 2.3 V). Jumper ép ngắt nối RESET xuống GND.

## 6. CAN FD

| | FDCAN2 (50 MHz) | MCP2518FD (40 MHz) |
|---|---|---|
| Nominal 500 kbit/s | 1 / 79 / 20 | 1 / 63 / 16 |
| Data 2 Mbit/s | 1 / 19 / 5 | 1 / 15 / 4 |
| Điểm lấy mẫu | 80 % / 80 % | 80 % / 80 % |
| TDCO | 20 | 16 |

Các số là prescaler / Seg1 / Seg2, SJW bằng Seg2.

- Sai số clock cho phép ±0.78 %. HSI ±1.47 % (datasheet STM32H755 bảng 46, tr. 137) nên không đạt. Thạch anh khoảng 0.005 %.
- Trễ vòng transceiver tối đa 180 ns, điểm mẫu data ở 400 ns. Vẫn bật TDC.
- **SPI tối đa 17 MHz**, dùng 16 MHz (80 MHz / 5).
- FDCAN1 dùng 37 word Message RAM trên SFF, 9 word trên MFF. FDCAN2 đặt `MessageRAMOffset` từ 37 trở lên; đề xuất 128 để chừa chỗ.

## 7. Khởi động mềm (Q2 = IRFR5410)

C1 1 µF giữa cổng và nguồn, C2 22 nF giữa cổng và máng, R1 100 kΩ, zener D2 12 V.

| VIN | Dòng nạp đỉnh | Công suất đỉnh | Thời gian |
|---|---|---|---|
| 24 V | 0.19 A | 4 W | 2.5 ms |
| 48 V | 0.39 A | 16 W | 2.4 ms |
| 60 V | 0.50 A | 26 W | 2.3 ms |

- Vùng an toàn (SOA) đọc từ đồ thị: khoảng 2 A ở 48 V trong 10 ms, tức 96 W. Dùng tới 26 W. Đồ thị cho vỏ ở 25 °C.
- Cắm nóng 60 V chỉ đẩy VGS lên 1.29 V, dưới ngưỡng nhỏ nhất 2 V, nên Q2 không bật nhầm.
- **Cắm lại phải chờ 5 giây.** Khi rút, `VIN_P` giữ cổng Q2 mở và chỉ xả qua R1, R2, R3. Trường hợp xấu nhất: sau 2 giây VGS còn 2.8 V, xuống dưới 2 V sau 2.6 giây, sau 5 giây còn 0.6 V. Cắm lại sớm hơn thì không có hạn dòng; cầu chì không đứt (mục 4), nhưng tiếp điểm mòn và nguồn 24 V có thể sụt.

## 8. Cắm nóng USB

Không có R10, VBUS có thể vọt tới 7.8 V với dây 1 µH, vượt giới hạn 6 V của TPS2116. Có R10 (1 Ω) nối tiếp C16: 5.29 V. Giả định: C16 còn 6 µF ở 5 V, trở nguồn và dây 0.15 Ω.

## 9. Hồi tiếp LM5164

- Ngõ ra 4.85–5.15 V với điện trở 1 %.
- Gợn ở chân FB 17 mV (9 V), 30 mV (24 V), 34 mV (48 V); cần từ 12 mV.

## 10. Thạch anh 40 MHz

**Dư ít.** Trường hợp xấu nhất gm chỉ gấp 1.5 lần mức cần; điển hình khoảng 3.8 lần (giả định ESR 20 Ω). Thông lệ là 5 lần. Phải đo khởi động ở nhiệt độ thấp và cao trên board đầu tiên; R27 (0 Ω) để chỉnh.
