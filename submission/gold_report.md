# So với team-gold và quyết định

Team-gold: `209_clip_086_team-gold.xml`

| Annotator | F1 (micro) | Điểm F1 /15 | ID switch | IDsw/100 track-frame |
|---|---|---|---|---|
| clip086_tung | 1,00 | 15,0 | 0 | 0,00 |
| clip086_hien | 1,00 | 15,0 | 0 | 0,00 |
| clip086_huy | 1,00 | 15,0 | 0 | 0,00 |

F1 theo lớp:

| Annotator | Lớp | TP | FP | FN | F1 |
|---|---|---|---|---|---|
| clip086_tung | lane | 86 | 0 | 0 | 1,00 |
| clip086_tung | road_curb | 9 | 0 | 0 | 1,00 |
| clip086_tung | traffic_sign | 41 | 0 | 0 | 1,00 |
| clip086_hien | lane | 86 | 0 | 0 | 1,00 |
| clip086_hien | road_curb | 9 | 0 | 0 | 1,00 |
| clip086_hien | traffic_sign | 41 | 0 | 0 | 1,00 |
| clip086_huy | lane | 86 | 0 | 0 | 1,00 |
| clip086_huy | road_curb | 9 | 0 | 0 | 1,00 |
| clip086_huy | traffic_sign | 41 | 0 | 0 | 1,00 |

Kappa thuộc tính trên cặp khớp với gold (n = số cặp):

| Annotator | Thuộc tính | n | kappa |
|---|---|---|---|
| clip086_tung | lane.style | 86 | 1,00 |
| clip086_tung | lane.color | 86 | 1,00 |
| clip086_tung | traffic_sign.group | 41 | — |
| clip086_hien | lane.style | 86 | 1,00 |
| clip086_hien | lane.color | 86 | 1,00 |
| clip086_hien | traffic_sign.group | 41 | — |
| clip086_huy | lane.style | 86 | 1,00 |
| clip086_huy | lane.color | 86 | 1,00 |
| clip086_huy | traffic_sign.group | 41 | — |

## Phiếu QC 2

Mẫu kiểm: 66 nhãn (≥ 60) · lỗi nặng: 0 · lỗi chính: 0 (0,0%) · lỗi nhẹ: 3 · ca mơ hồ chờ duyệt: 1

**Quyết định: ⏸ Hold** — lý do: còn 1 ca mơ hồ chưa được duyệt.

| Clip | Nhãn đã kiểm | Nhãn trong XML | Trạng thái mẫu |
|---|---:|---:|---|
| clip_086 | 12 | 136 | Đã lấy mẫu |
| clip_052 | 9 | 88 | Đã lấy mẫu |
| clip_084 | 9 | 277 | Đã lấy mẫu |
| clip_174 | 9 | 157 | Đã lấy mẫu |
| clip_198 | 9 | 51 | Đã lấy mẫu |
| clip_224 | 9 | 63 | Đã lấy mẫu |
| clip_406 | 9 | 70 | Đã lấy mẫu |

Chép số liệu vào memo 5 dòng (templates/decision.md). Rủi ro còn lại lấy từ thẻ metadata clip.

## Tệp đầu vào (SHA-256)

- `clip052_huy.xml` · `136f2873d3ed0ab503145b87b878f34aaa8f4ee202407d56660a5e93cae701ce`
- `clip084_tung.xml` · `fafee9971baf9d0dca63cbb892d9b0561f975bc64f45a062cd8356f008eccc37`
- `clip086_tung.xml` · `852e31c98a86b1b467699de09ea30198c46ee20a3ad76597758baf6b0c275e22`
- `clip086_hien.xml` · `9bc7a8bbc7ab1a4bc49ded0b6a551fbcc2e36e8e3c84d6bc6d6a64da160bba6d`
- `clip086_huy.xml` · `4fb55ae6c3954e8d20d43194e14f2d2ce926669f19e1fca39676db74f8986acb`
- `209_clip_086_team-gold.xml` · `0fbe377cfd2202d9041ce85d20d65779a4b77af529dcdb0ea5b93e51267aa43e`
- `clip174_hien.xml` · `fb738f3c2e706a905424fa4d66efbd8cbbda573873bd2683bd9e21038ca7e709`
- `clip198_phat.xml` · `43ba6734344f651a949ea6eb72845a3bf80ff9ca08baa184360683cf24f455ff`
- `clip224_phat.xml` · `30335cac5aabbd63fde5b599d8fed2b0f252c99e59ceeed63e6e9f29b1d44b0a`
- `clip406_vu.xml` · `7f2e77f2043a9557259ed03f33cddf430f5ca92ffe0ed179861a8355b4b57918`
- `qc2_sheet.csv` · `3a34bc4a2ba1fa02fa30e3c18b18d2f13903b39d0d9e83a900cc2a7ac81ccf78`
