# Data Reconnaissance Report V2 — K4 Day 09 (Vòng 2: Verify + Bổ sung)

## TÓM TẮT SAI LỆCH PHÁT HIỆN

### Về "mâu thuẫn EC_047" nêu trong yêu cầu vòng 2

**Đã xác minh trực tiếp từ CSV gốc: KHÔNG có mâu thuẫn này trong báo cáo vòng 1.**

Premise của yêu cầu vòng 2 mô tả rằng bảng 3.1 (vòng 1) ghi `repeat_customer = False` cho EC_047, trong khi bảng 3.2 lại liệt kê EC_047 có 1 related_order. Kiểm tra lại nguyên văn file `data_recon_report.md` (dòng có `| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | ... |` trong bảng mục 3.1) cho thấy giá trị `repeat_customer` ghi ở đó là **`True`**, không phải `False`. Bảng 3.1 và 3.2 vòng 1 đã KHỚP NHAU và khớp với dữ liệu gốc (xác minh lại ở phần 5 dưới đây). Premise nêu trong yêu cầu vòng 2 không đúng với nội dung file thực tế — có thể do đọc nhầm cột hoặc dựa trên bản nháp khác.

- customer_unique_id thật của order `2cfc79d9582e9135c0a9b61fa60e6b21` = `0058f300f57d7b93c477a131a59b36c3` — khớp 100% với giá trị đã ghi ở bảng 3.2 vòng 1.
- related_order thật: `81a93b2fa39e104b865b2bc471c16008` (purchased_at 2018-03-22 18:09:41) — khớp 100% với bảng 3.2 vòng 1.
- **Kết luận: giá trị ĐÚNG là `repeat_customer = True` cho EC_047, và đây cũng chính là giá trị đã có sẵn trong báo cáo vòng 1. Không cần sửa gì.**

### Kết quả rà soát chéo toàn diện (Phần 9)

Sau khi recompute độc lập toàn bộ 50 case cho: (a) tính nhất quán `valid_split_payment` vs payment_count/reconciled, (b) tính nhất quán `late_delivery_*` vs `delivered_late`, (c) seller-level handoff cho toàn bộ 10 case `late_delivery_seller` (bao gồm order 1-seller), (d) recompute lại cả 5 cột secondary issues cho 50 case — **KHÔNG phát hiện thêm bất kỳ mâu thuẫn/sai lệch nào khác** so với báo cáo vòng 1. Chi tiết số liệu:

- 9.1 (valid_split_payment inconsistency): **0 vi phạm**
- 9.2 (late_delivery_* mà delivered_late != True): **0 vi phạm**
- 9.3 (late_delivery_seller mà không seller nào late_handoff=True): **0 vi phạm**
- 9.4 (secondary issues 5 cột, recompute vs vòng 1): **0 case mismatch**
- 5.7 (repeat_customer, recompute toàn bộ 50 case vs vòng 1): **0 case mismatch**

**KẾT LUẬN CHUNG: Báo cáo vòng 1 (`data_recon_report.md` và `data_recon_raw.json`) là CHÍNH XÁC và NHẤT QUÁN nội bộ. Có thể tiếp tục dùng làm test fixture chính thức.** Phần bổ sung ở vòng 2 (sellers/products/geolocation/seller-handoff đầy đủ cho 10 case late_delivery_seller) được cung cấp thêm bên dưới và trong `data_recon_raw_v2.json`.

---

## PHẦN 5 — XÁC MINH CHI TIẾT EC_047

### 5.1. Dòng orders.csv của order `2cfc79d9582e9135c0a9b61fa60e6b21`
```
{
  "order_id": "2cfc79d9582e9135c0a9b61fa60e6b21",
  "customer_id": "f530197ea86ced9488a03d055e118ebf",
  "order_status": "canceled",
  "order_purchase_timestamp": "2018-02-19 17:11:34",
  "order_approved_at": "2018-02-19 17:20:52",
  "order_delivered_carrier_date": "2018-02-20 18:58:43",
  "order_delivered_customer_date": "",
  "order_estimated_delivery_date": "2018-03-15 00:00:00"
}
```

### 5.2. Dòng customers.csv join theo customer_id
```
{
  "customer_id": "f530197ea86ced9488a03d055e118ebf",
  "customer_unique_id": "0058f300f57d7b93c477a131a59b36c3",
  "customer_zip_code_prefix": "40731",
  "customer_city": "salvador",
  "customer_state": "BA"
}
```

### 5.3. Xác nhận customer_unique_id = `0058f300f57d7b93c477a131a59b36c3`
Khớp với giá trị đã ghi ở báo cáo vòng 1 mục 3.2: **True**

### 5.4. Toàn bộ customer_id có cùng customer_unique_id này
Số dòng: **2**
| customer_id | customer_unique_id | zip | city | state |
|---|---|---|---|---|
| 8ac44e9c15d396b8c3c7cbab0fff4536 | 0058f300f57d7b93c477a131a59b36c3 | 41370 | salvador | BA |
| f530197ea86ced9488a03d055e118ebf | 0058f300f57d7b93c477a131a59b36c3 | 40731 | salvador | BA |

