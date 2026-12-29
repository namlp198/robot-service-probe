# Bring-up board A

Làm đúng thứ tự. Bước nào không đạt thì dừng, không sang bước sau. Ghi số đo vào bảng ở cuối. **Chưa bước nào được thử trên phần cứng.**

Cần: nguồn phòng lab 0–48 V có giới hạn dòng, đồng hồ, máy hiện sóng, **cáp STDC14 → MIPI10** (mục 5), một đoạn dây nối J1 chân 5 với chân 13, NUCLEO-H755ZI-Q, một nút CAN FD thứ hai (bộ chuyển USB–CAN FD hoặc board A thứ hai), tải điện tử hoặc điện trở công suất.

GND đo ở TP5 hoặc TP17. Test point ở mặt dưới, có in tên.

## 1. Kiểm khi chưa cấp điện

1. Nhìn chiều U1–U10, Q1–Q3, D2, D7–D9, C3. Gắn anten vào U1.
2. JP1 (`TX`) và JP2 (`OFF`) để hở. R31, R32 có lắp, L3 trống.
3. Đo điện trở xuống GND ở `VIN_F`, `+5V`, `+3V3`: không được ngắn mạch.
4. `CANH`–`CANL`: khoảng 121 Ω (hai cầu hàn đang đóng).
5. Chân 1 của J1 tới `VIN_F`: gần 0 Ω, tức F1 còn tốt.

## 2. Nguồn, chưa cắm target

### 2.1 USB-C

1. Cấp 5 V qua nguồn USB có giới hạn 0.5 A. `+5V` khoảng 5 V, `+3V3` 3.2–3.4 V.
2. `VIN_F` phải gần 0 V: USB không được đẩy ngược ra J1.
3. Nạp firmware: giữ `BOOT`, bấm `RESET`, nhả `BOOT`.

### 2.2 VIN từ nguồn lab, không cắm USB

Cấp vào J1: chân 1 là `VIN`, chân 9 là GND. Bắt đầu ở 12 V, giới hạn 0.3 A. Nguồn lab có tụ ngõ ra nên giới hạn dòng không chặn được xung đầu.

| VIN | Giới hạn dòng | Dòng vào tính được khi 5 V tải 1 A |
|---|---|---|
| 12 V | 0.3 A, rồi 0.8 A khi thử tải | 0.50 A |
| 9 V | 0.3 A, rồi 1.0 A | 0.68 A |
| 24 V | 0.2 A, rồi 0.5 A | 0.25 A |
| 48 V | 0.1 A, rồi 0.3 A | 0.13 A |

Ở mỗi mức điện áp:

1. `+5V` trong khoảng 4.85–5.15 V, `+3V3` 3.2–3.4 V.
2. Bật Wi-Fi, để 10 phút, đo nhiệt độ U2, L1, U3, Q1, Q2. Datasheet cho phép cao hơn, nhưng quá 85 °C thì dừng tìm nguyên nhân.
3. Đo gợn trên `+3V3` lúc phát Wi-Fi: không được tụt dưới 3.0 V. U7 kéo reset ở khoảng 2.93 V.
4. Tăng dần từ 0 V: buck bật khoảng 8.0 V, giảm lại thì tắt khoảng 7.5 V.

### 2.3 Cắm nóng và ngược cực

1. Cắm nóng ở 24 V, rồi 48 V, dây dài như dây thật. Đo `VIN_F` bằng máy hiện sóng: đỉnh phải dưới 90 V (giới hạn linh kiện 100 V).
2. Dòng nạp tính được: 0.19 A ở 24 V, 0.39 A ở 48 V.
3. Rút ra thì **chờ ít nhất 5 giây** rồi mới cắm lại. Mạch hạn dòng cần tới 2.6 giây để sẵn sàng ([calculations.md](calculations.md) mục 7). Đo thêm dòng khi cắm lại sau 1 giây và sau 5 giây.
4. Ngược cực: đảo dây ở 12 V, giới hạn 0.1 A. Dòng phải gần 0, `+5V` bằng 0.
5. Cắm cả VIN 24 V và USB. Rút từng nguồn: `+3V3` không được tụt làm ESP32 reset. Rút VIN rồi, `VIN_F` phải về 0 V.

