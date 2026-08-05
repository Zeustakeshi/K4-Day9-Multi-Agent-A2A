# Data Reconnaissance Report — K4 Day 09 Multi-Agent E-commerce Dispute Resolution

Khảo sát thô 9 file CSV Olist (`data/`) và 50 file input (`input/EC_001.json`..`EC_050.json`).
Không suy diễn, không làm tròn ngoài quy định. Mọi số liệu lấy trực tiếp từ dữ liệu.

---

## PHẦN 1 — KHẢO SÁT 50 FILE INPUT

### 1.1. Danh sách 50 case_id
- Tổng file `.json` case trong `input/`: **50** (không tính `.gitkeep`)
- File thiếu: **KHÔNG có file nào thiếu — đủ EC_001..EC_050**
- case_id thực tế đọc được: 50 case, đúng format `EC_001`..`EC_050`.

### 1.2. claimed_order_id không tồn tại trong orders.csv
**KHÔNG có case nào** có `claimed_order_id` không tồn tại trong `orders.csv`. Toàn bộ 50 claimed_order_id đều join được.

### 1.3. Phân phối order_status của 50 claimed_order_id
| order_status | số case |
|---|---|
| delivered | 36 |
| canceled | 8 |
| unavailable | 6 |

Ghi chú: chỉ xuất hiện 3 giá trị order_status trong 50 case — **delivered (36), canceled (8), unavailable (6)**. Không có case nào rơi vào shipped/processing/invoiced/approved/created.

Bảng chi tiết case_id → order_status:

| case_id | order_status |
|---|---|
| EC_001 | delivered |
| EC_002 | delivered |
| EC_003 | delivered |
| EC_004 | canceled |
| EC_005 | delivered |
| EC_006 | delivered |
| EC_007 | delivered |
| EC_008 | delivered |
| EC_009 | canceled |
| EC_010 | delivered |
| EC_011 | canceled |
| EC_012 | unavailable |
| EC_013 | delivered |
| EC_014 | delivered |
| EC_015 | delivered |
| EC_016 | delivered |
| EC_017 | delivered |
| EC_018 | delivered |
| EC_019 | delivered |
| EC_020 | delivered |
| EC_021 | delivered |
| EC_022 | delivered |
| EC_023 | delivered |
| EC_024 | canceled |
| EC_025 | delivered |
| EC_026 | canceled |
| EC_027 | delivered |
| EC_028 | canceled |
| EC_029 | delivered |
| EC_030 | canceled |
| EC_031 | unavailable |
| EC_032 | delivered |
| EC_033 | unavailable |
| EC_034 | unavailable |
| EC_035 | unavailable |
| EC_036 | delivered |
| EC_037 | delivered |
| EC_038 | delivered |
| EC_039 | delivered |
| EC_040 | delivered |
| EC_041 | delivered |
| EC_042 | delivered |
| EC_043 | unavailable |
| EC_044 | delivered |
| EC_045 | delivered |
| EC_046 | delivered |
| EC_047 | canceled |
| EC_048 | delivered |
| EC_049 | delivered |
| EC_050 | delivered |

### 1.4. Toàn bộ customer_request.message của 50 case

Số lượng message **duy nhất** (distinct) trong 50 case: **1**.

| case_id | message |
|---|---|
| EC_001 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_002 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_003 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_004 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_005 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_006 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_007 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_008 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_009 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_010 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_011 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_012 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_013 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_014 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_015 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_016 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_017 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_018 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_019 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_020 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_021 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_022 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_023 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_024 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_025 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_026 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_027 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_028 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_029 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_030 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_031 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_032 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_033 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_034 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_035 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_036 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_037 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_038 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_039 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_040 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_041 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_042 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_043 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_044 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_045 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_046 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_047 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_048 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_049 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |
| EC_050 | Hãy điều tra khiếu nại, kiểm tra lịch sử khách hàng và đối soát toàn bộ order. |

**Kết luận**: Cả 50 case dùng CHUNG một message mẫu, KHÔNG có thông tin đặc thù nào ngoài mô tả chung (không có case nào nói "tôi mua 2 lần", "seller giao thiếu", v.v.). Toàn bộ ngữ cảnh nghiệp vụ phải suy ra từ dữ liệu CSV, không từ message.

### 1.5. Field policy_version
- Distinct values: `{'EC_POLICY_V2': 50}`
- Case khác `EC_POLICY_V2`: KHÔNG có — toàn bộ 50 case đều dùng EC_POLICY_V2

### 1.6. Field investigation_scope
- Case có include_customer_history hoặc include_product_context khác `true`: KHÔNG có — toàn bộ 50 case đều true/true

---

## PHẦN 2 — KHẢO SÁT CASE BIÊN Ở CẤP ORDER

### 2.1. Order có 0 dòng order_items
Số order: **6**
| case_id | order_id |
|---|---|
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a |
| EC_031 | 72fa449394ed9dc9093819f93ca563af |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 |

### 2.2. Order multi-seller (>=2 seller_id khác nhau)
Số order: **14**

**EC_005 / order `3a20bcc250e5404ca717dfa90e8a9c05`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 8160255418d5aaa7dbdc9f4c64ebda44 | 2017-11-24 13:37:25 |
| dc4a0fc896dc34b0d5bfec8438291c80 | 2017-11-24 13:37:25 |

**EC_007 / order `cf788ee4258fde5130bb5651bda63918`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 95f83f51203c626648c875dd41874c7f | 2018-03-08 16:31:39 |
| da8622b14eb17ae2831f4ac5b9dab84a | 2018-03-08 16:31:39 |

**EC_008 / order `23c312ca9f0242a48a95e5643bee2645`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 6b3bd31ad8fcda4b2635ec9f3ff2ecdf | 2018-05-10 14:30:36 |
| c32fc744b9160ac853450488e3cfea93 | 2018-05-10 14:30:36 |

**EC_010 / order `919baca007d9525b6668c18f79a33197`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 7d13fca15225358621be4086e1eb0964 | 2018-08-29 12:50:22 |
| c60b801f2d52c7f7f91de00870882a75 | 2018-09-06 12:50:22 |

**EC_015 / order `ccec592b58e122dc2bfc2305152d9603`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 845e8036c3f7bf62099352f5ed910240 | 2018-08-30 16:30:17 |
| 8a432f4e5b471f8da497d7dc517666e2 | 2018-08-28 16:30:17 |

**EC_018 / order `f396e1280028fa9c8c83111abee5f2e9`**
| seller_id | shipping_limit_date(s) |
|---|---|
| ccc4bbb5f32a6ab2b7066a4130f114e3 | 2018-07-19 04:31:53 |
| f7ba60f8c3f99e7ee4042fdef03b70c4 | 2018-07-20 04:31:53 |

**EC_021 / order `cc8778d76e567b45082b7f52bce23095`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 1c68394e931a64f90ea236c5ea590300 | 2018-05-03 17:30:45 |
| de722cd6dad950a92b7d4f82673f8833 | 2018-04-26 17:30:45 |

**EC_029 / order `b69321fb7d3000994c5a2b55c4f3cb01`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 4a3ca9315b744ce9f8e9374361493884 | 2017-12-07 20:24:40 |
| d20b021d3efdf267a402c402a48ea64b | 2017-12-07 20:24:40 |

**EC_036 / order `201797d3f567dc70cc5732ecf055e346`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 23613d49c3ac2bd302259e55c06c050c | 2018-03-23 18:31:28 |
| 95f83f51203c626648c875dd41874c7f | 2018-03-23 18:31:28 |

**EC_041 / order `614bc59c7d5e038587336616e3198e33`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 30a2f535bb48308f991d0b9ad4a8c4bb | 2018-01-05 17:27:24 |
| 7e3f87d16fb353f408d467e74fbd8014 | 2018-01-05 17:27:24 |

**EC_044 / order `a833e4af2b4c893929b9f3adce3ecbeb`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 2b3b9ce054da76a7428df143a567b156 | 2018-08-22 11:30:07 |
| 624f4ece8da4aafb77699233d480f8ef | 2018-08-27 11:30:07 |

**EC_045 / order `fe64170e936bc5f6a6a41def260984b9`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 0241d4d5d36f10f80c644447315af0bd | 2018-05-04 17:30:27 |
| da8622b14eb17ae2831f4ac5b9dab84a | 2018-05-04 17:30:27 |

**EC_049 / order `7c29f6fa9efcbf410b4bbb9362b9f7c9`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 1900267e848ceeba8fa32d80c1a5f5a8 | 2017-10-26 18:35:04 |
| 41b39e28db005d9731d9d485a83b4c38 | 2017-10-26 18:35:04 |
| d2374cbcbb3ca4ab1086534108cc3ab7 | 2017-10-26 18:35:04 |

**EC_050 / order `370098d35ccd8a2af86b57c81ac7d24f`**
| seller_id | shipping_limit_date(s) |
|---|---|
| 55dedd83e501d8248880557d9073cbfd | 2018-08-22 13:49:40 |
| b90e891671cffd9557f33a97dc523645 | 2018-08-22 13:49:40 |

### 2.3. Multi-seller với shipping_limit_date chênh nhau > 1 ngày (24h)
Số order thỏa: **4**