### 5.5. order_id tương ứng với các customer_id khác (related_order_ids thật sự)
| order_id | order_status | order_purchase_timestamp |
|---|---|---|
| 81a93b2fa39e104b865b2bc471c16008 | delivered | 2018-03-22 18:09:41 |

### 5.6. Kết luận
- Giá trị (a) "False" nêu trong premise của yêu cầu vòng 2, cho bảng 3.1 vòng 1: **KHÔNG tồn tại trong file thực tế** — bảng 3.1 vòng 1 thực ghi `True`.
- Giá trị (b) "related_count=1, order 81a93b2fa39e104b865b2bc471c16008" ở bảng 3.2 vòng 1: **ĐÚNG**, khớp 100% với dữ liệu gốc.
- Không xác định được nguyên nhân kỹ thuật vì không có lỗi — số liệu vòng 1 vốn đã đúng và nhất quán giữa 2 bảng.

### 5.7. Đối chiếu lại repeat_customer cho toàn bộ 50 case (vòng 2 recompute vs vòng 1)

| case_id | order_id | repeat_customer (v2 recompute) | repeat_customer (v1 report) | MATCH/MISMATCH |
|---|---|---|---|---|
| EC_001 | 9b75cdaf2d85857ef023980e15d01546 | True | True | MATCH |
| EC_002 | eb09635680fadffb33358e40b05c9029 | True | True | MATCH |
| EC_003 | 6c1798a95735e69db81fe92f8c40bdb4 | True | True | MATCH |
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | False | False | MATCH |
| EC_005 | 3a20bcc250e5404ca717dfa90e8a9c05 | False | False | MATCH |
| EC_006 | 0e4a4de1d15b6df8d4335fb2db61667a | True | True | MATCH |
| EC_007 | cf788ee4258fde5130bb5651bda63918 | False | False | MATCH |
| EC_008 | 23c312ca9f0242a48a95e5643bee2645 | False | False | MATCH |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | False | False | MATCH |
| EC_010 | 919baca007d9525b6668c18f79a33197 | False | False | MATCH |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | False | False | MATCH |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | True | True | MATCH |
| EC_013 | 97e8d3eb8f48e3610beed991e5f32296 | False | False | MATCH |
| EC_014 | f938fa004452c776198a593e5fb9056d | True | True | MATCH |
| EC_015 | ccec592b58e122dc2bfc2305152d9603 | False | False | MATCH |
| EC_016 | 9c9353e8fd52f68f8442e580b5f2bba6 | True | True | MATCH |
| EC_017 | 3c5939ce763419f5942f27acffd072e6 | True | True | MATCH |
| EC_018 | f396e1280028fa9c8c83111abee5f2e9 | False | False | MATCH |
| EC_019 | a4e90af1c84c4455c7c4c65293ae2c78 | True | True | MATCH |
| EC_020 | 4f3f48cbedce0c316c688af6fc7e9c56 | True | True | MATCH |
| EC_021 | cc8778d76e567b45082b7f52bce23095 | False | False | MATCH |
| EC_022 | ca0400dec2c292340c373e63b1c2c597 | True | True | MATCH |
| EC_023 | 9d0516ad96d793d308cec3c5929ed649 | True | True | MATCH |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | False | False | MATCH |
| EC_025 | 4cf6a6de996beb9d4b190c7983be98d9 | True | True | MATCH |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | False | False | MATCH |
| EC_027 | 9a71f055d972d1ebacec9df7376ff1e3 | True | True | MATCH |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | False | False | MATCH |
| EC_029 | b69321fb7d3000994c5a2b55c4f3cb01 | True | True | MATCH |
| EC_030 | 676e40056867189a1b3599f3e646f421 | False | False | MATCH |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | True | True | MATCH |
| EC_032 | d3782eb2976abf986175941c51364aab | False | False | MATCH |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | True | True | MATCH |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | True | True | MATCH |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | True | True | MATCH |
| EC_036 | 201797d3f567dc70cc5732ecf055e346 | False | False | MATCH |
| EC_037 | 9f5bd892aa4c461b116e5c163f16b40a | True | True | MATCH |
| EC_038 | efcd8852328a37fca811747c09c6fb69 | True | True | MATCH |
| EC_039 | 8ac5066a163c60c1ae9bf17200df3dd1 | True | True | MATCH |
| EC_040 | 992cbe3e064cd39f9ccde60a29ffcd3c | False | False | MATCH |
| EC_041 | 614bc59c7d5e038587336616e3198e33 | False | False | MATCH |
| EC_042 | 0c65eb5a1415db7a20dfc869c9277e7a | True | True | MATCH |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | True | True | MATCH |
| EC_044 | a833e4af2b4c893929b9f3adce3ecbeb | False | False | MATCH |
| EC_045 | fe64170e936bc5f6a6a41def260984b9 | False | False | MATCH |
| EC_046 | 0e3ec3c17b64c6cc7bc01bba21e7afdf | False | False | MATCH |
| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | True | True | MATCH |
| EC_048 | b8ed89bd3f1fe72244f0f616acdc7da1 | True | True | MATCH |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | False | False | MATCH |
| EC_050 | 370098d35ccd8a2af86b57c81ac7d24f | False | False | MATCH |