## 3. Mạch cho phép bus switch

Vẫn chưa cắm target. Cấp `VTREF` bằng nguồn lab, giới hạn 20 mA. `BUS_EN` đo ở chân vuông của JP2.

| Điều kiện | `BUS_EN` |
|---|---|
| `+3V3` có, `VTREF` = 0 V | thấp |
| `VTREF` = 2.7 V | thấp |
| `VTREF` = 3.0 V, 3.3 V và 3.6 V | cao sau 180–420 ms |
| Giữ nút `RESET` | thấp |
| Gắn JP2 (`OFF`) | thấp |
| `VTREF` = 3.3 V, board A không có nguồn | dòng vào `VTREF` rất nhỏ, `+3V3` không bị nâng lên |

Giữ `RESET` rồi thả: `NRST` ở phía target không được có xung thấp.

## 4. CAN standby

Đo `CAN_STB` ở chân 8 của U10.

1. Giữ `RESET`: 3.3 V.
2. Sau khi firmware bật CAN: 0 V.
3. Gọi `esp_restart()`, gây panic, và làm treo vòng lặp chính. Mỗi lần `CAN_STB` phải về 3.3 V trước khi firmware khởi tạo lại CAN. Ba việc firmware phải làm: [review.md](review.md).

## 5. SWD với Nucleo, qua J2

Dùng J2, **không** cắm J1 vào robot hay nguồn nào. Board A lấy nguồn từ USB-C.

