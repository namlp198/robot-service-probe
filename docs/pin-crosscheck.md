# Đối chiếu chân: datasheet ↔ symbol ↔ footprint

Do `python checks/check_pins.py --write` sinh ra từ `checks/datasheet_pins.yaml` (gõ tay từ datasheet).
Đã so số chân và tên chân. Vị trí và kích thước pad sẽ kiểm ở Giai đoạn 3.

## U1: ESP32-S3-WROOM-1U-N16R2

Nguồn: Espressif ESP32-S3-WROOM-1/1U datasheet, table 3-1, tr. 11-12. Footprint: `RF_Module:ESP32-S3-WROOM-1U`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | GND | GND | 1 | ✓ |
| 2 | 3V3 | 3V3 | 2 | ✓ |
| 3 | EN | EN | 3 | ✓ |
| 4 | IO4 | IO4 | 4 | ✓ |
| 5 | IO5 | IO5 | 5 | ✓ |
| 6 | IO6 | IO6 | 6 | ✓ |
| 7 | IO7 | IO7 | 7 | ✓ |
| 8 | IO15 | IO15 | 8 | ✓ |
| 9 | IO16 | IO16 | 9 | ✓ |
| 10 | IO17 | IO17 | 10 | ✓ |
| 11 | IO18 | IO18 | 11 | ✓ |
| 12 | IO8 | IO8 | 12 | ✓ |
| 13 | IO19 | USB_D- | 13 | ✓ |
| 14 | IO20 | USB_D+ | 14 | ✓ |
| 15 | IO3 | IO3 | 15 | ✓ |
| 16 | IO46 | IO46 | 16 | ✓ |
| 17 | IO9 | IO9 | 17 | ✓ |
| 18 | IO10 | IO10 | 18 | ✓ |
| 19 | IO11 | IO11 | 19 | ✓ |
| 20 | IO12 | IO12 | 20 | ✓ |
| 21 | IO13 | IO13 | 21 | ✓ |
| 22 | IO14 | IO14 | 22 | ✓ |
| 23 | IO21 | IO21 | 23 | ✓ |
| 24 | IO47 | IO47 | 24 | ✓ |
| 25 | IO48 | IO48 | 25 | ✓ |
| 26 | IO45 | IO45 | 26 | ✓ |
| 27 | IO0 | IO0 | 27 | ✓ |
| 28 | IO35 | IO35 | 28 | ✓ |
| 29 | IO36 | IO36 | 29 | ✓ |
| 30 | IO37 | IO37 | 30 | ✓ |
| 31 | IO38 | IO38 | 31 | ✓ |
| 32 | IO39 | IO39 | 32 | ✓ |
| 33 | IO40 | IO40 | 33 | ✓ |
| 34 | IO41 | IO41 | 34 | ✓ |
| 35 | IO42 | IO42 | 35 | ✓ |
| 36 | RXD0 | RXD0 | 36 | ✓ |
| 37 | TXD0 | TXD0 | 37 | ✓ |
| 38 | IO2 | IO2 | 38 | ✓ |
| 39 | IO1 | IO1 | 39 | ✓ |
| 40 | GND | GND | 40 | ✓ |
| 41 | GND | GND | 41 | ✓ |

## U2: LM5164DDAR

Nguồn: TI LM5164, tr. 3. Footprint: `Package_SO:HSOP-8-1EP_3.9x4.9mm_P1.27mm_EP2.41x3.1mm_ThermalVias`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | GND | GND | 1 | ✓ |
| 2 | VIN | VIN | 2 | ✓ |
| 3 | EN/UVLO | EN/UVLO | 3 | ✓ |
| 4 | RON | RON | 4 | ✓ |
| 5 | FB | FB | 5 | ✓ |
| 6 | PGOOD | PGOOD | 6 | ✓ |
| 7 | BST | BST | 7 | ✓ |
| 8 | SW | SW | 8 | ✓ |
| 9 | EP | EP | 9 | ✓ |

## U3: AP63203WU-7