**KHÔNG có case nào khác EC_047 (và cả EC_047) bị MISMATCH. Toàn bộ 50/50 case khớp giữa vòng 1 và vòng 2.**

---

## PHẦN 6 — BỔ SUNG KHẢO SÁT sellers.csv

### 6.1. Chi tiết seller cho toàn bộ seller_id xuất hiện trong 50 case
Tổng số seller_id distinct: **54**
| seller_id | seller_zip_code_prefix | seller_city | seller_state |
|---|---|---|---|
| 0241d4d5d36f10f80c644447315af0bd | 80330 | curitiba | PR |
| 1900267e848ceeba8fa32d80c1a5f5a8 | 14940 | ibitinga | SP |
| 1c68394e931a64f90ea236c5ea590300 | 87114 | sarandi | PR |
| 1f50f920176fa81dab994f9023523100 | 15025 | sao jose do rio preto | SP |
| 23613d49c3ac2bd302259e55c06c050c | 13660 | porto ferreira | SP |
| 2b3b9ce054da76a7428df143a567b156 | 03572 | sao paulo | SP |
| 30a2f535bb48308f991d0b9ad4a8c4bb | 13457 | santa barbara d'oeste | SP |
| 340636a908b13bbe0f4fb63fbe1d0c03 | 12240 | sao jose dos campos | SP |
| 38e679b9e0064cd94c6f035707344dae | 86010 | londrina | PR |
| 3df020b72d3d44b3af9d110fa3940b65 | 15704 | jales | SP |
| 41b39e28db005d9731d9d485a83b4c38 | 09220 | santo andre | SP |
| 4a3ca9315b744ce9f8e9374361493884 | 14940 | ibitinga | SP |
| 4d6d651bd7684af3fffabd5f08d12e5a | 17209 | jau | SP |
| 4e8dacf3d38f281ae26c3e0321d92d88 | 08420 | sao paulo | SP |
| 520b493b57809f446cb0a233bb3e25c7 | 11075 | santos | SP |
| 55dedd83e501d8248880557d9073cbfd | 22061 | rio de janeiro | RJ |
| 5b581417df4480f632484ba681e53944 | 88050 | florianopolis | SC |
| 620c87c171fb2a6dd6e8bb4dec959fc6 | 25645 | petropolis | RJ |
| 624f4ece8da4aafb77699233d480f8ef | 05138 | sao paulo | SP |
| 6b3bd31ad8fcda4b2635ec9f3ff2ecdf | 22775 | rio de janeiro | RJ |
| 751bdc4d83a466c7206cd42e8f426b03 | 09405 | ribeirao pires | SP |
| 76d5af76d0271110f9af36c92573f765 | 03194 | sao paulo | SP |
| 7c67e1448b00f6e969d365cea6b010ab | 08577 | itaquaquecetuba | SP |
| 7d13fca15225358621be4086e1eb0964 | 14050 | ribeirao preto | SP |
| 7e3f87d16fb353f408d467e74fbd8014 | 04809 | sao paulo | SP |
| 8132b9bd16876e1b0f8808d43825dd48 | 88058 | florianopolis | SC |
| 8160255418d5aaa7dbdc9f4c64ebda44 | 14940 | ibitinga | SP |
| 81783131d2a97c8d44d406a4be81b5d9 | 18015 | sorocaba | SP |
| 845e8036c3f7bf62099352f5ed910240 | 21041 | rio de janeiro | RJ |
| 88460e8ebdecbfecb5f9601833981930 | 87030 | maringa | PR |
| 897060da8b9a21f655304d50fd935913 | 14092 | ribeirao preto | SP |
| 8a432f4e5b471f8da497d7dc517666e2 | 19042 | presidente prudente | SP |
| 8b28d096634035667e8263d57ba3368c | 12243 | sao jose dos campos | SP |
| 8fec2e460530482132c436cfb5439925 | 18500 | laranjal paulista | SP |
| 95f83f51203c626648c875dd41874c7f | 37564 | borda da mata | MG |
| a1043bafd471dff536d0c462352beb48 | 37175 | ilicinea | MG |
| b90e891671cffd9557f33a97dc523645 | 83010 | sao jose dos pinhais | PR |
| bcf5566870987da7bc811fbc8c5b9fd9 | 03378 | sao paulo | SP |
| c32fc744b9160ac853450488e3cfea93 | 14020 | ribeirao preto | SP |
| c3867b4666c7d76867627c2f7fb22e21 | 14580 | guara | SP |
| c60b801f2d52c7f7f91de00870882a75 | 07174 | guarulhos | SP |
| c70c1b0d8ca86052f45a432a38b73958 | 13186 | hortolandia | SP |
| cca3071e3e9bb7d12640c9fbe2301306 | 14940 | ibitinga | SP |
| ccc4bbb5f32a6ab2b7066a4130f114e3 | 80310 | curitiba | PR |
| cce6ab8d1682639fe45ab70234f1665f | 81020 | curitiba | SP |
| d20b021d3efdf267a402c402a48ea64b | 14940 | ibitinga | SP |
| d2374cbcbb3ca4ab1086534108cc3ab7 | 14940 | ibitinga | SP |
| da8622b14eb17ae2831f4ac5b9dab84a | 13405 | piracicaba | SP |
| dbc22125167c298ef99da25668e1011f | 37564 | borda da mata | MG |
| dc4a0fc896dc34b0d5bfec8438291c80 | 14940 | ibitinga | SP |
| de23c3b98a88888289c6f5cc1209054a | 05530 | sao paulo | SP |
| de722cd6dad950a92b7d4f82673f8833 | 51250 | recife | PE |
| e9779976487b77c6d4ac45f75ec7afe9 | 11701 | praia grande | SP |
| f7ba60f8c3f99e7ee4042fdef03b70c4 | 09628 | sao bernardo do campo | SP |

