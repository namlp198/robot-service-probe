# Yêu cầu và các điểm mâu thuẫn

Nguồn: đề bài `esp32-swd-probe-kicad-prompt.md`. File này không chép lại đề bài, chỉ ghi phần đã kiểm chứng, phần sai lệch và phần cần quyết định. Cổng 1 đã duyệt: J1 phương án A, CAN_STB = PC7, PLUG_DET = PB15.

## 1. Mâu thuẫn, cần quyết định

### 1.1 PD14 và PD15 đã được robot SFF và ATT dùng (nghiêm trọng)

| Robot | Nguồn đã đọc | PD14 / PD15 |
|---|---|---|
| SFF-01, SFF-02 | `robot_s_rtos` (4df0095): `.ioc`, `bsp_board.c`, `bsp_eth.c`, `build_profile.h` | Đèn / còi, ngõ ra push-pull |
| ATT | `robot_att` (8e517ef) | Đèn / còi, ngõ ra push-pull |
| MFF | `robot_stm_base`, `develop_mff` (79bed3c), legacy, sẽ chuyển sang FreeRTOS | Trống |

PLUG_DET nối PD15 xuống GND khi cắm máy, nên trên SFF và ATT, bật còi sẽ ngắn mạch ngõ ra STM32. CAN_STB sẽ đổi mức theo đèn. Bảng chân trong đề bài chỉ đúng cho MFF.

Board B dùng chung cho mọi robot, nên đề xuất một bộ chân chung:

| Tín hiệu | Đề bài | Đề xuất | Trên Nucleo |
|---|---|---|---|
| FDCAN2_RX | PB12 | PB12 (giữ) | CN7-7 hoặc CN12-16 |
| FDCAN2_TX | PB6 | PB6 (giữ), sau khi MFF dời I2C1 | CN12-17 |
| CAN_STB | PD14 | **PC7** | CN7-11 |
| PLUG_DET | PD15 | **PB15** | CN7-3 |

PB12, PB15 và PC7 không xuất hiện trong `.ioc` của cả ba repo, kể cả mọi nhánh của `robot_stm_base`, cũng không nối vào mạch nào trên Nucleo ngoài header. Không chọn PC6: nhánh cũ (`main`, `release_mff`, 0fedac9) dùng nó làm `TIM8_EMERGENCY`, robot thật có thể còn dây.

Bốn chân này giống nhau ở mọi profile, nên cấu hình trong phần `.ioc` chung, không đặt trong `#if ROBOT_MODEL`.

### 1.2 Bảng "chân phải dời" chỉ áp dụng cho MFF

Đối chiếu với `develop_mff`:

| Tín hiệu MFF | Cũ | Mới | Kết quả kiểm |
|---|---|---|---|
| I2C1 SCL / SDA | PB6 / PB7 | I2C4: PF14 (CN9-19) / PF15 (CN9-21), AF4 | Đúng. Đang nối RTC DS3231 (`log_sd.c`), phải dời cả dây |
| USART2 TX / RX | PA2 / PA3 | PD5 (CN9-6) / PD6 (CN9-4), AF7 | Đúng. Chỉ PA2 đụng RMII, dời PA3 để hai dây đi cùng nhau |
| OUT_VALVE_MONITOR2 | PG11 | PE10 (CN10-24) | Đúng |

- Các chân đích đều trống trên `develop_mff` và `develop_mff_fan_feature` (nhánh quạt dùng thêm PE2, PE3, PE5).
- Trong 9 chân RMII, MFF chỉ đụng PA2 và PG11. Sau khi dời, không còn xung đột.
- Giữ nguyên: I2C2 IMU (PB10/PB11), FDCAN1 (PB8/PB9), UART4 (PD0/PD1), USART3 LoRa (PD8/PD9).
- Khi chuyển MFF: `MX_FDCAN1_Init` đặt bộ lọc extended nhưng `ExtFiltersNbr = 0`, nên bộ lọc ghi đè lên vùng Rx FIFO0. Nên sửa trước khi thêm FDCAN2 vào cùng Message RAM.
- SFF không phải dời chân nào: USART2_TX đã ở PD5, RX vẫn ở PA3.

**Chân khác nhau theo profile.** `.ioc` của SFF chỉ chứa phần chung; chân riêng của SFF-01 nằm trong `bsp_board.c`, chân RMII nằm trong `bsp_eth.c`. Không được chỉ nhìn `.ioc` để kết luận một chân còn trống. Nếu MFF sau này dùng chung repo theo profile, các chân sau có chức năng khác nhau và phải đặt theo profile:

| Chân | SFF-01 | MFF |
|---|---|---|
| PF15 | Hướng trục "col" | I2C4_SDA (sau khi dời) |
| PE0 | Hướng trục lên/xuống | UART8_RX |
| PG10 | Công tắc hành trình phải (vào) | OUT_VALVE_MONITOR1 (ra) |
| PC0 | ADC propane | SPI3 chip select |
| PC10 | Tắt driver motor | SPI3_SCK |

PC10 đáng chú ý nhất: nạp nhầm firmware MFF vào SFF sẽ đưa xung SPI vào chân cho phép driver motor. Bootloader phải kiểm mã phần cứng trước khi chạy ứng dụng.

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
| CN5: 12 = NRST, 13 = VCP_RX vào target, 14 = VCP_TX ra | Đúng theo số chân STDC14 | UM2408 bảng 4; MB1363 trang 9 |
| CN5 nhận cáp STDC14 14 chân | **Sai.** CN5 là MIPI10, 10 chân: cần cáp STDC14 → MIPI10, và UART 13, 14 không qua được | UM2408 bảng 4; UM2448 mục 9; MB1363 trang 9 |
| Chân 13/14 nối PD9/PD8 | Đúng, qua SB17/SB16 | MB1363 D-01 trang 3 |
| CN5 chân 11 | Phía Nucleo đã nối GND qua 100 Ω | MB1363 trang 9 |
| SB cho PB6 | Mặc định SB12, SB64 đã hở; chỉ cần gỡ **SB11**. SB96 thuộc PB7, không bắt buộc | MB1363 D-01 trang 3 |
| FDCAN clock 50 MHz, bus motor chạy classic | Đúng trên cả SFF và MFF, nguồn là HSI. SFF-01 1 Mbit/s; SFF-02 và MFF 250 kbit/s | `.ioc`, `main.c`, `bsp_board_can_configure()` |
| Bit timing 500 kbit/s và 2 Mbit/s, mẫu 80 % | Đúng | `calculations.md` mục 6 |
| HSI không đủ chính xác cho CAN FD | Đúng: ±1.47 % so với giới hạn ±0.78 % | `calculations.md` mục 6 |
| FDCAN1 và FDCAN2 chung Message RAM 2560 word | Đúng. FDCAN1 đang dùng 37 word trên SFF, 9 word trên MFF | RM0399 mục 59.4.3, tr. 2626 |
| GPIO11/12/9/13/10/14 cho wireless-esp8266-dap | Đúng | `DAP_config.h`, nhánh ESP32-S3 |
| N16R2 chịu 85 °C, bản R8 chỉ 65 °C | Đúng | Datasheet WROOM-1 v1.8, tr. 3 |

## 3. Quyết định thiết kế đề xuất

- **Cho phép bus switch:** TPS3808G30 đo VTREF, TLV803EA29 đo 3V3 và kéo EN của ESP32. MR của TPS3808 nối EN, nên khi 3V3 thấp hoặc ESP32 bị reset thì SWD, NRST và UART đều ngắt. Nối lại sau 180–420 ms, dài hơn xung thấp 60 µs trên GPIO lúc cấp nguồn.
- **8 kênh bus switch:** SWDIO, SWCLK, SWO, NRST, UART_TX, UART_RX, BOOT0, một kênh dự phòng.
- **CAN standby khi khởi động:** IO38 của ESP32 điều khiển STB của TCAN3413, R29 10 kΩ kéo lên. IO38 không có trong bảng chân của đề bài. Không dùng XSTBY của MCP2518FD vì chân này giữ nguyên mức khi ESP32 reset. Firmware vẫn phải làm thêm vài việc: [review.md](review.md).
- **Chống ngược cực không phá hủy:** TVS hai chiều và MOSFET kênh P. TVS một chiều sẽ dẫn thuận và làm đứt cầu chì khi cắm ngược.
- **Khởi động mềm:** MOSFET kênh P thứ hai, giới hạn dòng nạp khoảng 0.5 A khi cắm nóng.
- **Chân trống trên J1** đặt quanh VIN, để pin cong hoặc nước không đưa 24–48 V vào tín hiệu 3.3 V.

- **J1 gắn trên vỏ:** nếu chọn phương án A hoặc B, board có header hàn dây ở cạnh ngắn thay cho connector.

## 4. Ngoài phạm vi nhưng ảnh hưởng tới lịch

- Farpatch và wireless-esp8266-dap không có phần CAN FD, ARM_BTN, đọc lỗi. Chế độ chẩn đoán và nạp qua CAN cần firmware ESP32 viết thêm.
- Nút ARM chỉ khóa bằng firmware. Bus switch vẫn nối SWD và NRST ngay khi VTREF hợp lệ.