**EC_010 / order `919baca007d9525b6668c18f79a33197`** — span giữa min/max shipping_limit_date across sellers = **192.0 giờ**
- order_delivered_carrier_date (thực tế) = `2018-08-23 17:10:00`
| seller_id | shipping_limit_date(s) |
|---|---|
| 7d13fca15225358621be4086e1eb0964 | 2018-08-29 12:50:22 |
| c60b801f2d52c7f7f91de00870882a75 | 2018-09-06 12:50:22 |

**EC_015 / order `ccec592b58e122dc2bfc2305152d9603`** — span giữa min/max shipping_limit_date across sellers = **48.0 giờ**
- order_delivered_carrier_date (thực tế) = `2018-08-27 15:22:00`
| seller_id | shipping_limit_date(s) |
|---|---|
| 845e8036c3f7bf62099352f5ed910240 | 2018-08-30 16:30:17 |
| 8a432f4e5b471f8da497d7dc517666e2 | 2018-08-28 16:30:17 |

**EC_021 / order `cc8778d76e567b45082b7f52bce23095`** — span giữa min/max shipping_limit_date across sellers = **168.0 giờ**
- order_delivered_carrier_date (thực tế) = `2018-04-23 18:22:46`
| seller_id | shipping_limit_date(s) |
|---|---|
| 1c68394e931a64f90ea236c5ea590300 | 2018-05-03 17:30:45 |
| de722cd6dad950a92b7d4f82673f8833 | 2018-04-26 17:30:45 |

**EC_044 / order `a833e4af2b4c893929b9f3adce3ecbeb`** — span giữa min/max shipping_limit_date across sellers = **120.0 giờ**
- order_delivered_carrier_date (thực tế) = `2018-08-21 10:41:00`
| seller_id | shipping_limit_date(s) |
|---|---|
| 2b3b9ce054da76a7428df143a567b156 | 2018-08-22 11:30:07 |
| 624f4ece8da4aafb77699233d480f8ef | 2018-08-27 11:30:07 |

**Nhận xét thiết kế**: README định nghĩa `handoff_variance_hours = order_delivered_carrier_date - shipping_limit_date SỚM NHẤT của seller` cho mục delivery_analysis top-level (một giá trị), nhưng `seller_handoff_analysis` là mảng PER-SELLER — với multi-seller có nhiều dòng order_items cùng seller (shipping_limit_date có thể trùng lặp) hoặc khác seller (limit khác nhau), mỗi seller cần lấy shipping_limit_date sớm nhất CỦA RIÊNG seller đó để tính late_handoff cho seller đó, không dùng limit sớm nhất toàn order cho mọi seller.

### 2.4. Order có order_delivered_carrier_date / order_delivered_customer_date NULL
- NULL order_delivered_carrier_date: **13** order
| case_id | order_id | order_status |
|---|---|---|
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | canceled |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | canceled |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | canceled |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | unavailable |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | canceled |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | canceled |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | canceled |
| EC_030 | 676e40056867189a1b3599f3e646f421 | canceled |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | unavailable |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | unavailable |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | unavailable |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | unavailable |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | unavailable |

- NULL order_delivered_customer_date: **14** order
| case_id | order_id | order_status |
|---|---|---|
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | canceled |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | canceled |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | canceled |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | unavailable |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | canceled |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | canceled |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | canceled |
| EC_030 | 676e40056867189a1b3599f3e646f421 | canceled |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | unavailable |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | unavailable |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | unavailable |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | unavailable |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | unavailable |
| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | canceled |

### 2.5. Order có order_estimated_delivery_date NULL
Số order: **0** — KHÔNG có order nào NULL estimated_delivery_date trong 50 case

### 2.6. Order multi-payment (>=2 dòng order_payments)
Số order: **13**

**EC_002 / order `eb09635680fadffb33358e40b05c9029`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 1 | credit_card | 112.27 |
| 2 | voucher | 100.00 |

**EC_008 / order `23c312ca9f0242a48a95e5643bee2645`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 2 | voucher | 150.00 |
| 1 | credit_card | 20.73 |

**EC_010 / order `919baca007d9525b6668c18f79a33197`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 2 | credit_card | 163.82 |
| 1 | credit_card | 217.81 |

**EC_013 / order `97e8d3eb8f48e3610beed991e5f32296`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 1 | credit_card | 205.44 |
| 2 | voucher | 32.40 |

**EC_015 / order `ccec592b58e122dc2bfc2305152d9603`** — 4 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 1 | credit_card | 81.01 |
| 4 | voucher | 7.72 |
| 3 | voucher | 40.95 |
| 2 | voucher | 81.90 |

**EC_016 / order `9c9353e8fd52f68f8442e580b5f2bba6`** — 3 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 3 | voucher | 57.92 |
| 1 | credit_card | 10.47 |
| 2 | voucher | 78.76 |

**EC_022 / order `ca0400dec2c292340c373e63b1c2c597`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 1 | credit_card | 707.68 |
| 2 | voucher | 50.00 |

**EC_029 / order `b69321fb7d3000994c5a2b55c4f3cb01`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 2 | voucher | 92.79 |
| 1 | credit_card | 26.73 |

**EC_036 / order `201797d3f567dc70cc5732ecf055e346`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 2 | voucher | 9.92 |
| 1 | credit_card | 151.94 |

**EC_041 / order `614bc59c7d5e038587336616e3198e33`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 1 | credit_card | 2.22 |
| 2 | voucher | 124.08 |

**EC_042 / order `0c65eb5a1415db7a20dfc869c9277e7a`** — 3 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 3 | voucher | 30.89 |
| 2 | voucher | 8.59 |
| 1 | credit_card | 18.12 |

**EC_046 / order `0e3ec3c17b64c6cc7bc01bba21e7afdf`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 2 | voucher | 25.84 |
| 1 | credit_card | 119.48 |

**EC_049 / order `7c29f6fa9efcbf410b4bbb9362b9f7c9`** — 2 dòng payment
| payment_sequential | payment_type | payment_value |
|---|---|---|
| 2 | voucher | 234.10 |
| 1 | credit_card | 21.56 |

### 2.7. Bảng đối soát expected_total_brl vs payment_total_brl (50 dòng)