### 6.2. Orphan seller (không có trong sellers.csv)
KHÔNG có — toàn bộ seller_id trong 50 case đều tồn tại trong sellers.csv.

### 6.3. seller_state duy nhất
Số lượng: **6** — ['MG', 'PE', 'PR', 'RJ', 'SC', 'SP']

### 6.4. Case multi-seller với seller_state khác nhau
Số case: **8**
- EC_007 / cf788ee4258fde5130bb5651bda63918: 95f83f51203c626648c875dd41874c7f(MG), da8622b14eb17ae2831f4ac5b9dab84a(SP)
- EC_008 / 23c312ca9f0242a48a95e5643bee2645: 6b3bd31ad8fcda4b2635ec9f3ff2ecdf(RJ), c32fc744b9160ac853450488e3cfea93(SP)
- EC_015 / ccec592b58e122dc2bfc2305152d9603: 845e8036c3f7bf62099352f5ed910240(RJ), 8a432f4e5b471f8da497d7dc517666e2(SP)
- EC_018 / f396e1280028fa9c8c83111abee5f2e9: ccc4bbb5f32a6ab2b7066a4130f114e3(PR), f7ba60f8c3f99e7ee4042fdef03b70c4(SP)
- EC_021 / cc8778d76e567b45082b7f52bce23095: 1c68394e931a64f90ea236c5ea590300(PR), de722cd6dad950a92b7d4f82673f8833(PE)
- EC_036 / 201797d3f567dc70cc5732ecf055e346: 23613d49c3ac2bd302259e55c06c050c(SP), 95f83f51203c626648c875dd41874c7f(MG)
- EC_045 / fe64170e936bc5f6a6a41def260984b9: 0241d4d5d36f10f80c644447315af0bd(PR), da8622b14eb17ae2831f4ac5b9dab84a(SP)
- EC_050 / 370098d35ccd8a2af86b57c81ac7d24f: 55dedd83e501d8248880557d9073cbfd(RJ), b90e891671cffd9557f33a97dc523645(PR)

---

## PHẦN 7 — BỔ SUNG KHẢO SÁT products.csv

