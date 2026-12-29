# Yêu cầu và các điểm mâu thuẫn

Nguồn: đề bài `esp32-swd-probe-kicad-prompt.md`. File này không chép lại đề bài, chỉ ghi phần đã kiểm chứng, phần sai lệch và phần cần quyết định. Trạng thái: chờ Cổng 1.

## 1. Mâu thuẫn, cần quyết định

### 1.1 PD14 và PD15 đã được robot dùng (nghiêm trọng)

`.ioc` và code hiện tại của `robot_s_rtos` (4df0095) và `robot_att` (8e517ef) dùng PD14 làm `OUTPUT_LIGHT`, PD15 làm `OUTPUT_SIREN`, cả hai là ngõ ra push-pull (`CM7/App/Bsp/bsp_board.c`).

Nếu giữ bảng chân trong đề bài: PLUG_DET nối PD15 xuống GND khi cắm máy, nên bật còi sẽ ngắn mạch ngõ ra STM32. CAN_STB sẽ đổi mức theo đèn.

Đề xuất chân thay thế, không xuất hiện trong `.ioc` và code của cả hai robot:

| Tín hiệu | Đề bài | Đề xuất | Trên Nucleo |
|---|---|---|---|
| FDCAN2_RX | PB12 | PB12 (giữ) | CN7-7 hoặc CN12-16 |
| FDCAN2_TX | PB6 | PB6 (giữ) | CN12-17 |
| CAN_STB | PD14 | **PC6** | CN7-1 |
| PLUG_DET | PD15 | **PB15** | CN7-3 |

CN7-1, 3, 7 nằm cùng một hàng, GND ở CN7-8. Đội robot cần xác nhận PC6 và PB15 không được nối dây ngoài mà firmware chưa khai báo.

### 1.2 Bảng "chân phải dời" đã lỗi thời

| Mục trong đề bài | Hiện trạng | Kết luận |
|---|---|---|
| I2C1 PB6/PB7 sang I2C4 PF14/PF15 | Không còn I2C nào trong `.ioc` và code. PF15 đang là chân hướng của trục "col" trên SFF01 | Không dời. Không dùng PF15 |
| USART2 sang PD5/PD6 | TX đã ở PD5. RX vẫn ở PA3, không đụng RMII | Không cần dời |
| OUT_VALVE_MONITOR2 PG11 sang PE10 | Không còn tín hiệu này. PG11 đã là RMII_TX_EN | Không cần dời |
| I2C2 PB10/PB11 giữ nguyên | Không còn dùng | Bỏ khỏi bảng |

Lưu ý: chân RMII được cấu hình trong `bsp_eth.c`, không có trong `.ioc`. Chỉ nhìn `.ioc` sẽ tưởng các chân này trống.

### 1.3 Thạch anh X2 không có sẵn trên Nucleo

Schematic MB1363 D-01, biến thể H755ZIQ, trang 3: X2, C74, C76 đều `DNF`, ghi "OPTIONAL : not fitted by default". Phải **hàn thêm** thạch anh 25 MHz và hai tụ, không chỉ đổi cầu hàn. UM2408 (mục "OSC clock supply"): SB71, SB90, SB72 OFF; SB3, SB4 ON; tụ 5.1 pF (schematic ghi 5.6 pF).

### 1.4 Gắn JP1 thì Nucleo mất nguồn từ USB ST-LINK

JP1 giữ ST-LINK ở reset, GPIO của nó ở trở kháng cao (UM2408 tr. 17). Công tắc nguồn U2 do ST-LINK bật qua `T_PWR_EN`, chân này có R7 10 kΩ kéo xuống (MB1363 trang 9). Suy ra 5V_USB_STLK tắt. Khi gắn JP1 phải cấp nguồn qua VIN hoặc 5V_EXT và đặt JP2 tương ứng. Đây là suy luận từ schematic, sẽ đo lại lúc bring-up.

### 1.5 `CONFIG_RESET_PUSHPULL` không bật được từ menuconfig

`main/platform.c` của Farpatch (nhánh main) kiểm tra macro này, nhưng không file Kconfig hay sdkconfig nào trong repo khai báo nó. Nếu không định nghĩa, code không đặt mức cho chân NRST; mức mặc định của ngõ ra là thấp, và qua buffer không đảo thì **robot bị giữ ở reset**. Firmware phải thêm khai báo Kconfig hoặc cờ biên dịch. Phần cứng không đổi.