| case_id | order_id | item_count | payment_count | expected_total_brl | payment_total_brl | difference_brl | reconciled |
|---|---|---|---|---|---|---|---|
| EC_001 | 9b75cdaf2d85857ef023980e15d01546 | 2 | 1 | 237.34 | 237.34 | 0.0 | True |
| EC_002 | eb09635680fadffb33358e40b05c9029 | 1 | 2 | 212.27 | 212.27 | 0.0 | True |
| EC_003 | 6c1798a95735e69db81fe92f8c40bdb4 | 2 | 1 | 132.02 | 132.02 | 0.0 | True |
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | 2 | 1 | 290.16 | 290.16 | 0.0 | True |
| EC_005 | 3a20bcc250e5404ca717dfa90e8a9c05 | 2 | 1 | 465.0 | 465.0 | 0.0 | True |
| EC_006 | 0e4a4de1d15b6df8d4335fb2db61667a | 4 | 1 | 154.32 | 154.32 | 0.0 | True |
| EC_007 | cf788ee4258fde5130bb5651bda63918 | 2 | 1 | 223.93 | 223.93 | 0.0 | True |
| EC_008 | 23c312ca9f0242a48a95e5643bee2645 | 2 | 2 | 170.73 | 170.73 | 0.0 | True |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | 5 | 1 | 144.3 | 144.3 | 0.0 | True |
| EC_010 | 919baca007d9525b6668c18f79a33197 | 2 | 2 | 381.63 | 381.63 | 0.0 | True |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | 4 | 1 | 127.12 | 127.12 | 0.0 | True |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | 0 | 1 | N/A - order không có item | 226.23 | N/A | N/A |
| EC_013 | 97e8d3eb8f48e3610beed991e5f32296 | 2 | 2 | 237.84 | 237.84 | 0.0 | True |
| EC_014 | f938fa004452c776198a593e5fb9056d | 3 | 1 | 108.84 | 108.84 | 0.0 | True |
| EC_015 | ccec592b58e122dc2bfc2305152d9603 | 2 | 4 | 211.58 | 211.58 | 0.0 | True |
| EC_016 | 9c9353e8fd52f68f8442e580b5f2bba6 | 1 | 3 | 147.15 | 147.15 | 0.0 | True |
| EC_017 | 3c5939ce763419f5942f27acffd072e6 | 3 | 1 | 227.22 | 227.22 | 0.0 | True |
| EC_018 | f396e1280028fa9c8c83111abee5f2e9 | 2 | 1 | 455.38 | 455.38 | 0.0 | True |
| EC_019 | a4e90af1c84c4455c7c4c65293ae2c78 | 2 | 1 | 121.28 | 121.28 | 0.0 | True |
| EC_020 | 4f3f48cbedce0c316c688af6fc7e9c56 | 3 | 1 | 308.61 | 308.61 | 0.0 | True |
| EC_021 | cc8778d76e567b45082b7f52bce23095 | 2 | 1 | 165.59 | 165.59 | 0.0 | True |
| EC_022 | ca0400dec2c292340c373e63b1c2c597 | 4 | 2 | 757.68 | 757.68 | 0.0 | True |
| EC_023 | 9d0516ad96d793d308cec3c5929ed649 | 2 | 1 | 280.98 | 280.98 | 0.0 | True |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | 2 | 1 | 333.62 | 333.62 | 0.0 | True |
| EC_025 | 4cf6a6de996beb9d4b190c7983be98d9 | 2 | 1 | 146.68 | 146.68 | 0.0 | True |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | 2 | 1 | 670.04 | 670.04 | 0.0 | True |
| EC_027 | 9a71f055d972d1ebacec9df7376ff1e3 | 2 | 1 | 170.18 | 170.18 | 0.0 | True |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | 2 | 1 | 242.62 | 242.62 | 0.0 | True |
| EC_029 | b69321fb7d3000994c5a2b55c4f3cb01 | 2 | 2 | 119.52 | 119.52 | 0.0 | True |
| EC_030 | 676e40056867189a1b3599f3e646f421 | 2 | 1 | 81.48 | 81.48 | 0.0 | True |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | 0 | 1 | N/A - order không có item | 138.92 | N/A | N/A |
| EC_032 | d3782eb2976abf986175941c51364aab | 2 | 1 | 1048.64 | 1048.64 | 0.0 | True |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | 0 | 1 | N/A - order không có item | 35.96 | N/A | N/A |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | 0 | 1 | N/A - order không có item | 85.14 | N/A | N/A |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | 0 | 1 | N/A - order không có item | 132.37 | N/A | N/A |
| EC_036 | 201797d3f567dc70cc5732ecf055e346 | 2 | 2 | 161.86 | 161.86 | 0.0 | True |
| EC_037 | 9f5bd892aa4c461b116e5c163f16b40a | 2 | 1 | 220.18 | 220.18 | 0.0 | True |
| EC_038 | efcd8852328a37fca811747c09c6fb69 | 2 | 1 | 59.88 | 59.88 | 0.0 | True |
| EC_039 | 8ac5066a163c60c1ae9bf17200df3dd1 | 2 | 1 | 180.34 | 180.34 | 0.0 | True |
| EC_040 | 992cbe3e064cd39f9ccde60a29ffcd3c | 2 | 1 | 364.88 | 364.88 | 0.0 | True |
| EC_041 | 614bc59c7d5e038587336616e3198e33 | 2 | 2 | 126.3 | 126.3 | 0.0 | True |
| EC_042 | 0c65eb5a1415db7a20dfc869c9277e7a | 1 | 3 | 57.6 | 57.6 | 0.0 | True |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | 0 | 1 | N/A - order không có item | 18.37 | N/A | N/A |
| EC_044 | a833e4af2b4c893929b9f3adce3ecbeb | 2 | 1 | 261.27 | 261.27 | 0.0 | True |
| EC_045 | fe64170e936bc5f6a6a41def260984b9 | 2 | 1 | 233.36 | 233.36 | 0.0 | True |
| EC_046 | 0e3ec3c17b64c6cc7bc01bba21e7afdf | 2 | 2 | 145.32 | 145.32 | 0.0 | True |
| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | 1 | 1 | 79.56 | 79.56 | 0.0 | True |
| EC_048 | b8ed89bd3f1fe72244f0f616acdc7da1 | 3 | 1 | 400.44 | 400.44 | 0.0 | True |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | 3 | 2 | 255.66 | 255.66 | 0.0 | True |
| EC_050 | 370098d35ccd8a2af86b57c81ac7d24f | 2 | 1 | 241.57 | 241.57 | 0.0 | True |

**Highlight — case chỉ có 1 dòng payment nhưng difference_brl != 0 (lệch ngoài sai số 0.10)**: KHÔNG có case nào — mọi order có đúng 1 payment đều khớp expected_total trong sai số 0.10 BRL.

**Highlight — order có item nhưng 0 dòng payment**: KHÔNG có case nào — mọi order có item đều có ít nhất 1 dòng payment.

### 2.8. Bảng delivery_variance_hours (50 dòng)

| case_id | order_id | order_status | delivered_at | estimated_at | delivery_variance_hours | giao trễ? |
|---|---|---|---|---|---|---|
| EC_001 | 9b75cdaf2d85857ef023980e15d01546 | delivered | 2018-06-19 01:28:42 | 2018-06-26 00:00:00 | -166.52 | False |
| EC_002 | eb09635680fadffb33358e40b05c9029 | delivered | 2018-03-31 15:23:33 | 2018-03-28 00:00:00 | 87.39 | True |
| EC_003 | 6c1798a95735e69db81fe92f8c40bdb4 | delivered | 2017-09-23 18:30:03 | 2017-09-15 00:00:00 | 210.5 | True |
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | canceled | NULL | 2018-05-10 00:00:00 | N/A - thiếu delivered_at | False |
| EC_005 | 3a20bcc250e5404ca717dfa90e8a9c05 | delivered | 2017-12-11 22:24:54 | 2017-12-07 00:00:00 | 118.42 | True |
| EC_006 | 0e4a4de1d15b6df8d4335fb2db61667a | delivered | 2018-03-21 21:28:39 | 2018-03-16 00:00:00 | 141.48 | True |
| EC_007 | cf788ee4258fde5130bb5651bda63918 | delivered | 2018-03-26 22:25:02 | 2018-03-23 00:00:00 | 94.42 | True |
| EC_008 | 23c312ca9f0242a48a95e5643bee2645 | delivered | 2018-05-21 22:16:02 | 2018-05-25 00:00:00 | -73.73 | False |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | canceled | NULL | 2017-05-29 00:00:00 | N/A - thiếu delivered_at | False |
| EC_010 | 919baca007d9525b6668c18f79a33197 | delivered | 2018-08-30 12:03:15 | 2018-09-24 00:00:00 | -587.95 | False |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | canceled | NULL | 2017-08-24 00:00:00 | N/A - thiếu delivered_at | False |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | unavailable | NULL | 2018-03-13 00:00:00 | N/A - thiếu delivered_at | False |
| EC_013 | 97e8d3eb8f48e3610beed991e5f32296 | delivered | 2017-12-11 19:17:19 | 2017-12-07 00:00:00 | 115.29 | True |
| EC_014 | f938fa004452c776198a593e5fb9056d | delivered | 2018-03-31 11:58:26 | 2018-03-16 00:00:00 | 371.97 | True |
| EC_015 | ccec592b58e122dc2bfc2305152d9603 | delivered | 2018-08-29 18:32:32 | 2018-09-14 00:00:00 | -365.46 | False |
| EC_016 | 9c9353e8fd52f68f8442e580b5f2bba6 | delivered | 2018-03-23 19:38:52 | 2018-03-21 00:00:00 | 67.65 | True |
| EC_017 | 3c5939ce763419f5942f27acffd072e6 | delivered | 2018-04-11 19:56:32 | 2018-03-20 00:00:00 | 547.94 | True |
| EC_018 | f396e1280028fa9c8c83111abee5f2e9 | delivered | 2018-07-23 15:51:06 | 2018-08-07 00:00:00 | -344.15 | False |
| EC_019 | a4e90af1c84c4455c7c4c65293ae2c78 | delivered | 2017-05-22 15:25:48 | 2017-05-10 00:00:00 | 303.43 | True |
| EC_020 | 4f3f48cbedce0c316c688af6fc7e9c56 | delivered | 2018-03-17 18:45:30 | 2018-03-08 00:00:00 | 234.76 | True |
| EC_021 | cc8778d76e567b45082b7f52bce23095 | delivered | 2018-04-30 22:16:47 | 2018-05-29 00:00:00 | -673.72 | False |
| EC_022 | ca0400dec2c292340c373e63b1c2c597 | delivered | 2017-12-20 17:22:29 | 2017-12-22 00:00:00 | -30.63 | False |
| EC_023 | 9d0516ad96d793d308cec3c5929ed649 | delivered | 2018-02-05 19:53:16 | 2018-01-17 00:00:00 | 475.89 | True |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | canceled | NULL | 2017-10-27 00:00:00 | N/A - thiếu delivered_at | False |
| EC_025 | 4cf6a6de996beb9d4b190c7983be98d9 | delivered | 2017-10-12 17:43:26 | 2017-10-27 00:00:00 | -342.28 | False |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | canceled | NULL | 2017-08-04 00:00:00 | N/A - thiếu delivered_at | False |
| EC_027 | 9a71f055d972d1ebacec9df7376ff1e3 | delivered | 2018-04-19 18:48:29 | 2018-04-04 00:00:00 | 378.81 | True |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | canceled | NULL | 2018-08-13 00:00:00 | N/A - thiếu delivered_at | False |
| EC_029 | b69321fb7d3000994c5a2b55c4f3cb01 | delivered | 2017-12-14 20:22:50 | 2017-12-27 00:00:00 | -291.62 | False |
| EC_030 | 676e40056867189a1b3599f3e646f421 | canceled | NULL | 2017-05-03 00:00:00 | N/A - thiếu delivered_at | False |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | unavailable | NULL | 2017-06-16 00:00:00 | N/A - thiếu delivered_at | False |
| EC_032 | d3782eb2976abf986175941c51364aab | delivered | 2018-01-02 12:18:43 | 2017-12-29 00:00:00 | 108.31 | True |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | unavailable | NULL | 2017-03-10 00:00:00 | N/A - thiếu delivered_at | False |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | unavailable | NULL | 2017-08-16 00:00:00 | N/A - thiếu delivered_at | False |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | unavailable | NULL | 2018-03-28 00:00:00 | N/A - thiếu delivered_at | False |
| EC_036 | 201797d3f567dc70cc5732ecf055e346 | delivered | 2018-03-27 16:42:16 | 2018-04-12 00:00:00 | -367.3 | False |
| EC_037 | 9f5bd892aa4c461b116e5c163f16b40a | delivered | 2018-03-16 10:38:40 | 2018-03-12 00:00:00 | 106.64 | True |
| EC_038 | efcd8852328a37fca811747c09c6fb69 | delivered | 2017-05-24 15:05:49 | 2017-06-02 00:00:00 | -200.9 | False |
| EC_039 | 8ac5066a163c60c1ae9bf17200df3dd1 | delivered | 2018-03-31 13:51:44 | 2018-03-14 00:00:00 | 421.86 | True |
| EC_040 | 992cbe3e064cd39f9ccde60a29ffcd3c | delivered | 2018-02-26 21:22:10 | 2018-02-09 00:00:00 | 429.37 | True |
| EC_041 | 614bc59c7d5e038587336616e3198e33 | delivered | 2018-01-04 20:51:53 | 2018-01-18 00:00:00 | -315.14 | False |
| EC_042 | 0c65eb5a1415db7a20dfc869c9277e7a | delivered | 2017-09-29 11:40:16 | 2017-09-21 00:00:00 | 203.67 | True |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | unavailable | NULL | 2017-11-10 00:00:00 | N/A - thiếu delivered_at | False |
| EC_044 | a833e4af2b4c893929b9f3adce3ecbeb | delivered | 2018-08-29 19:19:40 | 2018-09-14 00:00:00 | -364.67 | False |
| EC_045 | fe64170e936bc5f6a6a41def260984b9 | delivered | 2018-05-03 19:11:31 | 2018-05-22 00:00:00 | -436.81 | False |
| EC_046 | 0e3ec3c17b64c6cc7bc01bba21e7afdf | delivered | 2017-06-08 05:47:38 | 2017-05-26 00:00:00 | 317.79 | True |
| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | canceled | NULL | 2018-03-15 00:00:00 | N/A - thiếu delivered_at | False |
| EC_048 | b8ed89bd3f1fe72244f0f616acdc7da1 | delivered | 2017-12-26 17:42:14 | 2017-12-19 00:00:00 | 185.7 | True |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | delivered | 2017-11-01 16:19:42 | 2017-11-21 00:00:00 | -463.67 | False |
| EC_050 | 370098d35ccd8a2af86b57c81ac7d24f | delivered | 2018-08-23 18:29:19 | 2018-09-11 00:00:00 | -437.51 | False |