### 7.1. Chi tiết product cho toàn bộ product_id xuất hiện trong 50 case
Tổng số product_id distinct: **64**
| product_id | product_category_name (pt) | weight_g | length_cm | height_cm | width_cm |
|---|---|---|---|---|---|
| 01bc2a3c12d6e588aecb54ffad194c13 | esporte_lazer | 4350 | 20 | 20 | 20 |
| 02a0c276d5a252215b48269dea73a6e7 | esporte_lazer | 300 | 20 | 15 | 15 |
| 0a4f9f421af66d2ea061fbb8883419f7 | beleza_saude | 200 | 22 | 3 | 15 |
| 0bcc3eeca39e1064258aa1e932269894 | ferramentas_jardim | 1800 | 37 | 22 | 40 |
| 11a10f5773a7da9fb352dfe9e119803b | cama_mesa_banho | 1600 | 32 | 9 | 21 |
| 188d0b148e6d1c86faffe0d73c3f2dad | moveis_decoracao | 7650 | 25 | 25 | 25 |
| 197f7d1d3a8b0bf0c8f0394ff71b574b | construcao_ferramentas_iluminacao | 250 | 16 | 17 | 17 |
| 2527d5ced6628c0e47d84293794bc208 | beleza_saude | 200 | 16 | 6 | 11 |
| 30a6a74ad9391b95bfc088f875ce8cfc | esporte_lazer | 360 | 30 | 13 | 22 |
| 3e5201fe0d1ba474d9b90152c83c706c | cama_mesa_banho | 1800 | 30 | 5 | 30 |
| 3eef0cb94ba82de806bb30ab743c7655 | moveis_escritorio | 11880 | 50 | 60 | 27 |
| 42bf9ee410b1247f0223626107834b87 | esporte_lazer | 1350 | 20 | 30 | 20 |
| 43b54d1fc56ff394092a3dff6be2d39f | beleza_saude | 150 | 22 | 3 | 15 |
| 4439198baadf8e8dcb009f990091179e | brinquedos | 1100 | 24 | 42 | 11 |
| 49f19939bc5c8639e06c36d3bf01ee98 | brinquedos | 213 | 16 | 13 | 14 |
| 4f88323d03ffaf090b8fb0116b33c95e | cama_mesa_banho | 1700 | 30 | 5 | 30 |
| 592962829d5a715304344e656e39108a | cama_mesa_banho | 1750 | 30 | 5 | 30 |
| 59c6d60f81179f563785a48de25532b9 | instrumentos_musicais | 100 | 52 | 4 | 52 |
| 5b2b72f58d212a6e4733884ef0ece564 | cama_mesa_banho | 3000 | 45 | 19 | 35 |
| 6ab41d7f15e7af9d6c7cd912055acc1a | esporte_lazer | 1037 | 25 | 24 | 20 |
| 6bd248f93425ceeb625a8a97e2404112 | papelaria | 550 | 46 | 10 | 32 |
| 6c712952b8ef62f8d06a0314917400c8 | beleza_saude | 1200 | 21 | 13 | 19 |
| 6cdd53843498f92890544667809f1595 | beleza_saude | 900 | 25 | 12 | 38 |
| 6d1d611877ca6fe8901e27ea00df988b | brinquedos | 650 | 33 | 14 | 23 |
| 727a46f0b58a9ef165af9f7ebcfebfa9 | esporte_lazer | 200 | 19 | 19 | 19 |
| 78efe838c04bbc568be034082200ac20 | moveis_decoracao | 2500 | 40 | 10 | 30 |
| 7cfb84c1323fb861a17478de42b1839f | cama_mesa_banho | 1450 | 37 | 23 | 35 |
| 817e1c2d22418c36386406ccacfa53e8 | moveis_decoracao | 2750 | 50 | 50 | 16 |
| 81b6c7c058add831803fcbba6dcc1df2 | cama_mesa_banho | 1400 | 34 | 7 | 32 |
| 81fa3a54b696e8510a2f5cd69b29337d | relogios_presentes | 375 | 20 | 12 | 13 |
| 8adde8ed66e628e94f29b9832156ab08 | moveis_decoracao | 500 | 80 | 10 | 60 |
| 8b45810da2ef9860496d56f62435fc40 | cama_mesa_banho | 800 | 16 | 10 | 16 |
| 909b87db6cb3a7ab26bd03cc59860136 | informatica_acessorios | 169 | 16 | 10 | 12 |
| 9388e84da6051e85eb86fc653c3aa64f | cama_mesa_banho | 1100 | 50 | 12 | 12 |
| 9474f3c0da0c4fd0bdf88cf6ac1b5d04 | moveis_decoracao | 200 | 55 | 6 | 55 |
| 9b1954fdd0f9b4ef4ee2d267ac9de4bd | beleza_saude | 100 | 19 | 11 | 11 |
| 9c6d5d4aaea6884ee19112567691a1da | cama_mesa_banho | 1575 | 33 | 10 | 21 |
| 9f2597e311355defa12f1491420d40d5 | esporte_lazer | 4236 | 68 | 20 | 23 |
| a0b7d5a992ccda646f2d34e418fff5a0 | moveis_decoracao | 12300 | 40 | 40 | 40 |
| a1a97164f38cfb98511eb68e6b40ad94 | informatica_acessorios | 100 | 16 | 8 | 11 |
| a4fa3b8fa5953b0bd18bf4e0b4de499d | cama_mesa_banho | 1350 | 46 | 2 | 36 |
| a7906a8a69acf5b0cb256882e741896a | esporte_lazer | 5150 | 100 | 9 | 23 |
| ac2075f88185bb528b66bfb7a5646369 | moveis_decoracao | 500 | 16 | 8 | 11 |
| ad4b5def91ac7c575dbdf65b5be311f4 | informatica_acessorios | 250 | 39 | 9 | 11 |
| b09790edda54333116f9cf1decc580a1 | cama_mesa_banho | 400 | 40 | 4 | 30 |
| b7605b5b483063d12bd90a772bff9d21 | cama_mesa_banho | 550 | 40 | 7 | 50 |
| c1c1d3afbe6a5ab7a534f7ea20e09b8e | esporte_lazer | 203 | 20 | 14 | 14 |
| c3a52053718435a35e070b991ff546ec | utilidades_domesticas | 400 | 16 | 12 | 12 |
| c4baedd846ed09b85f78a781b522f126 | ferramentas_jardim | 5950 | 20 | 20 | 20 |
| c686d4fd1e845efd1b98db8220f0af3b | cama_mesa_banho | 3050 | 48 | 16 | 38 |
| c857b96593773e940454e76efa8eabb3 | moveis_decoracao | 700 | 35 | 4 | 30 |
| ce066f4a83649651549d717c9b566816 | esporte_lazer | 2300 | 20 | 20 | 20 |
| cf8c83ef74f69705d1bec196473b1b45 | cama_mesa_banho | 600 | 20 | 40 | 30 |
| da6f9d8ce4950ad572b7b4fe7d7e6c90 | beleza_saude | 275 | 21 | 3 | 15 |
| db7e6804f1a8206a7e51c9a741a09d9e | brinquedos | 300 | 24 | 11 | 24 |
| dc2410804cf782c5d87dbcd201b74e9b | informatica_acessorios | 1000 | 36 | 9 | 20 |
| e0d64dcfaa3b6db5c54ca298ae101d05 | relogios_presentes | 4338 | 17 | 12 | 14 |
| e53e557d5a159f5aa2c5e995dfdf244b | informatica_acessorios | 180 | 17 | 10 | 13 |
| f114a4c35d2bb55ae4ad3c35975fc5e5 | esporte_lazer | 2500 | 36 | 40 | 36 |
| f4d18451e6c35980e6898e36dfd6fb55 | cama_mesa_banho | 900 | 45 | 15 | 35 |
| f646af315b0f3a597f69213537ca2199 | moveis_decoracao | 600 | 17 | 17 | 17 |
| f6dc856631040b5a7843b14a94b09b96 | pet_shop | 15550 | 47 | 32 | 62 |
| f9f260f8a0d16df18bcc7248495d779c | moveis_decoracao | 400 | 50 | 3 | 25 |
| fe4dece0c663ba4f1f9f2d04d3b93a97 | cool_stuff | 200 | 16 | 12 | 11 |

