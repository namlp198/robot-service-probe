# Sơ đồ khối

```mermaid
flowchart LR
  subgraph J1["J1 cổng dịch vụ"]
    VIN["VIN 9–48 V"]
    CAN["CANH / CANL"]
    SIG["SWD, SWO, NRST, UART"]
    VT["VTREF"]
    PD["PLUG_DET → GND"]
  end
  J2["J2 STDC14"] --- SIG
  J2 --- VT
  VIN --> F["Cầu chì 1.5 A + TVS SMCJ60CA"] --> Q["MOSFET P ×2: ngược cực, khởi động mềm"] --> B5["LM5164: 5 V"]
  B5 -->|ưu tiên| MUX["TPS2116"]
  USB["USB-C 5 V"] --> MUX
  MUX --> B3["AP63203: 3V3"]
  B3 --> ESP["ESP32-S3-WROOM-1U-N16R2"]
  USB <-->|USB 2.0| ESP
  ESP <-->|SPI 16 MHz| MCP["MCP2518FD + 40 MHz"]
  MCP <--> TC["TCAN3413"]
  ESP -->|IO38: standby| TC
  TC <--> T["120 Ω chia đôi + jumper + ESD"]
  T <--> CAN
  ESP <-->|33 Ω| SW["SN74CBTLV3245A"]
  ESP -->|NRST| OD["SN74LVC1G07"] --> SW
  SW <-->|ESD| SIG
  VT --> S1["TPS3808G30"]
  B3 --> S2["TLV803EA29"]
  S2 -->|EN| ESP
  S2 -->|MR| S1
  S1 -->|cho phép| SW
  VT -->|cầu chia áp| ESP
  ESP --> ANT["Anten ngoài"]
```

ESD đặt sát connector. UART TX đi qua jumper, mặc định hở. T_BOOT0 ra header riêng qua 1 kΩ.