**Order KHÔNG có order_delivered_customer_date** (delivery_variance_hours = N/A): **14**
| case_id | order_id | order_status |
|---|---|---|
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | canceled |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | canceled |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | canceled |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | unavailable |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | canceled |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | canceled |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | canceled |
| EC_030 | 676e40056867189a1b3599f3e646f421 | canceled |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | unavailable |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | unavailable |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | unavailable |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | unavailable |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | unavailable |
| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | canceled |

### 2.9. handoff_variance_hours per-seller cho các order multi-seller

| case_id | order_id | seller_id | shipping_limit_date | carrier_handoff_date | handoff_variance_hours | late_handoff |
|---|---|---|---|---|---|---|
| EC_005 | 3a20bcc250e5404ca717dfa90e8a9c05 | 8160255418d5aaa7dbdc9f4c64ebda44 | 2017-11-24 13:37:25 | 2017-11-22 00:52:52 | -60.74 | False |
| EC_005 | 3a20bcc250e5404ca717dfa90e8a9c05 | dc4a0fc896dc34b0d5bfec8438291c80 | 2017-11-24 13:37:25 | 2017-11-22 00:52:52 | -60.74 | False |
| EC_007 | cf788ee4258fde5130bb5651bda63918 | 95f83f51203c626648c875dd41874c7f | 2018-03-08 16:31:39 | 2018-03-06 01:33:12 | -62.97 | False |
| EC_007 | cf788ee4258fde5130bb5651bda63918 | da8622b14eb17ae2831f4ac5b9dab84a | 2018-03-08 16:31:39 | 2018-03-06 01:33:12 | -62.97 | False |
| EC_008 | 23c312ca9f0242a48a95e5643bee2645 | 6b3bd31ad8fcda4b2635ec9f3ff2ecdf | 2018-05-10 14:30:36 | 2018-05-07 14:31:00 | -71.99 | False |
| EC_008 | 23c312ca9f0242a48a95e5643bee2645 | c32fc744b9160ac853450488e3cfea93 | 2018-05-10 14:30:36 | 2018-05-07 14:31:00 | -71.99 | False |
| EC_010 | 919baca007d9525b6668c18f79a33197 | 7d13fca15225358621be4086e1eb0964 | 2018-08-29 12:50:22 | 2018-08-23 17:10:00 | -139.67 | False |
| EC_010 | 919baca007d9525b6668c18f79a33197 | c60b801f2d52c7f7f91de00870882a75 | 2018-09-06 12:50:22 | 2018-08-23 17:10:00 | -331.67 | False |
| EC_015 | ccec592b58e122dc2bfc2305152d9603 | 845e8036c3f7bf62099352f5ed910240 | 2018-08-30 16:30:17 | 2018-08-27 15:22:00 | -73.14 | False |
| EC_015 | ccec592b58e122dc2bfc2305152d9603 | 8a432f4e5b471f8da497d7dc517666e2 | 2018-08-28 16:30:17 | 2018-08-27 15:22:00 | -25.14 | False |
| EC_018 | f396e1280028fa9c8c83111abee5f2e9 | ccc4bbb5f32a6ab2b7066a4130f114e3 | 2018-07-19 04:31:53 | 2018-07-18 12:06:00 | -16.43 | False |
| EC_018 | f396e1280028fa9c8c83111abee5f2e9 | f7ba60f8c3f99e7ee4042fdef03b70c4 | 2018-07-20 04:31:53 | 2018-07-18 12:06:00 | -40.43 | False |
| EC_021 | cc8778d76e567b45082b7f52bce23095 | 1c68394e931a64f90ea236c5ea590300 | 2018-05-03 17:30:45 | 2018-04-23 18:22:46 | -239.13 | False |
| EC_021 | cc8778d76e567b45082b7f52bce23095 | de722cd6dad950a92b7d4f82673f8833 | 2018-04-26 17:30:45 | 2018-04-23 18:22:46 | -71.13 | False |
| EC_029 | b69321fb7d3000994c5a2b55c4f3cb01 | 4a3ca9315b744ce9f8e9374361493884 | 2017-12-07 20:24:40 | 2017-12-06 13:53:06 | -30.53 | False |
| EC_029 | b69321fb7d3000994c5a2b55c4f3cb01 | d20b021d3efdf267a402c402a48ea64b | 2017-12-07 20:24:40 | 2017-12-06 13:53:06 | -30.53 | False |
| EC_036 | 201797d3f567dc70cc5732ecf055e346 | 23613d49c3ac2bd302259e55c06c050c | 2018-03-23 18:31:28 | 2018-03-20 22:51:45 | -67.66 | False |
| EC_036 | 201797d3f567dc70cc5732ecf055e346 | 95f83f51203c626648c875dd41874c7f | 2018-03-23 18:31:28 | 2018-03-20 22:51:45 | -67.66 | False |
| EC_041 | 614bc59c7d5e038587336616e3198e33 | 30a2f535bb48308f991d0b9ad4a8c4bb | 2018-01-05 17:27:24 | 2018-01-02 17:33:15 | -71.9 | False |
| EC_041 | 614bc59c7d5e038587336616e3198e33 | 7e3f87d16fb353f408d467e74fbd8014 | 2018-01-05 17:27:24 | 2018-01-02 17:33:15 | -71.9 | False |
| EC_044 | a833e4af2b4c893929b9f3adce3ecbeb | 2b3b9ce054da76a7428df143a567b156 | 2018-08-22 11:30:07 | 2018-08-21 10:41:00 | -24.82 | False |
| EC_044 | a833e4af2b4c893929b9f3adce3ecbeb | 624f4ece8da4aafb77699233d480f8ef | 2018-08-27 11:30:07 | 2018-08-21 10:41:00 | -144.82 | False |
| EC_045 | fe64170e936bc5f6a6a41def260984b9 | 0241d4d5d36f10f80c644447315af0bd | 2018-05-04 17:30:27 | 2018-05-02 14:24:00 | -51.11 | False |
| EC_045 | fe64170e936bc5f6a6a41def260984b9 | da8622b14eb17ae2831f4ac5b9dab84a | 2018-05-04 17:30:27 | 2018-05-02 14:24:00 | -51.11 | False |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | 1900267e848ceeba8fa32d80c1a5f5a8 | 2017-10-26 18:35:04 | 2017-10-23 13:54:14 | -76.68 | False |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | 41b39e28db005d9731d9d485a83b4c38 | 2017-10-26 18:35:04 | 2017-10-23 13:54:14 | -76.68 | False |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | d2374cbcbb3ca4ab1086534108cc3ab7 | 2017-10-26 18:35:04 | 2017-10-23 13:54:14 | -76.68 | False |
| EC_050 | 370098d35ccd8a2af86b57c81ac7d24f | 55dedd83e501d8248880557d9073cbfd | 2018-08-22 13:49:40 | 2018-08-20 15:06:00 | -46.73 | False |
| EC_050 | 370098d35ccd8a2af86b57c81ac7d24f | b90e891671cffd9557f33a97dc523645 | 2018-08-22 13:49:40 | 2018-08-20 15:06:00 | -46.73 | False |