### 1.6 Connector 17W2 không vừa board A

17W2 đúng số tiếp điểm, nhưng mặt bích rộng 53.09 mm (bản vẽ CONEC 3017W2SAU99G20X), cạnh ngắn của board là 45 mm. Xem `parts.md` mục J1.

## 2. Kiểm chứng các giả định khác

| Giả định | Kết quả | Bằng chứng |
|---|---|---|
| PB12 và PB6 là FDCAN2 (AF9) | Đúng | Datasheet STM32H755 bảng AF port B |
| ROM bootloader chỉ dùng FDCAN1 ở PH13/PH14 | Đúng | AN2606 Rev 71, bảng 145, tr. 346 |
| LQFP144 không có PH13/PH14 | Đúng, chỉ có PH0 và PH1 | Datasheet hình 6, tr. 54 |
| CN5: 12 = NRST, 13 = VCP_RX vào target, 14 = VCP_TX ra | Đúng | UM2408 bảng 4; MB1363 trang 9 |
| Chân 13/14 nối PD9/PD8 | Đúng, qua SB17/SB16 | MB1363 D-01 trang 3 |
| CN5 chân 11 | Phía Nucleo đã nối GND qua 100 Ω | MB1363 trang 9 |
| SB cho PB6 | Mặc định SB12, SB64 đã hở; chỉ cần gỡ **SB11**. SB96 thuộc PB7, không bắt buộc | MB1363 D-01 trang 3 |
| FDCAN clock 50 MHz, motor 1 Mbit/s classic | Đúng, nguồn là HSI | `robot_s_rtos_H7.ioc`, `main.c` |
| Bit timing 500 kbit/s và 2 Mbit/s, mẫu 80 % | Đúng | `calculations.md` mục 6 |
| HSI không đủ chính xác cho CAN FD | Đúng: ±1.47 % so với giới hạn ±0.78 % | `calculations.md` mục 6 |
| FDCAN1 và FDCAN2 chung Message RAM 2560 word | Đúng. FDCAN1 đang dùng 37 word | RM0399 mục 59.4.3, tr. 2626 |
| GPIO11/12/9/13/10/14 cho wireless-esp8266-dap | Đúng | `DAP_config.h`, nhánh ESP32-S3 |
| N16R2 chịu 85 °C, bản R8 chỉ 65 °C | Đúng | Datasheet WROOM-1 v1.8, tr. 3 |

## 3. Quyết định thiết kế đề xuất

- **Cho phép bus switch:** TPS3808G30 đo VTREF, TLV803EA29 đo 3V3 và kéo EN của ESP32. MR của TPS3808 nối EN, nên khi 3V3 thấp hoặc ESP32 bị reset thì SWD, NRST và UART đều ngắt. Nối lại sau 180–420 ms, dài hơn xung thấp 60 µs trên GPIO lúc cấp nguồn.
- **8 kênh bus switch:** SWDIO, SWCLK, SWO, NRST, UART_TX, UART_RX, BOOT0, một kênh dự phòng.
- **CAN standby khi khởi động:** sau POR, GPIO0/XSTBY của MCP2518FD là ngõ vào; STB của TCAN3413 có pull-up nội. Thêm 10 kΩ kéo lên. Không cần firmware.
- **Chống ngược cực không phá hủy:** TVS hai chiều và MOSFET kênh P. TVS một chiều sẽ dẫn thuận và làm đứt cầu chì khi cắm ngược.
- **Khởi động mềm:** MOSFET kênh P thứ hai, giới hạn dòng nạp khoảng 0.5 A khi cắm nóng.
- **Chân trống trên J1** đặt quanh VIN, để pin cong hoặc nước không đưa 24–48 V vào tín hiệu 3.3 V.

- **J1 gắn trên vỏ:** nếu chọn phương án A hoặc B, board có header hàn dây ở cạnh ngắn thay cho connector.

## 4. Ngoài phạm vi nhưng ảnh hưởng tới lịch

- Farpatch và wireless-esp8266-dap không có phần CAN FD, ARM_BTN, đọc lỗi. Chế độ chẩn đoán và nạp qua CAN cần firmware ESP32 viết thêm.
- Nút ARM chỉ khóa bằng firmware. Bus switch vẫn nối SWD và NRST ngay khi VTREF hợp lệ.