### 7.2. Product thiếu (NULL) field kích thước/cân nặng
KHÔNG có — toàn bộ product trong 50 case đều đủ 4 field weight/length/height/width.

### 7.3. Đối chiếu category_pt vs báo cáo vòng 1 mục 3.3
Số item đối chiếu: **98**
Số mismatch: **0** — KHÔNG có sai lệch, category_pt vòng 1 khớp 100% với products.csv.

### 7.4. Orphan product_id (không có trong products.csv) — recheck
KHÔNG có — khớp với kết luận vòng 1 mục 3.4.

---

## PHẦN 8 — BỔ SUNG KHẢO SÁT geolocation.csv

- customer_zip_code_prefix join thành công geolocation: **50/50** (100.0%)
- seller_zip_code_prefix join thành công geolocation (đếm theo từng seller trong từng order, có lặp seller giữa các order): **59/59** (100.0%)

Chi tiết theo case:

| case_id | order_id | customer_zip | found_in_geo | sellers (zip:found) |
|---|---|---|---|---|
| EC_001 | 9b75cdaf2d85857ef023980e15d01546 | 11030 | True | c70c1b0d8ca86052f45a432a38b73958:13186:True |
| EC_002 | eb09635680fadffb33358e40b05c9029 | 18075 | True | c3867b4666c7d76867627c2f7fb22e21:14580:True |
| EC_003 | 6c1798a95735e69db81fe92f8c40bdb4 | 97015 | True | 3df020b72d3d44b3af9d110fa3940b65:15704:True |
| EC_004 | 5d9c5817e278892b7498d90bfa28ade8 | 03420 | True | 340636a908b13bbe0f4fb63fbe1d0c03:12240:True |
| EC_005 | 3a20bcc250e5404ca717dfa90e8a9c05 | 03893 | True | 8160255418d5aaa7dbdc9f4c64ebda44:14940:True; dc4a0fc896dc34b0d5bfec8438291c80:14940:True |
| EC_006 | 0e4a4de1d15b6df8d4335fb2db61667a | 70255 | True | 897060da8b9a21f655304d50fd935913:14092:True |
| EC_007 | cf788ee4258fde5130bb5651bda63918 | 35910 | True | 95f83f51203c626648c875dd41874c7f:37564:True; da8622b14eb17ae2831f4ac5b9dab84a:13405:True |
| EC_008 | 23c312ca9f0242a48a95e5643bee2645 | 29102 | True | 6b3bd31ad8fcda4b2635ec9f3ff2ecdf:22775:True; c32fc744b9160ac853450488e3cfea93:14020:True |
| EC_009 | 6683aa4f73f7869ec65ebeeef53f700b | 06542 | True | 4e8dacf3d38f281ae26c3e0321d92d88:08420:True |
| EC_010 | 919baca007d9525b6668c18f79a33197 | 93700 | True | 7d13fca15225358621be4086e1eb0964:14050:True; c60b801f2d52c7f7f91de00870882a75:07174:True |
| EC_011 | 113e41a438f06ffae6d1857e01d60c45 | 13059 | True | bcf5566870987da7bc811fbc8c5b9fd9:03378:True |
| EC_012 | 73628c6d02ed8f6134d9752cd7b83c2a | 27330 | True |  |
| EC_013 | 97e8d3eb8f48e3610beed991e5f32296 | 29215 | True | 4d6d651bd7684af3fffabd5f08d12e5a:17209:True |
| EC_014 | f938fa004452c776198a593e5fb9056d | 42800 | True | e9779976487b77c6d4ac45f75ec7afe9:11701:True |
| EC_015 | ccec592b58e122dc2bfc2305152d9603 | 17205 | True | 845e8036c3f7bf62099352f5ed910240:21041:True; 8a432f4e5b471f8da497d7dc517666e2:19042:True |
| EC_016 | 9c9353e8fd52f68f8442e580b5f2bba6 | 85960 | True | de23c3b98a88888289c6f5cc1209054a:05530:True |
| EC_017 | 3c5939ce763419f5942f27acffd072e6 | 22793 | True | 8fec2e460530482132c436cfb5439925:18500:True |
| EC_018 | f396e1280028fa9c8c83111abee5f2e9 | 19830 | True | ccc4bbb5f32a6ab2b7066a4130f114e3:80310:True; f7ba60f8c3f99e7ee4042fdef03b70c4:09628:True |
| EC_019 | a4e90af1c84c4455c7c4c65293ae2c78 | 08223 | True | 4a3ca9315b744ce9f8e9374361493884:14940:True |
| EC_020 | 4f3f48cbedce0c316c688af6fc7e9c56 | 22780 | True | 7c67e1448b00f6e969d365cea6b010ab:08577:True |
| EC_021 | cc8778d76e567b45082b7f52bce23095 | 36280 | True | 1c68394e931a64f90ea236c5ea590300:87114:True; de722cd6dad950a92b7d4f82673f8833:51250:True |
| EC_022 | ca0400dec2c292340c373e63b1c2c597 | 40055 | True | 751bdc4d83a466c7206cd42e8f426b03:09405:True |
| EC_023 | 9d0516ad96d793d308cec3c5929ed649 | 41185 | True | a1043bafd471dff536d0c462352beb48:37175:True |
| EC_024 | 6560fb10610771449cb0463c5ba12199 | 82310 | True | 897060da8b9a21f655304d50fd935913:14092:True |
| EC_025 | 4cf6a6de996beb9d4b190c7983be98d9 | 05174 | True | 1f50f920176fa81dab994f9023523100:15025:True |
| EC_026 | 9b4fc5c379134e1329bd48641ba285e3 | 88301 | True | 8132b9bd16876e1b0f8808d43825dd48:88058:True |
| EC_027 | 9a71f055d972d1ebacec9df7376ff1e3 | 36505 | True | 620c87c171fb2a6dd6e8bb4dec959fc6:25645:True |
| EC_028 | 1118f05e23d1a8082fa47f8a377de658 | 23815 | True | 81783131d2a97c8d44d406a4be81b5d9:18015:True |
| EC_029 | b69321fb7d3000994c5a2b55c4f3cb01 | 01517 | True | 4a3ca9315b744ce9f8e9374361493884:14940:True; d20b021d3efdf267a402c402a48ea64b:14940:True |
| EC_030 | 676e40056867189a1b3599f3e646f421 | 01453 | True | 38e679b9e0064cd94c6f035707344dae:86010:True |
| EC_031 | 72fa449394ed9dc9093819f93ca563af | 13904 | True |  |
| EC_032 | d3782eb2976abf986175941c51364aab | 17900 | True | 76d5af76d0271110f9af36c92573f765:03194:True |
| EC_033 | edefc0fa09c98cc491e9d2cf95ee4a5f | 11740 | True |  |
| EC_034 | b210c676cae65f95f7e08a49d195e1a1 | 35603 | True |  |
| EC_035 | ae443cb420061bab1f2c5e3ad279fde8 | 13825 | True |  |
| EC_036 | 201797d3f567dc70cc5732ecf055e346 | 06540 | True | 23613d49c3ac2bd302259e55c06c050c:13660:True; 95f83f51203c626648c875dd41874c7f:37564:True |
| EC_037 | 9f5bd892aa4c461b116e5c163f16b40a | 13063 | True | 8b28d096634035667e8263d57ba3368c:12243:True |
| EC_038 | efcd8852328a37fca811747c09c6fb69 | 06900 | True | 520b493b57809f446cb0a233bb3e25c7:11075:True |
| EC_039 | 8ac5066a163c60c1ae9bf17200df3dd1 | 91760 | True | 88460e8ebdecbfecb5f9601833981930:87030:True |
| EC_040 | 992cbe3e064cd39f9ccde60a29ffcd3c | 13480 | True | 5b581417df4480f632484ba681e53944:88050:True |
| EC_041 | 614bc59c7d5e038587336616e3198e33 | 06765 | True | 30a2f535bb48308f991d0b9ad4a8c4bb:13457:True; 7e3f87d16fb353f408d467e74fbd8014:04809:True |
| EC_042 | 0c65eb5a1415db7a20dfc869c9277e7a | 97015 | True | cce6ab8d1682639fe45ab70234f1665f:81020:True |
| EC_043 | e58fb7bfd033514475ab0883ded704f4 | 13160 | True |  |
| EC_044 | a833e4af2b4c893929b9f3adce3ecbeb | 39290 | True | 2b3b9ce054da76a7428df143a567b156:03572:True; 624f4ece8da4aafb77699233d480f8ef:05138:True |
| EC_045 | fe64170e936bc5f6a6a41def260984b9 | 05416 | True | 0241d4d5d36f10f80c644447315af0bd:80330:True; da8622b14eb17ae2831f4ac5b9dab84a:13405:True |
| EC_046 | 0e3ec3c17b64c6cc7bc01bba21e7afdf | 13064 | True | cca3071e3e9bb7d12640c9fbe2301306:14940:True |
| EC_047 | 2cfc79d9582e9135c0a9b61fa60e6b21 | 40731 | True | dbc22125167c298ef99da25668e1011f:37564:True |
| EC_048 | b8ed89bd3f1fe72244f0f616acdc7da1 | 28030 | True | 8160255418d5aaa7dbdc9f4c64ebda44:14940:True |
| EC_049 | 7c29f6fa9efcbf410b4bbb9362b9f7c9 | 91410 | True | 1900267e848ceeba8fa32d80c1a5f5a8:14940:True; 41b39e28db005d9731d9d485a83b4c38:09220:True; d2374cbcbb3ca4ab1086534108cc3ab7:14940:True |
| EC_050 | 370098d35ccd8a2af86b57c81ac7d24f | 13091 | True | 55dedd83e501d8248880557d9073cbfd:22061:True; b90e891671cffd9557f33a97dc523645:83010:True |