Nguồn: Diodes AP63203, tr. 2. Footprint: `Package_TO_SOT_SMD:TSOT-23-6`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | FB | FB | 1 | ✓ |
| 2 | EN | EN | 2 | ✓ |
| 3 | VIN | IN | 3 | ✓ |
| 4 | GND | GND | 4 | ✓ |
| 5 | SW | SW | 5 | ✓ |
| 6 | BST | BST | 6 | ✓ |

## U4: TPS2116DRLR

Nguồn: TI TPS2116, tr. 3. Footprint: `Package_TO_SOT_SMD:SOT-583-8`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | GND | GND | 1 | ✓ |
| 2 | VOUT | VOUT | 2 | ✓ |
| 3 | VIN1 | VIN1 | 3 | ✓ |
| 4 | PR1 | PR1 | 4 | ✓ |
| 5 | MODE | MODE | 5 | ✓ |
| 6 | VIN2 | VIN2 | 6 | ✓ |
| 7 | VOUT | VOUT | 7 | ✓ |
| 8 | ST | ST | 8 | ✓ |

## U5: SN74CBTLV3245APWR

Nguồn: TI SN74CBTLV3245A, tr. 4. Footprint: `Package_SO:TSSOP-20_4.4x6.5mm_P0.65mm`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | NC | NC | 1 | ✓ |
| 2 | A1 | A1 | 2 | ✓ |
| 3 | A2 | A2 | 3 | ✓ |
| 4 | A3 | A3 | 4 | ✓ |
| 5 | A4 | A4 | 5 | ✓ |
| 6 | A5 | A5 | 6 | ✓ |
| 7 | A6 | A6 | 7 | ✓ |
| 8 | A7 | A7 | 8 | ✓ |
| 9 | A8 | A8 | 9 | ✓ |
| 10 | GND | GND | 10 | ✓ |
| 11 | B8 | B8 | 11 | ✓ |
| 12 | B7 | B7 | 12 | ✓ |
| 13 | B6 | B6 | 13 | ✓ |
| 14 | B5 | B5 | 14 | ✓ |
| 15 | B4 | B4 | 15 | ✓ |
| 16 | B3 | B3 | 16 | ✓ |
| 17 | B2 | B2 | 17 | ✓ |
| 18 | B1 | B1 | 18 | ✓ |
| 19 | OE | ~{OE} | 19 | ✓ |
| 20 | VCC | VCC | 20 | ✓ |

## U6: TPS3808G30DBVR

Nguồn: TI TPS3808, DBV package, tr. 4. Footprint: `Package_TO_SOT_SMD:SOT-23-6`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | RESET | ~{RESET} | 1 | ✓ |
| 2 | GND | GND | 2 | ✓ |
| 3 | MR | ~{MR} | 3 | ✓ |
| 4 | CT | CT | 4 | ✓ |
| 5 | SENSE | SENSE | 5 | ✓ |
| 6 | VDD | VDD | 6 | ✓ |

## U7: TLV803EA29DBZR

Nguồn: TI TLV803E, DBZ package with pin 1 = GND, tr. 4. Footprint: `Package_TO_SOT_SMD:SOT-23`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | GND | GND | 1 | ✓ |
| 2 | RESET | ~{RESET} | 2 | ✓ |
| 3 | VDD | VDD | 3 | ✓ |

## U8: SN74LVC1G07DCKR

Nguồn: TI SN74LVC1G07, DCK package, tr. 3. Footprint: `Package_TO_SOT_SMD:SOT-353_SC-70-5`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | NC | NC | 1 | ✓ |
| 2 | A | - | 2 | ✓ |
| 3 | GND | GND | 3 | ✓ |
| 4 | Y | - | 4 | ✓ |
| 5 | VCC | VCC | 5 | ✓ |

## U9: MCP2518FDT-E/SL