### 2.10 — 2.14. Phân loại primary_issue theo thứ tự ưu tiên EC_POLICY_V2

**2.10 late_delivery_seller** — 10 case: EC_002, EC_006, EC_013, EC_019, EC_020, EC_032, EC_039, EC_042, EC_046, EC_048
**2.11 late_delivery_logistics** — 10 case: EC_003, EC_005, EC_007, EC_014, EC_016, EC_017, EC_023, EC_027, EC_037, EC_040
**2.12a canceled_order_paid** — 8 case: EC_004, EC_009, EC_011, EC_024, EC_026, EC_028, EC_030, EC_047
**2.12b unavailable_order_paid** — 6 case: EC_012, EC_031, EC_033, EC_034, EC_035, EC_043
**2.13 valid_split_payment** — 8 case: EC_008, EC_010, EC_015, EC_022, EC_029, EC_036, EC_041, EC_049
**2.14 unsupported_late_claim** — 8 case: EC_001, EC_018, EC_021, EC_025, EC_038, EC_044, EC_045, EC_050

Chi tiết case canceled_order_paid / unavailable_order_paid (case_id, order_status, payment_total_brl):
| case_id | order_status | payment_total_brl |
|---|---|---|
| EC_004 | canceled | 290.16 |
| EC_009 | canceled | 144.3 |
| EC_011 | canceled | 127.12 |
| EC_024 | canceled | 333.62 |
| EC_026 | canceled | 670.04 |
| EC_028 | canceled | 242.62 |
| EC_030 | canceled | 81.48 |
| EC_047 | canceled | 79.56 |
| EC_012 | unavailable | 226.23 |
| EC_031 | unavailable | 138.92 |
| EC_033 | unavailable | 35.96 |
| EC_034 | unavailable | 85.14 |
| EC_035 | unavailable | 132.37 |
| EC_043 | unavailable | 18.37 |

### 2.15. Tổng kiểm tra 2.10+2.11+2.12+2.13+2.14 = 50?
**Tổng số case được phân vào 1 trong 6 nhánh: 50 / 50.**

**KẾT LUẬN: KHỚP ĐỦ 50/50.** Không có case nào lọt khỏi 6 nhánh luật nghiệp vụ khi áp dụng đúng thứ tự ưu tiên (canceled_order_paid > unavailable_order_paid > late_delivery_seller > late_delivery_logistics > valid_split_payment > unsupported_late_claim).

Bảng phân loại chi tiết đầy đủ 50 case (order_status, delivered_late, any_seller_late, item/payment_count, reconciled → primary_issue):

| case_id | order_id | order_status | delivered_late | any_seller_late | item_count | payment_count | reconciled | primary_issue |
|---|---|---|---|---|---|---|---|---|
| EC_001 | 9b75cdaf2d85857ef023980e15d01546 | delivered | False | False | 2 | 1 | True | unsupported_late_claim |
| EC_002 | eb09635680fadffb33358e40b05c9029 | delivered | True | True | 1 | 2 | True | late_delivery_seller |
| EC_003 | 6c1798a95735e69db81fe92f8c40bdb4 | delivered | True | False | 2 | 1 | True | late_delivery_logistics |
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | canceled | False | False | 2 | 1 | True | canceled_order_paid |
| EC_005 | 3a20bcc250e5404ca717dfa90e8a9c05 | delivered | True | False | 2 | 1 | True | late_delivery_logistics |
| EC_006 | 0e4a4de1d15b6df8d4335fb2db61667a | delivered | True | True | 4 | 1 | True | late_delivery_seller |
| EC_007 | cf788ee4258fde5130bb5651bda63918 | delivered | True | False | 2 | 1 | True | late_delivery_logistics |
| EC_008 | 23c312ca9f0242a48a95e5643bee2645 | delivered | False | False | 2 | 2 | True | valid_split_payment |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | canceled | False | False | 5 | 1 | True | canceled_order_paid |
| EC_010 | 919baca007d9525b6668c18f79a33197 | delivered | False | False | 2 | 2 | True | valid_split_payment |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | canceled | False | False | 4 | 1 | True | canceled_order_paid |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | unavailable | False | False | 0 | 1 | None | unavailable_order_paid |
| EC_013 | 97e8d3eb8f48e3610beed991e5f32296 | delivered | True | True | 2 | 2 | True | late_delivery_seller |
| EC_014 | f938fa004452c776198a593e5fb9056d | delivered | True | False | 3 | 1 | True | late_delivery_logistics |
| EC_015 | ccec592b58e122dc2bfc2305152d9603 | delivered | False | False | 2 | 4 | True | valid_split_payment |
| EC_016 | 9c9353e8fd52f68f8442e580b5f2bba6 | delivered | True | False | 1 | 3 | True | late_delivery_logistics |
| EC_017 | 3c5939ce763419f5942f27acffd072e6 | delivered | True | False | 3 | 1 | True | late_delivery_logistics |
| EC_018 | f396e1280028fa9c8c83111abee5f2e9 | delivered | False | False | 2 | 1 | True | unsupported_late_claim |
| EC_019 | a4e90af1c84c4455c7c4c65293ae2c78 | delivered | True | True | 2 | 1 | True | late_delivery_seller |
| EC_020 | 4f3f48cbedce0c316c688af6fc7e9c56 | delivered | True | True | 3 | 1 | True | late_delivery_seller |
| EC_021 | cc8778d76e567b45082b7f52bce23095 | delivered | False | False | 2 | 1 | True | unsupported_late_claim |
| EC_022 | ca0400dec2c292340c373e63b1c2c597 | delivered | False | False | 4 | 2 | True | valid_split_payment |
| EC_023 | 9d0516ad96d793d308cec3c5929ed649 | delivered | True | False | 2 | 1 | True | late_delivery_logistics |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | canceled | False | False | 2 | 1 | True | canceled_order_paid |
| EC_025 | 4cf6a6de996beb9d4b190c7983be98d9 | delivered | False | False | 2 | 1 | True | unsupported_late_claim |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | canceled | False | False | 2 | 1 | True | canceled_order_paid |
| EC_027 | 9a71f055d972d1ebacec9df7376ff1e3 | delivered | True | False | 2 | 1 | True | late_delivery_logistics |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | canceled | False | False | 2 | 1 | True | canceled_order_paid |
| EC_029 | b69321fb7d3000994c5a2b55c4f3cb01 | delivered | False | False | 2 | 2 | True | valid_split_payment |
| EC_030 | 676e40056867189a1b3599f3e646f421 | canceled | False | False | 2 | 1 | True | canceled_order_paid |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | unavailable | False | False | 0 | 1 | None | unavailable_order_paid |
| EC_032 | d3782eb2976abf986175941c51364aab | delivered | True | True | 2 | 1 | True | late_delivery_seller |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | unavailable | False | False | 0 | 1 | None | unavailable_order_paid |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | unavailable | False | False | 0 | 1 | None | unavailable_order_paid |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | unavailable | False | False | 0 | 1 | None | unavailable_order_paid |
| EC_036 | 201797d3f567dc70cc5732ecf055e346 | delivered | False | False | 2 | 2 | True | valid_split_payment |
| EC_037 | 9f5bd892aa4c461b116e5c163f16b40a | delivered | True | False | 2 | 1 | True | late_delivery_logistics |
| EC_038 | efcd8852328a37fca811747c09c6fb69 | delivered | False | False | 2 | 1 | True | unsupported_late_claim |
| EC_039 | 8ac5066a163c60c1ae9bf17200df3dd1 | delivered | True | True | 2 | 1 | True | late_delivery_seller |
| EC_040 | 992cbe3e064cd39f9ccde60a29ffcd3c | delivered | True | False | 2 | 1 | True | late_delivery_logistics |
| EC_041 | 614bc59c7d5e038587336616e3198e33 | delivered | False | False | 2 | 2 | True | valid_split_payment |
| EC_042 | 0c65eb5a1415db7a20dfc869c9277e7a | delivered | True | True | 1 | 3 | True | late_delivery_seller |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | unavailable | False | False | 0 | 1 | None | unavailable_order_paid |
| EC_044 | a833e4af2b4c893929b9f3adce3ecbeb | delivered | False | False | 2 | 1 | True | unsupported_late_claim |
| EC_045 | fe64170e936bc5f6a6a41def260984b9 | delivered | False | False | 2 | 1 | True | unsupported_late_claim |
| EC_046 | 0e3ec3c17b64c6cc7bc01bba21e7afdf | delivered | True | True | 2 | 2 | True | late_delivery_seller |
| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | canceled | False | False | 1 | 1 | True | canceled_order_paid |
| EC_048 | b8ed89bd3f1fe72244f0f616acdc7da1 | delivered | True | True | 3 | 1 | True | late_delivery_seller |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | delivered | False | False | 3 | 2 | True | valid_split_payment |
| EC_050 | 370098d35ccd8a2af86b57c81ac7d24f | delivered | False | False | 2 | 1 | True | unsupported_late_claim |