**Lưu ý**: Đây chỉ là khảo sát chuẩn bị. Đề bài K4 hiện tại KHÔNG yêu cầu field geolocation nào trong output schema; dữ liệu chỉ được ghi nhận để phòng khi cần mở rộng sau.

---

## PHẦN 9 — RÀ SOÁT CHÉO TOÀN BỘ BẢNG VÒNG 1

### 9.1. valid_split_payment: payment_count>=2 VÀ reconciled=True?
Vi phạm: **0** — KHÔNG có case nào vi phạm điều kiện.

### 9.2. late_delivery_seller / late_delivery_logistics ⇒ delivered_late phải True?
Vi phạm: **0** — KHÔNG có case nào vi phạm điều kiện.

### 9.3. Bảng handoff_variance_hours đầy đủ cho TOÀN BỘ 10 case late_delivery_seller (kể cả order 1-seller)
Tổng số case late_delivery_seller: **10**
Case vi phạm (không seller nào late_handoff=True): **0** — KHÔNG có, tất cả 10 case đều có >=1 seller late_handoff=True.

| case_id | order_id | multi_seller? | seller_id | shipping_limit_date | carrier_handoff_date | handoff_variance_hours | late_handoff |
|---|---|---|---|---|---|---|---|
| EC_002 | eb09635680fadffb33358e40b05c9029 | False | c3867b4666c7d76867627c2f7fb22e21 | 2018-03-15 20:31:15 | 2018-03-15 21:33:51 | 1.04 | True |
| EC_006 | 0e4a4de1d15b6df8d4335fb2db61667a | False | 897060da8b9a21f655304d50fd935913 | 2018-02-28 15:50:31 | 2018-03-08 19:58:30 | 196.13 | True |
| EC_013 | 97e8d3eb8f48e3610beed991e5f32296 | False | 4d6d651bd7684af3fffabd5f08d12e5a | 2017-11-21 17:55:28 | 2017-11-21 20:16:07 | 2.34 | True |
| EC_019 | a4e90af1c84c4455c7c4c65293ae2c78 | False | 4a3ca9315b744ce9f8e9374361493884 | 2017-04-27 12:36:44 | 2017-05-02 13:54:14 | 121.29 | True |
| EC_020 | 4f3f48cbedce0c316c688af6fc7e9c56 | False | 7c67e1448b00f6e969d365cea6b010ab | 2018-02-13 04:30:43 | 2018-02-19 17:18:48 | 156.8 | True |
| EC_032 | d3782eb2976abf986175941c51364aab | False | 76d5af76d0271110f9af36c92573f765 | 2017-12-12 21:52:51 | 2017-12-20 21:13:05 | 191.34 | True |
| EC_039 | 8ac5066a163c60c1ae9bf17200df3dd1 | False | 88460e8ebdecbfecb5f9601833981930 | 2018-02-14 01:35:40 | 2018-02-21 09:26:40 | 175.85 | True |
| EC_042 | 0c65eb5a1415db7a20dfc869c9277e7a | False | cce6ab8d1682639fe45ab70234f1665f | 2017-09-04 12:06:16 | 2017-09-21 20:47:15 | 416.68 | True |
| EC_046 | 0e3ec3c17b64c6cc7bc01bba21e7afdf | False | cca3071e3e9bb7d12640c9fbe2301306 | 2017-05-16 16:30:12 | 2017-05-17 10:03:46 | 17.56 | True |
| EC_048 | b8ed89bd3f1fe72244f0f616acdc7da1 | False | 8160255418d5aaa7dbdc9f4c64ebda44 | 2017-11-30 09:39:31 | 2017-12-05 01:29:43 | 111.84 | True |

### 9.4. Recompute toàn bộ 5 cột secondary issues (50 case) vs vòng 1
Số case mismatch (ở BẤT KỲ cột nào trong 5 cột): **0**
**KHÔNG có mismatch nào ở bất kỳ cột nào trong 5 cột secondary issues, cho cả 50 case.**

Bảng recompute đầy đủ (vòng 2):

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