**Cáp:** J2 của board A là STDC14, 14 chân. CN5 của Nucleo là MIPI10, 10 chân (UM2408 bảng 4), nên phải dùng cáp chuyển STDC14 → MIPI10. Cáp này có trong bộ STLINK-V3SET, mã Samtec ASP-203799-02 ([UM2448 Rev 9](https://www.st.com/resource/en/user_manual/um2448-stlinkv3set-debuggerprogrammer-for-stm8-and-stm32-stmicroelectronics.pdf) mục 9). UM2448 ghi cùng mã này cho cả cáp 20 chân, nên **không đặt mua chỉ theo mã**: lấy cáp trong bộ STLINK-V3SET. Không dùng cáp STDC14 → STDC14.

Đo thông mạch cáp trước khi cắm:

| Tín hiệu | J2, đầu STDC14 | CN5, đầu MIPI10 |
|---|---|---|
| VTREF | 3 | 1 |
| SWDIO | 4 | 2 |
| GND | 5 | 3 |
| SWCLK | 6 | 4 |
| GND | 7 | 5 |
| SWO | 8 | 6 |
| GNDDetect | 11 | 9 |
| NRST | 12 | 10 |

J2 chân 13 và 14 (UART) không có đường qua cáp này.

1. **Đổi HSE sang X2 trước**, khi ST-LINK còn hoạt động: hàn thạch anh 25 MHz và hai tụ, đổi cầu hàn theo [requirements.md](requirements.md) mục 1.3. Nạp firmware dùng HSE và xác nhận target chạy bằng HSE.
2. Tắt nguồn. Gắn **JP1 của Nucleo** để ST-LINK vào reset. Đừng nhầm với JP1 trên board A.
3. Cấp nguồn Nucleo bằng VIN hoặc 5V_EXT, đặt JP2 của Nucleo tương ứng (UM2408). Đo 3V3 trên Nucleo: **phải còn khi JP1 đang gắn**. Nguồn USB của ST-LINK được dự đoán là mất.
4. Cắm đầu 14 chân vào J2, đầu 10 chân vào CN5, chân 1 đúng dấu trên hai board. `VTREF` 3.3 V, `BUS_EN` lên cao, Nucleo không bị reset.
5. Kết nối ở **1 MHz**. Đọc IDCODE, dừng và chạy **CM7**, đọc RAM. Sau đó làm lại với **CM4**.
6. Tăng dần tần số. Ghi mức cao nhất chạy ổn định rồi dùng thấp hơn một bậc.
7. **SWO:** in chuỗi đã biết trong 5 phút, không mất ký tự.
8. **Nạp lặp 50 lần**, mỗi lần nạp, đọc lại so sánh, reset và kiểm target có chạy. Yêu cầu 50/50.
9. **UART:** CN5 không có UART, nên thử vòng ngay trên board A. Giữ cáp SWD để có `VTREF`, nối J1 chân 5 với chân 13, gắn JP1 (`TX`) của board A. Gửi ở 115200 baud và nhận lại đúng chuỗi. Xong thì **tháo dây nối và JP1**.

Nếu target bị giữ ở reset, kiểm firmware Farpatch đã định nghĩa `CONFIG_RESET_PUSHPULL` chưa: `requirements.md` mục 1.5.

## 6. CAN FD

Nối board A với nút thứ hai, bus có đúng hai điện trở 120 Ω: đo `CANH`–`CANL` khoảng 60 Ω khi tắt nguồn. Không nối vào CAN motor.

1. SPI ở 16 MHz, không vượt 17 MHz. Đọc thanh ghi MCP2518FD, thạch anh báo sẵn sàng.
2. 500 kbit/s, khung classic 8 byte: 10 000 khung, bộ đếm lỗi bằng 0.
3. 500 kbit/s / 2 Mbit/s có BRS, **khung 64 byte**: 100 000 khung mỗi chiều, bộ đếm lỗi bằng 0. Bit timing: [calculations.md](calculations.md) mục 6.
4. Tắt bật nguồn 20 lần, mỗi lần thạch anh Y1 phải khởi động. Lặp lại khi board lạnh và nóng, vì biên khởi động tính được chỉ 1.5 lần. Không chạm đầu đo vào chân thạch anh.

## 7. Dây J1

Theo bảng trong [j1-harness.md](j1-harness.md), khi dây chưa cắm vào đâu:

1. Thông mạch từng dây, từ chữ trên đầu PT tới chân Micro-Fit.
2. `VIN` (D, chân 1) không chạm bất kỳ chân nào khác. C, E, R để trống.
3. Vỏ PT nối J5. Từ vỏ tới GND khoảng 1 MΩ.

## 8. Cắm vào robot

Chỉ làm khi mọi bước trên đạt và phía robot (board B) đã được kiểm riêng.

1. **Ngắt nguồn motor bằng phần cứng.** Kê robot để bánh hoặc khớp không gây nguy hiểm. Board A không phải thiết bị an toàn.
2. Rút USB và cáp J2.
3. Đo ở cổng robot trước khi cắm: `VIN` khoảng 24 V, đúng cực, còn điện khi nguồn motor đã ngắt.
4. Cắm J1. Robot không được reset. Kiểm `+3V3`, `VTREF`, Wi-Fi.
5. CAN FD trước, sau đó SWD ở 1 MHz. Dùng Wi-Fi, không cắm USB vì USB nối GND robot với laptop.
6. Nạp thử một lần, xác nhận robot khởi động lại đúng, rồi mới xét việc bật lại nguồn motor.

## 9. Bảng ghi

| Mục | Số đo | Đạt | Ngày, người đo |
|---|---|---|---|
| USB: `+5V` / `+3V3` | | | |
| 9 V: `+5V` / `+3V3` / dòng / nhiệt U2 | | | |
| 12 V: `+5V` / `+3V3` / dòng / nhiệt U2 | | | |
| 24 V: `+5V` / `+3V3` / dòng / nhiệt U2 | | | |
| 48 V: `+5V` / `+3V3` / dòng / nhiệt U2 | | | |
| Đỉnh `VIN_F` khi cắm nóng 24 V / 48 V | | | |
| `VTREF` lúc bus nối / lúc bus ngắt | | | |
| `CAN_STB` sau `esp_restart()` / panic / treo | | | |
| 3V3 của Nucleo khi gắn JP1 | | | |
| SWD: CM7 / CM4 / tần số cao nhất | | | |
| Nạp lặp | /50 | | |
| SWO / UART | | | |
| CAN FD 64 byte: số khung / số lỗi | | | |
| Y1 khởi động: thường / lạnh / nóng | | | |