---

## PHẦN 3 — SECONDARY ISSUES VÀ CUSTOMER/PRODUCT CONTEXT

### 3.1. Bảng 5 secondary issues (50 dòng)

| case_id | order_id | multi_item_order | multi_seller_order | split_payment | repeat_customer | multiple_categories |
|---|---|---|---|---|---|---|
| EC_001 | 9b75cdaf2d85857ef023980e15d01546 | True | False | False | True | False |
| EC_002 | eb09635680fadffb33358e40b05c9029 | False | False | True | True | False |
| EC_003 | 6c1798a95735e69db81fe92f8c40bdb4 | True | False | False | True | False |
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | True | False | False | False | False |
| EC_005 | 3a20bcc250e5404ca717dfa90e8a9c05 | True | True | False | False | False |
| EC_006 | 0e4a4de1d15b6df8d4335fb2db61667a | True | False | False | True | False |
| EC_007 | cf788ee4258fde5130bb5651bda63918 | True | True | False | False | True |
| EC_008 | 23c312ca9f0242a48a95e5643bee2645 | True | True | True | False | False |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | True | False | False | False | False |
| EC_010 | 919baca007d9525b6668c18f79a33197 | True | True | True | False | False |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | True | False | False | False | False |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | False | False | False | True | False |
| EC_013 | 97e8d3eb8f48e3610beed991e5f32296 | True | False | True | False | False |
| EC_014 | f938fa004452c776198a593e5fb9056d | True | False | False | True | False |
| EC_015 | ccec592b58e122dc2bfc2305152d9603 | True | True | True | False | False |
| EC_016 | 9c9353e8fd52f68f8442e580b5f2bba6 | False | False | True | True | False |
| EC_017 | 3c5939ce763419f5942f27acffd072e6 | True | False | False | True | False |
| EC_018 | f396e1280028fa9c8c83111abee5f2e9 | True | True | False | False | False |
| EC_019 | a4e90af1c84c4455c7c4c65293ae2c78 | True | False | False | True | False |
| EC_020 | 4f3f48cbedce0c316c688af6fc7e9c56 | True | False | False | True | False |
| EC_021 | cc8778d76e567b45082b7f52bce23095 | True | True | False | False | False |
| EC_022 | ca0400dec2c292340c373e63b1c2c597 | True | False | True | True | False |
| EC_023 | 9d0516ad96d793d308cec3c5929ed649 | True | False | False | True | False |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | True | False | False | False | False |
| EC_025 | 4cf6a6de996beb9d4b190c7983be98d9 | True | False | False | True | False |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | True | False | False | False | False |
| EC_027 | 9a71f055d972d1ebacec9df7376ff1e3 | True | False | False | True | False |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | True | False | False | False | False |
| EC_029 | b69321fb7d3000994c5a2b55c4f3cb01 | True | True | True | True | True |
| EC_030 | 676e40056867189a1b3599f3e646f421 | True | False | False | False | False |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | False | False | False | True | False |
| EC_032 | d3782eb2976abf986175941c51364aab | True | False | False | False | True |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | False | False | False | True | False |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | False | False | False | True | False |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | False | False | False | True | False |
| EC_036 | 201797d3f567dc70cc5732ecf055e346 | True | True | True | False | False |
| EC_037 | 9f5bd892aa4c461b116e5c163f16b40a | True | False | False | True | False |
| EC_038 | efcd8852328a37fca811747c09c6fb69 | True | False | False | True | False |
| EC_039 | 8ac5066a163c60c1ae9bf17200df3dd1 | True | False | False | True | False |
| EC_040 | 992cbe3e064cd39f9ccde60a29ffcd3c | True | False | False | False | True |
| EC_041 | 614bc59c7d5e038587336616e3198e33 | True | True | True | False | False |
| EC_042 | 0c65eb5a1415db7a20dfc869c9277e7a | False | False | True | True | False |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | False | False | False | True | False |
| EC_044 | a833e4af2b4c893929b9f3adce3ecbeb | True | True | False | False | False |
| EC_045 | fe64170e936bc5f6a6a41def260984b9 | True | True | False | False | True |
| EC_046 | 0e3ec3c17b64c6cc7bc01bba21e7afdf | True | False | True | False | False |
| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | False | False | False | True | False |
| EC_048 | b8ed89bd3f1fe72244f0f616acdc7da1 | True | False | False | True | False |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | True | True | True | False | False |
| EC_050 | 370098d35ccd8a2af86b57c81ac7d24f | True | True | False | False | True |

### 3.2. repeat_customer = true — related_order_ids
Số case repeat_customer=true: **26**

Case có > 5 related order (vượt giới hạn max 5): **0**

**EC_001 / order `9b75cdaf2d85857ef023980e15d01546`** — customer_unique_id=`bbf65e7823171a84e70a495dd6c34ceb`, related_count=1
  - 65bbd0719855fe808bb19f62dfa9f42c (purchased_at 2017-08-19 18:48:58)
**EC_002 / order `eb09635680fadffb33358e40b05c9029`** — customer_unique_id=`ef3b6ab8a1704ead096adbcdee78284b`, related_count=1
  - d4b3b00396bf3d72f49b2e06219f385e (purchased_at 2017-12-05 09:51:41)
**EC_003 / order `6c1798a95735e69db81fe92f8c40bdb4`** — customer_unique_id=`02168ea18740a0fdaaa15f11bebba5db`, related_count=1
  - 9cf677fc6e42f8256b310109fe5f2333 (purchased_at 2017-10-09 22:05:59)
**EC_006 / order `0e4a4de1d15b6df8d4335fb2db61667a`** — customer_unique_id=`85189d642c11e7090cb2f72fed68ea42`, related_count=1
  - af7de7cc75eb2f7d0eff2e383eccf083 (purchased_at 2018-02-28 12:41:29)
**EC_012 / order `73628c6d02ed8f6134d9752cd7b83c2a`** — customer_unique_id=`0a5fab743da859b3f10a409bbb132a5a`, related_count=1
  - dee008fbad3f3868874dd10ab5977b88 (purchased_at 2017-03-06 20:16:46)
**EC_014 / order `f938fa004452c776198a593e5fb9056d`** — customer_unique_id=`b08b68bac767c3269e827f822d308182`, related_count=1
  - c53b15af645d91a057ddba9d0e1f21c7 (purchased_at 2018-02-18 20:42:53)
**EC_016 / order `9c9353e8fd52f68f8442e580b5f2bba6`** — customer_unique_id=`7b08fc11e1aacd85ef2845c12a9ddb81`, related_count=1
  - 4c8eac76de32572cebc64aca0f263e2a (purchased_at 2018-02-27 21:30:28)
**EC_017 / order `3c5939ce763419f5942f27acffd072e6`** — customer_unique_id=`3d50a44231c2a153219cef76ee3e445d`, related_count=1
  - fdaf98feac227eb978d8f33f36e0231d (purchased_at 2017-04-19 10:20:51)
**EC_019 / order `a4e90af1c84c4455c7c4c65293ae2c78`** — customer_unique_id=`e3301490c373db9263c15a73172d0c6f`, related_count=2
  - c7c28a159a907d1d0ff580856daffa72 (purchased_at 2017-04-20 11:56:40)
  - 3ce16e50c1842ad30631811796a31afc (purchased_at 2017-03-29 16:12:13)
**EC_020 / order `4f3f48cbedce0c316c688af6fc7e9c56`** — customer_unique_id=`0dc81b520ef7db9cb44bb075e129dcf8`, related_count=1
  - 1fc147ecded099d8acf876cfaf66f731 (purchased_at 2018-06-18 11:55:25)
**EC_022 / order `ca0400dec2c292340c373e63b1c2c597`** — customer_unique_id=`0aadc1d26d1c8b88a52c39a533ccea93`, related_count=1
  - 7aa62957446715905f98f714be58f580 (purchased_at 2017-04-11 10:52:50)
**EC_023 / order `9d0516ad96d793d308cec3c5929ed649`** — customer_unique_id=`e11a1b428e150830944b665cb6b2d5da`, related_count=1
  - 1534abac962760cbb058568f7dffc105 (purchased_at 2017-10-26 22:24:13)
**EC_025 / order `4cf6a6de996beb9d4b190c7983be98d9`** — customer_unique_id=`4b979b432abe14a88cd0cde893952677`, related_count=1
  - 4e3cf72d676f793f15859c9ae34be2ad (purchased_at 2017-09-05 13:32:39)