Nguồn: Microchip MCP2518FD, SOIC14, tr. 4. Footprint: `Package_SO:SOIC-14_3.9x8.7mm_P1.27mm`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | TXCAN | TXCAN | 1 | ✓ |
| 2 | RXCAN | RXCAN | 2 | ✓ |
| 3 | CLKO/SOF | CLKO/SOF | 3 | ✓ |
| 4 | INT | ~{INT} | 4 | ✓ |
| 5 | OSC2 | OSC2 | 5 | ✓ |
| 6 | OSC1 | OSC1 | 6 | ✓ |
| 7 | VSS | VSS | 7 | ✓ |
| 8 | INT1/GPIO1 | ~{INT1}/GPIO1 | 8 | ✓ |
| 9 | INT0/GPIO0/XSTBY | ~{INT0}/GPIO0/XSTBY | 9 | ✓ |
| 10 | SCK | SCK | 10 | ✓ |
| 11 | SDI | SDI | 11 | ✓ |
| 12 | SDO | SDO | 12 | ✓ |
| 13 | nCS | ~{CS} | 13 | ✓ |
| 14 | VDD | VDD | 14 | ✓ |

## U10: TCAN3413DR

Nguồn: TI TCAN3413, D package, tr. 3. Footprint: `Package_SO:SOIC-8_3.9x4.9mm_P1.27mm`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | TXD | TXD | 1 | ✓ |
| 2 | GND | GND | 2 | ✓ |
| 3 | VCC | VCC | 3 | ✓ |
| 4 | RXD | RXD | 4 | ✓ |
| 5 | VIO | VIO | 5 | ✓ |
| 6 | CANL | CANL | 6 | ✓ |
| 7 | CANH | CANH | 7 | ✓ |
| 8 | STB | STB | 8 | ✓ |

## Q1, Q2: IRFR5410

Nguồn: Infineon IRFR5410, D-Pak, tr. 8. Footprint: `Package_TO_SOT_SMD:TO-252-2`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | G | G | 1 | ✓ |
| 2 | D | D | 2 | ✓ |
| 3 | S | S | 3 | ✓ |

## Q3: BSS138

Nguồn: R+O BSS138, SOT-23, tr. 1. Footprint: `Package_TO_SOT_SMD:SOT-23`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | G | G | 1 | ✓ |
| 2 | S | S | 2 | ✓ |
| 3 | D | D | 3 | ✓ |

## D3: USBLC6-2SC6

Nguồn: ST USBLC6-2SC6, tr. 1. Footprint: `Package_TO_SOT_SMD:SOT-23-6`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | I/O1 | I/O1 | 1 | ✓ |
| 2 | GND | GND | 2 | ✓ |
| 3 | I/O2 | I/O2 | 3 | ✓ |
| 4 | I/O2 | I/O2 | 4 | ✓ |
| 5 | VBUS | VBUS | 5 | ✓ |
| 6 | I/O1 | I/O1 | 6 | ✓ |

## D4, D5: TPD4E05U06DQAR

Nguồn: TI TPD4E05U06, DQA package, tr. 4. Footprint: `Package_SON:USON-10_2.5x1.0mm_P0.5mm`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | D1+ | D1+ | 1 | ✓ |
| 2 | D1- | D1- | 2 | ✓ |
| 3 | GND | GND | 3 | ✓ |
| 4 | D2+ | D2+ | 4 | ✓ |
| 5 | D2- | D2- | 5 | ✓ |
| 6 | NC | NC | 6 | ✓ |
| 7 | NC | NC | 7 | ✓ |
| 8 | GND | GND | 8 | ✓ |
| 9 | NC | NC | 9 | ✓ |
| 10 | NC | NC | 10 | ✓ |

## D6: ESD2CANFD24DBZR

Nguồn: TI ESD2CANFD24-Q1, DBZ package, tr. 3. Footprint: `Package_TO_SOT_SMD:SOT-23`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | IO | IO | 1 | ✓ |
| 2 | IO | IO | 2 | ✓ |
| 3 | GND | GND | 3 | ✓ |

## Y1: 40MHz

Nguồn: YXC YSX321SL, tr. 1. Footprint: `Crystal:Crystal_SMD_3225-4Pin_3.2x2.5mm`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | crystal | 1 | 1 | ✓ |
| 2 | GND | G | 2 | ✓ |
| 3 | crystal | 3 | 3 | ✓ |
| 4 | GND | G | 4 | ✓ |

## L3: ACT45B-510-2P

Nguồn: TDK ACT45B (windings 1-4 and 2-3), tr. 3. Footprint: `service_probe:CMC_TDK_ACT45B`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | 1 | 1 | 1 | ✓ |
| 2 | 2 | 2 | 2 | ✓ |
| 3 | 3 | 3 | 3 | ✓ |
| 4 | 4 | 4 | 4 | ✓ |