**EC_027 / order `9a71f055d972d1ebacec9df7376ff1e3`** — customer_unique_id=`3f1ae9854823f7c0a8027bd994b2ce64`, related_count=1
  - 9165d656c399c6eac7a6a00dd6e02e7f (purchased_at 2018-04-03 17:00:04)
**EC_029 / order `b69321fb7d3000994c5a2b55c4f3cb01`** — customer_unique_id=`19f8fcd23ed70e29220a6a2f13ecd911`, related_count=1
  - 9a43b717c408493ff788aeb5d11d0684 (purchased_at 2017-11-02 20:28:53)
**EC_031 / order `72fa449394ed9dc9093819f93ca563af`** — customer_unique_id=`af51e8dd1c30737ba2dd0ece8cfa294d`, related_count=1
  - b6b73b9c0cab8ac7a2b02a49623d4cfe (purchased_at 2017-07-04 13:25:07)
**EC_033 / order `edefc0fa09c98cc491e9d2cf95ee4a5f`** — customer_unique_id=`f019bdb8008924769fe88319cddedda9`, related_count=1
  - b345a3528956237e1d8907b94d5e5829 (purchased_at 2018-02-28 12:07:29)
**EC_034 / order `b210c676cae65f95f7e08a49d195e1a1`** — customer_unique_id=`ec9c7ebb2a345ccd42c46b94ecb4d319`, related_count=1
  - 0b1e73fa546894ad7310916b480de067 (purchased_at 2017-01-11 11:21:23)
**EC_035 / order `ae443cb420061bab1f2c5e3ad279fde8`** — customer_unique_id=`6e14116d3471123fcf057c203fd7e801`, related_count=1
  - f442020e13b718d40746ce039d97b4c2 (purchased_at 2018-01-04 15:29:14)
**EC_037 / order `9f5bd892aa4c461b116e5c163f16b40a`** — customer_unique_id=`317f563ca3576550955f39a346b15be5`, related_count=1
  - 074054ad3d2e5ee3fc6f098d06f321f9 (purchased_at 2018-01-23 23:24:25)
**EC_038 / order `efcd8852328a37fca811747c09c6fb69`** — customer_unique_id=`9b7fcfa05fb6f8b88fea3d74a6ba77d6`, related_count=1
  - 44d14514a06127f72cd96745ed0eed21 (purchased_at 2018-07-08 08:30:55)
**EC_039 / order `8ac5066a163c60c1ae9bf17200df3dd1`** — customer_unique_id=`bce006e903be688f122a39f45b210090`, related_count=1
  - 6af5d028aa14031c4afa3b5dd2d427ab (purchased_at 2018-05-11 13:24:45)
**EC_042 / order `0c65eb5a1415db7a20dfc869c9277e7a`** — customer_unique_id=`53c84ac43bbfafb7a6b5d9076ab423c7`, related_count=1
  - 765d8e5f6a9d496c895d21bb271ff1e8 (purchased_at 2017-08-23 11:48:44)
**EC_043 / order `e58fb7bfd033514475ab0883ded704f4`** — customer_unique_id=`8cda74bcb48b709a90e5441e19b1d759`, related_count=1
  - ceb533871105f7cda81fafc19e1ee38e (purchased_at 2017-10-20 07:33:11)
**EC_047 / order `2cfc79d9582e9135c0a9b61fa60e6b21`** — customer_unique_id=`0058f300f57d7b93c477a131a59b36c3`, related_count=1
  - 81a93b2fa39e104b865b2bc471c16008 (purchased_at 2018-03-22 18:09:41)
**EC_048 / order `b8ed89bd3f1fe72244f0f616acdc7da1`** — customer_unique_id=`0abee71cd257861a0944e2a81cea4a50`, related_count=1
  - ed7cabc96de8c36774b894e98aa73dc2 (purchased_at 2017-03-12 09:38:04)

### 3.3. Category (English) của từng item, join products.csv + translation

Số item có category_en = NULL (product_id không tìm thấy trong products.csv HOẶC category không có trong bảng dịch): **0**

**EC_001 / order `9b75cdaf2d85857ef023980e15d01546`**
  - product_id=0a4f9f421af66d2ea061fbb8883419f7, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
  - product_id=43b54d1fc56ff394092a3dff6be2d39f, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
**EC_002 / order `eb09635680fadffb33358e40b05c9029`**
  - product_id=f114a4c35d2bb55ae4ad3c35975fc5e5, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
**EC_003 / order `6c1798a95735e69db81fe92f8c40bdb4`**
  - product_id=f646af315b0f3a597f69213537ca2199, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
  - product_id=f646af315b0f3a597f69213537ca2199, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
**EC_004 / order `5d9c5817e278892b7498d90bfa28ade8`**
  - product_id=f6dc856631040b5a7843b14a94b09b96, category_pt=pet_shop, category_en=pet_shop, found_in_products=True
  - product_id=f6dc856631040b5a7843b14a94b09b96, category_pt=pet_shop, category_en=pet_shop, found_in_products=True
**EC_005 / order `3a20bcc250e5404ca717dfa90e8a9c05`**
  - product_id=5b2b72f58d212a6e4733884ef0ece564, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=c686d4fd1e845efd1b98db8220f0af3b, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
**EC_006 / order `0e4a4de1d15b6df8d4335fb2db61667a`**
  - product_id=ad4b5def91ac7c575dbdf65b5be311f4, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
  - product_id=ad4b5def91ac7c575dbdf65b5be311f4, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
  - product_id=ad4b5def91ac7c575dbdf65b5be311f4, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
  - product_id=ad4b5def91ac7c575dbdf65b5be311f4, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
**EC_007 / order `cf788ee4258fde5130bb5651bda63918`**
  - product_id=a4fa3b8fa5953b0bd18bf4e0b4de499d, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=a0b7d5a992ccda646f2d34e418fff5a0, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
**EC_008 / order `23c312ca9f0242a48a95e5643bee2645`**
  - product_id=6ab41d7f15e7af9d6c7cd912055acc1a, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=c1c1d3afbe6a5ab7a534f7ea20e09b8e, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
**EC_009 / order `6683aa4f73f7869ec65ebeeef53f700b`**
  - product_id=c3a52053718435a35e070b991ff546ec, category_pt=utilidades_domesticas, category_en=housewares, found_in_products=True
  - product_id=c3a52053718435a35e070b991ff546ec, category_pt=utilidades_domesticas, category_en=housewares, found_in_products=True
  - product_id=c3a52053718435a35e070b991ff546ec, category_pt=utilidades_domesticas, category_en=housewares, found_in_products=True
  - product_id=c3a52053718435a35e070b991ff546ec, category_pt=utilidades_domesticas, category_en=housewares, found_in_products=True
  - product_id=c3a52053718435a35e070b991ff546ec, category_pt=utilidades_domesticas, category_en=housewares, found_in_products=True
**EC_010 / order `919baca007d9525b6668c18f79a33197`**
  - product_id=81fa3a54b696e8510a2f5cd69b29337d, category_pt=relogios_presentes, category_en=watches_gifts, found_in_products=True
  - product_id=e0d64dcfaa3b6db5c54ca298ae101d05, category_pt=relogios_presentes, category_en=watches_gifts, found_in_products=True
**EC_011 / order `113e41a438f06ffae6d1857e01d60c45`**
  - product_id=59c6d60f81179f563785a48de25532b9, category_pt=instrumentos_musicais, category_en=musical_instruments, found_in_products=True
  - product_id=59c6d60f81179f563785a48de25532b9, category_pt=instrumentos_musicais, category_en=musical_instruments, found_in_products=True
  - product_id=59c6d60f81179f563785a48de25532b9, category_pt=instrumentos_musicais, category_en=musical_instruments, found_in_products=True
  - product_id=59c6d60f81179f563785a48de25532b9, category_pt=instrumentos_musicais, category_en=musical_instruments, found_in_products=True
**EC_013 / order `97e8d3eb8f48e3610beed991e5f32296`**
  - product_id=01bc2a3c12d6e588aecb54ffad194c13, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=ce066f4a83649651549d717c9b566816, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
**EC_014 / order `f938fa004452c776198a593e5fb9056d`**
  - product_id=727a46f0b58a9ef165af9f7ebcfebfa9, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=727a46f0b58a9ef165af9f7ebcfebfa9, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=727a46f0b58a9ef165af9f7ebcfebfa9, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
**EC_015 / order `ccec592b58e122dc2bfc2305152d9603`**
  - product_id=9c6d5d4aaea6884ee19112567691a1da, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=11a10f5773a7da9fb352dfe9e119803b, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
**EC_016 / order `9c9353e8fd52f68f8442e580b5f2bba6`**
  - product_id=6d1d611877ca6fe8901e27ea00df988b, category_pt=brinquedos, category_en=toys, found_in_products=True
**EC_017 / order `3c5939ce763419f5942f27acffd072e6`**
  - product_id=4439198baadf8e8dcb009f990091179e, category_pt=brinquedos, category_en=toys, found_in_products=True
  - product_id=4439198baadf8e8dcb009f990091179e, category_pt=brinquedos, category_en=toys, found_in_products=True
  - product_id=4439198baadf8e8dcb009f990091179e, category_pt=brinquedos, category_en=toys, found_in_products=True