## J1: 43045-1600

Nguồn: Molex 43045-1600, drawing not obtained (CHƯA XÁC MINH), tr. -. Footprint: `Connector_Molex:Molex_Micro-Fit_3.0_43045-1600_2x08_P3.00mm_Horizontal`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | VIN | P1_VIN | 1 | ✓ |
| 2 | GND | 3_GND | 2 | ✓ |
| 3 | CANH | 1_CANH | 3 | ✓ |
| 4 | GND | 6_GND | 4 | ✓ |
| 5 | UART in | 4_UART_in | 5 | ✓ |
| 6 | SWO | 11_SWO | 6 | ✓ |
| 7 | GND | 8_GND | 7 | ✓ |
| 8 | SWDIO | 7_SWDIO | 8 | ✓ |
| 9 | GND | P2_GND | 9 | ✓ |
| 10 | PLUG_DET | 14_PLUG_DET | 10 | ✓ |
| 11 | CANL | 2_CANL | 11 | ✓ |
| 12 | VTREF | 13_VTREF | 12 | ✓ |
| 13 | UART out | 5_UART_out | 13 | ✓ |
| 14 | NRST | 12_NRST | 14 | ✓ |
| 15 | GND | 10_GND | 15 | ✓ |
| 16 | SWCLK | 9_SWCLK | 16 | ✓ |

## J2: FTSH-107-01-L-DV-K

Nguồn: ST UM2408 STDC14 table and brief 2.2; Samtec FTSH land pattern not obtained (CHƯA XÁC MINH), tr. -. Footprint: `Connector_PinHeader_1.27mm:PinHeader_2x07_P1.27mm_Vertical_SMD`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| 1 | NC | NC | 1 | ✓ |
| 2 | NC | NC | 2 | ✓ |
| 3 | T_VCC | VCC | 3 | ✓ |
| 4 | T_JTMS/SWDIO | JTMS/SWDIO | 4 | ✓ |
| 5 | GND | GND | 5 | ✓ |
| 6 | T_JCLK/SWCLK | JCLK/SWCLK | 6 | ✓ |
| 7 | GND | GND | 7 | ✓ |
| 8 | T_JTDO/SWO | JTDO/SWO | 8 | ✓ |
| 9 | T_JRCLK | JRCLK/NC | 9 | ✓ |
| 10 | T_JTDI | JTDI/NC | 10 | ✓ |
| 11 | GNDDetect | GNDDetect | 11 | ✓ |
| 12 | T_NRST | ~{RST} | 12 | ✓ |
| 13 | T_VCP_RX | VCP_RX | 13 | ✓ |
| 14 | T_VCP_TX | VCP_TX | 14 | ✓ |

## J4: TYPE-C-31-M-12

Nguồn: HRO TYPE-C-31-M-12, tr. 1. Footprint: `Connector_USB:USB_C_Receptacle_HRO_TYPE-C-31-M-12`

| Chân | Datasheet | Symbol | Pad | |
|---|---|---|---|---|
| A1 | GND | GND | A1 | ✓ |
| A4 | VBUS | VBUS | A4 | ✓ |
| A5 | CC1 | CC1 | A5 | ✓ |
| A6 | DP1 | D+ | A6 | ✓ |
| A7 | DN1 | D- | A7 | ✓ |
| A8 | SBU1 | SBU1 | A8 | ✓ |
| A9 | VBUS | VBUS | A9 | ✓ |
| A12 | GND | GND | A12 | ✓ |
| B1 | GND | GND | B1 | ✓ |
| B4 | VBUS | VBUS | B4 | ✓ |
| B5 | CC2 | CC2 | B5 | ✓ |
| B6 | DP2 | D+ | B6 | ✓ |
| B7 | DN2 | D- | B7 | ✓ |
| B8 | SBU2 | SBU2 | B8 | ✓ |
| B9 | VBUS | VBUS | B9 | ✓ |
| B12 | GND | GND | B12 | ✓ |
| SH | shell | SHIELD | SH | ✓ |