**EC_018 / order `f396e1280028fa9c8c83111abee5f2e9`**
  - product_id=6cdd53843498f92890544667809f1595, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
  - product_id=9b1954fdd0f9b4ef4ee2d267ac9de4bd, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
**EC_019 / order `a4e90af1c84c4455c7c4c65293ae2c78`**
  - product_id=f4d18451e6c35980e6898e36dfd6fb55, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=f4d18451e6c35980e6898e36dfd6fb55, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
**EC_020 / order `4f3f48cbedce0c316c688af6fc7e9c56`**
  - product_id=3eef0cb94ba82de806bb30ab743c7655, category_pt=moveis_escritorio, category_en=office_furniture, found_in_products=True
  - product_id=3eef0cb94ba82de806bb30ab743c7655, category_pt=moveis_escritorio, category_en=office_furniture, found_in_products=True
  - product_id=3eef0cb94ba82de806bb30ab743c7655, category_pt=moveis_escritorio, category_en=office_furniture, found_in_products=True
**EC_021 / order `cc8778d76e567b45082b7f52bce23095`**
  - product_id=909b87db6cb3a7ab26bd03cc59860136, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
  - product_id=a1a97164f38cfb98511eb68e6b40ad94, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
**EC_022 / order `ca0400dec2c292340c373e63b1c2c597`**
  - product_id=42bf9ee410b1247f0223626107834b87, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=42bf9ee410b1247f0223626107834b87, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=42bf9ee410b1247f0223626107834b87, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=42bf9ee410b1247f0223626107834b87, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
**EC_023 / order `9d0516ad96d793d308cec3c5929ed649`**
  - product_id=c4baedd846ed09b85f78a781b522f126, category_pt=ferramentas_jardim, category_en=garden_tools, found_in_products=True
  - product_id=c4baedd846ed09b85f78a781b522f126, category_pt=ferramentas_jardim, category_en=garden_tools, found_in_products=True
**EC_024 / order `6560fb10610771449cb0463c5ba12199`**
  - product_id=dc2410804cf782c5d87dbcd201b74e9b, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
  - product_id=dc2410804cf782c5d87dbcd201b74e9b, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
**EC_025 / order `4cf6a6de996beb9d4b190c7983be98d9`**
  - product_id=0bcc3eeca39e1064258aa1e932269894, category_pt=ferramentas_jardim, category_en=garden_tools, found_in_products=True
  - product_id=0bcc3eeca39e1064258aa1e932269894, category_pt=ferramentas_jardim, category_en=garden_tools, found_in_products=True
**EC_026 / order `9b4fc5c379134e1329bd48641ba285e3`**
  - product_id=9f2597e311355defa12f1491420d40d5, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=9f2597e311355defa12f1491420d40d5, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
**EC_027 / order `9a71f055d972d1ebacec9df7376ff1e3`**
  - product_id=6c712952b8ef62f8d06a0314917400c8, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
  - product_id=6c712952b8ef62f8d06a0314917400c8, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
**EC_028 / order `1118f05e23d1a8082fa47f8a377de658`**
  - product_id=49f19939bc5c8639e06c36d3bf01ee98, category_pt=brinquedos, category_en=toys, found_in_products=True
  - product_id=49f19939bc5c8639e06c36d3bf01ee98, category_pt=brinquedos, category_en=toys, found_in_products=True
**EC_029 / order `b69321fb7d3000994c5a2b55c4f3cb01`**
  - product_id=b7605b5b483063d12bd90a772bff9d21, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=8adde8ed66e628e94f29b9832156ab08, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
**EC_030 / order `676e40056867189a1b3599f3e646f421`**
  - product_id=30a6a74ad9391b95bfc088f875ce8cfc, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=30a6a74ad9391b95bfc088f875ce8cfc, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
**EC_032 / order `d3782eb2976abf986175941c51364aab`**
  - product_id=a7906a8a69acf5b0cb256882e741896a, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True
  - product_id=197f7d1d3a8b0bf0c8f0394ff71b574b, category_pt=construcao_ferramentas_iluminacao, category_en=construction_tools_lights, found_in_products=True
**EC_036 / order `201797d3f567dc70cc5732ecf055e346`**
  - product_id=a0b7d5a992ccda646f2d34e418fff5a0, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
  - product_id=188d0b148e6d1c86faffe0d73c3f2dad, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
**EC_037 / order `9f5bd892aa4c461b116e5c163f16b40a`**
  - product_id=da6f9d8ce4950ad572b7b4fe7d7e6c90, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
  - product_id=da6f9d8ce4950ad572b7b4fe7d7e6c90, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
**EC_038 / order `efcd8852328a37fca811747c09c6fb69`**
  - product_id=cf8c83ef74f69705d1bec196473b1b45, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=cf8c83ef74f69705d1bec196473b1b45, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
**EC_039 / order `8ac5066a163c60c1ae9bf17200df3dd1`**
  - product_id=e53e557d5a159f5aa2c5e995dfdf244b, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
  - product_id=e53e557d5a159f5aa2c5e995dfdf244b, category_pt=informatica_acessorios, category_en=computers_accessories, found_in_products=True
**EC_040 / order `992cbe3e064cd39f9ccde60a29ffcd3c`**
  - product_id=fe4dece0c663ba4f1f9f2d04d3b93a97, category_pt=cool_stuff, category_en=cool_stuff, found_in_products=True
  - product_id=db7e6804f1a8206a7e51c9a741a09d9e, category_pt=brinquedos, category_en=toys, found_in_products=True
**EC_041 / order `614bc59c7d5e038587336616e3198e33`**
  - product_id=ac2075f88185bb528b66bfb7a5646369, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
  - product_id=f9f260f8a0d16df18bcc7248495d779c, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
**EC_042 / order `0c65eb5a1415db7a20dfc869c9277e7a`**
  - product_id=9388e84da6051e85eb86fc653c3aa64f, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
**EC_044 / order `a833e4af2b4c893929b9f3adce3ecbeb`**
  - product_id=9474f3c0da0c4fd0bdf88cf6ac1b5d04, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
  - product_id=817e1c2d22418c36386406ccacfa53e8, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
**EC_045 / order `fe64170e936bc5f6a6a41def260984b9`**
  - product_id=81b6c7c058add831803fcbba6dcc1df2, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=78efe838c04bbc568be034082200ac20, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
**EC_046 / order `0e3ec3c17b64c6cc7bc01bba21e7afdf`**
  - product_id=c857b96593773e940454e76efa8eabb3, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
  - product_id=c857b96593773e940454e76efa8eabb3, category_pt=moveis_decoracao, category_en=furniture_decor, found_in_products=True
**EC_047 / order `2cfc79d9582e9135c0a9b61fa60e6b21`**
  - product_id=6bd248f93425ceeb625a8a97e2404112, category_pt=papelaria, category_en=stationery, found_in_products=True
**EC_048 / order `b8ed89bd3f1fe72244f0f616acdc7da1`**
  - product_id=3e5201fe0d1ba474d9b90152c83c706c, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=4f88323d03ffaf090b8fb0116b33c95e, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=592962829d5a715304344e656e39108a, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
**EC_049 / order `7c29f6fa9efcbf410b4bbb9362b9f7c9`**
  - product_id=7cfb84c1323fb861a17478de42b1839f, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=b09790edda54333116f9cf1decc580a1, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
  - product_id=8b45810da2ef9860496d56f62435fc40, category_pt=cama_mesa_banho, category_en=bed_bath_table, found_in_products=True
**EC_050 / order `370098d35ccd8a2af86b57c81ac7d24f`**
  - product_id=2527d5ced6628c0e47d84293794bc208, category_pt=beleza_saude, category_en=health_beauty, found_in_products=True
  - product_id=02a0c276d5a252215b48269dea73a6e7, category_pt=esporte_lazer, category_en=sports_leisure, found_in_products=True

### 3.4. product_id orphan (không có trong products.csv)
Số item orphan: **0** — KHÔNG có product_id orphan trong 50 case

---

## PHẦN 4 — CHẤT LƯỢNG DỮ LIỆU CHUNG

### 4.1. Format timestamp orders.csv / order_items.csv
- Dòng orders.csv sai format `YYYY-MM-DD HH:MM:SS`: **0**
- Dòng order_items.csv (shipping_limit_date) sai format: **0**
Toàn bộ timestamp non-null trong 2 file này (kiểm tra full 99441 order rows + 112650 item rows) đều đúng format `YYYY-MM-DD HH:MM:SS`.

### 4.2. Giá trị unique payment_type trong 50 case
`['boleto', 'credit_card', 'voucher']`

### 4.3. freight_value = 0 hoặc NULL trong 50 case
Số dòng order_items thỏa: **0** — KHÔNG có dòng nào freight_value=0/NULL trong 50 case, mọi refund_freight đều > 0 khi áp dụng.

### 4.4. order_item_id có tăng liên tục từ 1 không
Order (trong 50 case) có order_item_id KHÔNG bắt đầu từ 1 hoặc không liên tục: **0** — toàn bộ order trong 50 case có order_item_id liên tục 1..N, an toàn để build evidence_id dạng item:<order_id>:<order_item_id>.
