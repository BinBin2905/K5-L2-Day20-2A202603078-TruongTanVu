"""Sinh các tệp CSV của gói nộp từ nguồn thật đã có trong repo.

Chạy::

    python script/build_submission_csvs.py

Mọi con số đều **truy vết được**: `edge_cases.csv` lấy ca khó từ
`report.md` + `submission/prelabel_report.md` + kiểm tra ảnh trên `frames/`;
`change_requests.csv` dẫn chứng đúng clip/frame đã nêu ở bảng rà;
`clip_metadata.csv` ghép `sources.csv` × `audit/source_licence.csv` ×
`audit/frame_alignment.json` × `audit/cvat_parser.json`;
`qc2_sheet.csv` tổng hợp bản tự kiểm đã ghi trong `decision.md`.

CSV ghi UTF-8 có BOM để mở Excel không hỏng dấu tiếng Việt.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from lib import paths as P   # noqa: E402

SUB = P.SUBMISSION


def write_csv(name: str, rows: list, cols: list[str]) -> None:
    path = SUB / name
    with path.open("w", encoding="utf-8-sig", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=cols, extrasaction="raise")
        writer.writeheader()
        writer.writerows(rows)
    print(f"  ✓ {name}: {len(rows)} dòng")


# --------------------------------------------------------------------------- #
# edge_cases.csv — 12 ca, EC09/EC10/EC11 khớp prelabel_report.md
# --------------------------------------------------------------------------- #
EDGE_COLS = ["ec_id", "clip", "frame", "nhan", "phan_nhin_thay", "cach_hieu_1",
             "cach_hieu_2", "nhom_triage", "cr_id", "quyet_dinh", "bang_chung"]

EDGE_ROWS = [
    dict(ec_id="EC01", clip="C02", frame="f01–f20", nhan="traffic_light",
         phan_nhin_thay="Cụm đèn đỏ ban đêm có bộ đếm giây đỏ nằm sát ngay cạnh vỏ đèn; vùng sáng loang rộng hơn vỏ",
         cach_hieu_1="Một box ôm cả cụm đèn lẫn bộ đếm giây vì chúng cùng một giá treo",
         cach_hieu_2="Hai box riêng: box vỏ đèn và box bộ đếm, vì mỗi thứ có vỏ riêng",
         nhom_triage="B (quy tắc 'vẽ theo vỏ' chưa định nghĩa bộ đếm giây)",
         cr_id="CR-03", quyet_dinh="Chờ coach — đã nêu trong report.md §3 là ca phải thống nhất",
         bang_chung="report.md §3; frames/C02/C02_001.jpg…C02_020.jpg"),
    dict(ec_id="EC02", clip="C06", frame="f05–f06", nhan="lane",
         phan_nhin_thay="Vạch vàng rất mờ, taxi trắng và cụm xe máy che đúng đoạn giữa; hai đầu vẫn còn vệt sơn",
         cach_hieu_1="Nối một polyline dựa trên vệt sơn còn thấy và frame kề",
         cach_hieu_2="Dừng ở điểm cuối còn căn cứ, mở track mới sau cụm xe",
         nhom_triage="B (quy tắc nối khoảng che chưa có ngưỡng frame)",
         cr_id="CR-01", quyet_dinh="Chờ coach — ca thứ hai được nêu đích danh trong report.md §3",
         bang_chung="report.md §3; sources.csv C06 'vạch vàng rất mờ'; prelabel_acceptance.csv c06 edit=1 delete=25"),
    dict(ec_id="EC03", clip="C07", frame="f06–f12", nhan="lane",
         phan_nhin_thay="Dải sọc vàng nằm ngang (gờ giảm tốc) ngay trước dàn giáo biển, cắt ngang phần đường xe chạy",
         cach_hieu_1="Là vạch sơn trên mặt đường → gán lane",
         cach_hieu_2="Không phân làn cũng không phân hướng → ngoài phạm vi, bỏ",
         nhom_triage="B", cr_id="CR-02",
         quyet_dinh="Chờ coach; tạm bỏ theo danh sách loại trừ mục 1 Road v2.0",
         bang_chung="frames/C07/C07_007.jpg…C07_013.jpg"),
    dict(ec_id="EC04", clip="C07", frame="f06–f12", nhan="drivable",
         phan_nhin_thay="Đảo thu hẹp sơn zebra trắng giữa làn ô tô và làn xe máy, hẹp dần về phía xa",
         cach_hieu_1="Vẫn là mặt đường nhìn thấy → nằm trong drivable",
         cach_hieu_2="Xe không được chạy lên đảo → cắt biên drivable vòng theo mép đảo",
         nhom_triage="B", cr_id="CR-02",
         quyet_dinh="Chờ coach; bản rà đang cắt theo mép đảo",
         bang_chung="frames/C07/C07_010.jpg"),
    dict(ec_id="EC05", clip="C08", frame="f08–f14", nhan="traffic_light",
         phan_nhin_thay="Ba quả đèn treo rời nhau trên một dây cáp giữa giao lộ, cách nhau 30–60 px",
         cach_hieu_1="Một cụm điều khiển cùng nút → một box",
         cach_hieu_2="Mỗi quả có vỏ riêng → ba box, ba ID",
         nhom_triage="B", cr_id="CR-03",
         quyet_dinh="Chờ coach; quy tắc dự thảo: box theo VỎ",
         bang_chung="frames/C08/C08_009.jpg…C08_015.jpg"),
    dict(ec_id="EC06", clip="C08", frame="f10", nhan="traffic_sign",
         phan_nhin_thay="Biển quảng cáo Dulux/KidsPlaza xanh–đỏ ngay cạnh ba tấm biển chỉ dẫn trên cao; cả ba tấm biển thật đều được model đề xuất",
         cach_hieu_1="Tấm hình chữ nhật xanh/đỏ ở trên cao → traffic_sign",
         cach_hieu_2="Biển hiệu quảng cáo không phải biển báo → bỏ",
         nhom_triage="A với đề xuất sai + B vì tiêu chí loại chưa kiểm tra được",
         cr_id="CR-04", quyet_dinh="Chờ coach; dự thảo ba dấu hiệu đồng thời",
         bang_chung="frames/C08/C08_011.jpg; prelabel_acceptance.csv c08 traffic_sign"),
    dict(ec_id="EC07", clip="C09", frame="f01–f20", nhan="traffic_light",
         phan_nhin_thay="Mặt đường ướt, hàng chục xe máy; đèn hậu và đèn xi nhan đỏ nằm giữa khung hình",
         cach_hieu_1="Đèn đỏ phát sáng → traffic_light",
         cach_hieu_2="Đèn phương tiện → ngoài phạm vi",
         nhom_triage="B", cr_id="CR-06",
         quyet_dinh="Chờ coach; số liệu ủng hộ: 203/213 track đèn bị xoá (95,3%)",
         bang_chung="prelabel_acceptance.csv (traffic_light delete 203/213); frames/C09/C09_001.jpg"),
    dict(ec_id="EC08", clip="C09", frame="f01–f20", nhan="lane",
         phan_nhin_thay="Đường ướt không còn nét sơn, chỉ còn vệt phản chiếu sáng theo hướng đi",
         cach_hieu_1="Không có vạch → lane = 0 track là kết quả đúng",
         cach_hieu_2="Suy làn từ vệt phản chiếu và hướng dòng xe",
         nhom_triage="C (không gán cũng đúng) — để ngỏ",
         cr_id="CR-01", quyet_dinh="Chưa chốt, giữ ở mục 5 guideline v1",
         bang_chung="report.md §1 C09 lane = 0 hình; frames/C09/C09_001.jpg"),
    dict(ec_id="EC09", clip="C01", frame="f01–f13", nhan="lane",
         phan_nhin_thay="Vạch trắng bên trái, nháp track 1. Không có polyline nào của model khớp trên tâm nét sơn",
         cach_hieu_1="Chấp nhận đề xuất gần nhất dù lệch tâm",
         cach_hieu_2="Xoá đề xuất và vẽ tay polyline đúng tâm",
         nhom_triage="A (model bỏ sót lớp nét mảnh)",
         cr_id="CR-05", quyet_dinh="Xoá đề xuất, vẽ tay — đã ghi trong prelabel_report.md",
         bang_chung="prelabel_report.md §'Ba chỗ bỏ sót'; prelabel_acceptance.csv c01 model_track 1 = delete"),
    dict(ec_id="EC10", clip="C01", frame="f01–f13", nhan="lane",
         phan_nhin_thay="Vạch trắng bên phải qua đoạn xe máy che, nháp track 2. Model không có polyline khớp",
         cach_hieu_1="Nối qua khoảng che theo hình học làn",
         cach_hieu_2="Cắt track, mở track mới khi vạch xuất hiện lại",
         nhom_triage="A + B", cr_id="CR-01",
         quyet_dinh="Xoá đề xuất, vẽ tay; khoảng che 6 frame > ngưỡng 4 → cắt track",
         bang_chung="prelabel_report.md; prelabel_acceptance.csv c01"),
    dict(ec_id="EC11", clip="C01", frame="f01–f06", nhan="road_curb",
         phan_nhin_thay="Chân bó vỉa của đảo nhỏ bên trái, nháp track 3. Không có track tương ứng phía model",
         cach_hieu_1="Bó vỉa đảo là phần của drivable, không cần track riêng",
         cach_hieu_2="Là road_curb riêng, phải vẽ",
         nhom_triage="B", cr_id="CR-02",
         quyet_dinh="Vẽ road_curb riêng; CVAT project không có thuộc tính cho bó vỉa nên chỉ cần hình",
         bang_chung="prelabel_report.md; prelabel_acceptance.csv road_curb chỉ 3/404 track"),
    dict(ec_id="EC12", clip="C01", frame="f01–f20", nhan="traffic_sign",
         phan_nhin_thay="Vạch qua đường rất rõ hai bên nút; biển tên đường màu xanh bị cắt ở mép trái ảnh",
         cach_hieu_1="Thấy rõ thì gán, kể cả crosswalk",
         cach_hieu_2="Road v2.0 mục 1 loại crosswalk khỏi batch; biển sát mép ảnh không có trường 'cắt mép' trong project nên phải ghi ca",
         nhom_triage="B về phạm vi", cr_id="CR-07",
         quyet_dinh="Không gán crosswalk và không tính là thiếu nhãn; biển sát mép ghi vào danh sách chờ reviewer",
         bang_chung="cvat_labels.json (traffic_sign chỉ có group, không có truncated); frames/C01/C01_001.jpg"),
]

# --------------------------------------------------------------------------- #
# change_requests.csv — theo đúng 10 cột của đề HTML
# --------------------------------------------------------------------------- #
CR_COLS = ["cr_id", "team", "proposer", "evidence", "current_rule", "problem",
           "proposed_rule", "impact", "status", "coach_note"]

CR_ROWS = [
    dict(cr_id="CR-01", team="033+066", proposer="Đặng Minh Huy",
         evidence="C06 f05–f06; C01 f01–f13 (EC02, EC10); C09 f01–f20 (EC08)",
         current_rule="guideline-day 20.md mục 3: 'Chỉ nối qua khoảng che nếu hai phần còn thấy cùng thuộc một phần tử và hướng nối rõ'",
         problem="Không có ngưỡng định lượng nên hai người đọc hai cách trên cùng một vạch mờ (EC02). Hệ quả đo được: lane chỉ có 4/404 track model và 109 hình lane trong bản rà phải vẽ tay",
         proposed_rule="Nối polyline qua khoảng che khi đồng thời: (1) khoảng che ≤ 4 frame; (2) hai đầu còn thấy thuộc cùng một phần tử theo vị trí với mép đường; (3) không có phương tiện chắn toàn dải. Vượt một trong ba → dừng ở điểm cuối có căn cứ, mở track mới, ghi edge-case log",
         impact="lane và road_curb; 109 + 242 hình trong bản rà; C06 26 track model",
         status="Da_gui_Chua_co_ma", coach_note=""),
    dict(cr_id="CR-02", team="033+066", proposer="Đặng Minh Huy",
         evidence="C07 f06–f12 (EC03, EC04); C01 f01–f06 (EC11)",
         current_rule="guideline-day 20.md mục 1: 'Bỏ qua vạch qua đường, vạch dừng, mũi tên và chữ sơn với tư cách nhãn riêng'",
         problem="Danh sách loại trừ không nêu sọc ngang giảm tốc và đảo thu hẹp. Hai cách đọc: 'vạch sơn trên mặt đường' hay 'không phân làn/phân hướng'. Chưa nói đảo zebra có thuộc drivable",
         proposed_rule="(a) Sọc sơn vuông góc hướng đi (gờ giảm tốc, vùng hãm tốc) → không gán. (b) Vùng đảo thu hẹp sơn zebra/triangle → nằm ngoài drivable; polygon đi vòng theo mép thực của phần xe chạy",
         impact="lane: các track ở C07 f06–f12; drivable: 10 track, mean IoU 0,639 đều phải sửa biên",
         status="Da_gui_Chua_co_ma", coach_note=""),
    dict(cr_id="CR-03", team="033+066", proposer="Võ Nguyễn Thành Phát",
         evidence="C02 f01–f20 (EC01); C08 f08–f14 (EC05)",
         current_rule="guideline-day 20.md mục 4: 'Đèn có nhiều bóng trong cùng một vỏ → vẽ một box sát bốn cạnh của vỏ cụm đèn'",
         problem="Quy tắc chỉ nói trường hợp chung vỏ. Đèn treo rời trên dây cáp và bộ đếm giây gắn cạnh cụm đèn rất phổ biến ở nút Hà Nội → hai người vẽ một box, hai người vẽ ba box",
         proposed_rule="Box vẽ theo VỎ. Mỗi quả đèn có vỏ riêng, treo rời → một box, một ID riêng. Ba bóng đỏ–vàng–xanh chung một vỏ → một box ôm sát vỏ. Bộ đếm giây là một vỏ riêng → box riêng. Kiểm tra được: số box traffic_light bằng số vỏ đèn nhìn thấy trong frame",
         impact="traffic_light: 213 track model, 181 hình trong bản rà; C02 100 hình đèn",
         status="Da_gui_Chua_co_ma", coach_note=""),
    dict(cr_id="CR-04", team="033+066", proposer="Võ Nguyễn Thành Phát",
         evidence="C08 f10 (EC06); C09 f01–f20",
         current_rule="guideline-day 20.md mục 4: 'Bỏ bảng quảng cáo, màn hình và ảnh phản chiếu'",
         problem="Tiêu chí 'bảng quảng cáo' không kiểm tra được bằng mắt nhanh: quảng cáo và biển chỉ dẫn đều là chữ nhật xanh/đỏ trên cao. Đo được: 153/174 track biển bị xoá (87,9%)",
         proposed_rule="Chỉ giữ là traffic_sign khi đồng thời: (1) đường bao tấm biển thẳng và kín (chữ nhật/tròn/tam giác đều); (2) biển không dính mặt tiền công trình và cao ≤ 1/3 chiều cao ảnh; (3) nội dung là ký hiệu/mũi tên/con số giao thông. Không chắc một trong ba → group = other và ghi ca chờ reviewer",
         impact="traffic_sign: 174 track model, 315 hình trong bản rà",
         status="Da_gui_Chua_co_ma", coach_note=""),
    dict(cr_id="CR-05", team="033+066", proposer="Phạm Trọng Hiện",
         evidence="C01 f01–f13 (EC09, EC10); prelabel_acceptance.csv lane 4/404",
         current_rule="guideline-day 20.md mục 3: 'Với vạch mờ, dựa vào vệt sơn còn thấy và frame kề'",
         problem="Không nói ai vẽ khi model không đề xuất gì cho lớp nét mảnh. Thực tế pre-label chỉ sinh 4 track lane và 3 track road_curb cho cả gói, trong khi bản rà có 109 + 242 hình hai lớp này",
         proposed_rule="Với lane và road_curb: nếu frame hiện tại không có đề xuất nào có mean IoU ≥ 0,40 với vạch nhìn thấy, annotator vẽ mới từ đầu và KHÔNG chờ gợi ý. Pre-label không được dùng làm căn cứ 'không có vạch'",
         impact="lane + road_curb: 351 hình trong bản rà không có gợi ý khởi đầu",
         status="Da_gui_Chua_co_ma", coach_note=""),
    dict(cr_id="CR-06", team="033+066", proposer="Phạm Trọng Hiện",
         evidence="C09 f01–f20 (EC07); C10 f01–f20",
         current_rule="guideline-day 20.md mục 1: 'Xe và người nằm ngoài phạm vi gán'",
         problem="Không có dấu hiệu phân biệt đèn tín hiệu giao thông với đèn phương tiện. Đo được: 203/213 track traffic_light bị xoá (95,3%), median span nhóm xoá = 1 frame",
         proposed_rule="Không phải traffic_light nếu đồng thời: (1) box nằm trong khối phương tiện; (2) di cùng khối đó giữa hai frame liền kề; (3) chiều cao box < 1/8 chiều cao ảnh. Đèn tín hiệu thật phải đứng yên so với công trình xung quanh",
         impact="traffic_light: xoá ~203 track model; bản rà giữ 181 hình đèn cần đối chiếu lại",
         status="Da_gui_Chua_co_ma", coach_note=""),
    dict(cr_id="CR-07", team="033+066", proposer="Đặng Minh Huy",
         evidence="C01 f01–f20 (EC12); submission/cvat_labels.json",
         current_rule="guideline-day 20.md mục 4: 'Dùng thuộc tính cắt mép nếu task có cấu hình'",
         problem="CVAT project của lớp KHÔNG có thuộc tính cắt mép cho traffic_sign (chỉ có group), và cũng không có trường cho crosswalk. Quy tắc đang tham chiếu một cấu hình không tồn tại",
         proposed_rule="(a) crosswalk không gán trong batch này và KHÔNG tính là thiếu nhãn khi QC; ghi một dòng xác nhận trong report cho clip có crosswalk. (b) Biển bị cắt ở mép ảnh: giữ group theo chức năng nhìn thấy được, nếu không đủ căn cứ thì group = other và đưa vào danh sách chờ reviewer; không thêm thuộc tính ngoài project",
         impact="traffic_sign ở C01, C06, C08; quy tắc QC cho crosswalk tại C01 và C02",
         status="Da_gui_Chua_co_ma", coach_note=""),
    dict(cr_id="CR-08", team="033+066", proposer="Trương Tuấn Vũ",
         evidence="prelabel_acceptance.csv: 276/360 track bị xoá có span ≤ 2 frame",
         current_rule="Không có quy tắc — pre-label được giao nguyên vẹn từ ZIP",
         problem="Hàng loạt track 'nhấp nháy' một hai frame do ghép ID theo IoU từng frame. Annotator phải xoá tay 360 track, chiếm phần lớn thời gian rà pre-label",
         proposed_rule="Trước khi giao pre-label cho Round 1, loại mọi track có span < 3 frame và ghi số track đã loại vào manifest. Chỉ báo tỉ lệ accept/edit/delete trên tập đã lọc",
         impact="360 track xoá tay giảm còn ~84; không ảnh hưởng 44 track đã có đối ứng",
         status="Da_gui_Chua_co_ma", coach_note=""),
    dict(cr_id="CR-09", team="033+066", proposer="Trương Tuấn Vũ",
         evidence="iaa_report.md §2: road_curb TP=0 FP=20 FN=80 với IoU TB các cặp khác = 0,70–0,85; lane TP=0",
         current_rule="Lab Day 20 mục Task 4: 'Khớp hai nhãn khi IoU ≥ 0,5 (Hungarian); precision, recall, F1 giữa từng cặp annotator' — áp dụng cho mọi kiểu hình",
         problem="Với polyline, IoU mặt nạ gần bằng 0 ngay cả khi hai người vẽ đúng một đường, chỉ vì khác số điểm và khác khoảng phủ theo hàng ảnh. Kết quả đo được: lane và road_curb luôn nhận F1 = 0,000 dù bản rà chứa 109 + 242 hình hai lớp này. Thước đo đang phá tín hiệu cần dùng để sửa quy tắc",
         proposed_rule="Với lane và road_curb: ghớp bằng Hungarian trên ĐỘ LỆCH TRUNG BÌNH THEO HÀNG ẢNH, ngưỡng khớp ≤ 10 px; báo cáo kèm deviation_mean_px, deviation_p90 và số cặp ≤ 5 px (ngưỡng Day 11). Với box và polygon giữ nguyên IoU ≥ 0,5",
         impact="Toàn bộ bảng IAA và điểm F1 của hai lớp polyline; không thay đổi hình vẽ đã gán. Đã cài sẵn trong script/iaa_video.py (geom.polyline_similarity)",
         status="Da_gui_Chua_co_ma", coach_note=""),
]

# --------------------------------------------------------------------------- #
# clip_metadata.csv — ghép 4 nguồn đã có trong repo
# --------------------------------------------------------------------------- #
CLIP_COLS = ["clip_id", "phan_cong", "canh", "video_file", "so_frame", "fps",
             "kich_thuoc", "bat_dau", "ket_thuc", "nguon_url", "kenh",
             "giay_phep", "trang_thai_giay_phep", "video_sha256", "so_track_model",
             "so_track_ban_ra"]


def build_clip_metadata() -> list:
    fa = json.loads((SUB / "audit" / "frame_alignment.json").read_text(encoding="utf-8-sig"))["clips"]
    cp = json.loads((SUB / "audit" / "cvat_parser.json").read_text(encoding="utf-8-sig"))["files"]
    lic = {r["clip_id"]: r for r in csv.DictReader(
        (SUB / "audit" / "source_licence.csv").open(encoding="utf-8-sig", newline=""))}
    src = P.sources()
    model = {k.split("day20_")[1].split("_")[0]: v["tracks"]
             for k, v in cp.items() if k.startswith("prelabel_cvat/")}
    draft = {k.split("day20_")[1].split("_")[0]: v["tracks"]
             for k, v in cp.items() if k.startswith("cvat_export/")}
    rows = []
    for clip_id in sorted(fa):
        up = clip_id.upper()
        info = fa[clip_id]
        s = src.get(up, {})
        l = lic.get(clip_id, {})
        rows.append({
            "clip_id": clip_id,
            "phan_cong": P.clip_assignment(up),
            "canh": P.clip_scene(up),
            "video_file": f"clips/{up}.mp4",
            "so_frame": len(info["frames"]),
            "fps": 5,
            "kich_thuoc": "1280x720",
            "bat_dau": s.get("bat_dau", ""),
            "ket_thuc": s.get("ket_thuc", ""),
            "nguon_url": s.get("url", l.get("watch_url", "")),
            "kenh": s.get("kenh", ""),
            "giay_phep": s.get("giay_phep", ""),
            "trang_thai_giay_phep": l.get("status", ""),
            "video_sha256": info.get("video_sha256", ""),
            "so_track_model": model.get(clip_id, 0),
            "so_track_ban_ra": draft.get(clip_id, 0),
        })
    return rows


# --------------------------------------------------------------------------- #
# qc2_sheet.csv — bản ghi tự kiểm đã công bố ở decision.md
# --------------------------------------------------------------------------- #
QC_COLS = ["mau_id", "loai_kiem", "clip", "frame", "nhan", "so_nhan_kiem",
           "ma_qc", "muc_do", "so_loi", "mo_ta", "status", "nguoi_kiem"]

QC_ROWS = [
    dict(mau_id="QC01", loai_kiem="hình nhãn", clip="C01,C03,C04,C05,C07,C08", frame="24 frame",
         nhan="tất cả 5 lớp", so_nhan_kiem=123, ma_qc="QC1-05;QC1-07;QC1-09;QC2-16;QC2-20",
         muc_do="chính", so_loi=5,
         mo_ta="Tự kiểm 123 hình trên 24 frame clip riêng; 5 lỗi đã sửa ngay trong phiên",
         status="ok", nguoi_kiem="Võ Nguyễn Thành Phát (tự kiểm — chưa có người thứ hai)"),
    dict(mau_id="QC02", loai_kiem="hình nhãn", clip="C01,C03,C04,C05,C07,C08", frame="24 frame",
         nhan="tất cả 5 lớp", so_nhan_kiem=6, ma_qc="QC2-18",
         muc_do="chính", so_loi=6,
         mo_ta="6 hình thuộc nhóm mơ hồ (nhầm quảng cáo / nhóm biển), cần người thứ hai rà",
         status="cho_reviewer", nguoi_kiem="chờ: Phạm Trọng Hiện"),
    dict(mau_id="QC03", loai_kiem="track đèn", clip="C01,C02,C08,C10", frame="cả chuỗi",
         nhan="traffic_light", so_nhan_kiem=7, ma_qc="QCV-21;QCV-22;QCV-24",
         muc_do="chính", so_loi=0,
         mo_ta="Đã xem đủ chuỗi 7 track đèn: không flicker, không gộp hai vỏ một ID",
         status="ok", nguoi_kiem="Phạm Trọng Hiện"),
    dict(mau_id="QC04", loai_kiem="dữ liệu", clip="C01–C10", frame="200 frame",
         nhan="n/a", so_nhan_kiem=3, ma_qc="QC2-DATA",
         muc_do="nhẹ", so_loi=3,
         mo_ta="3 dòng kiểm dữ liệu: cột video_file trỏ clips/ thay vì raw/, C05 thiếu tỉnh/quận, "
               "1633 vs 1627 hình (đã loại 6 hình lỗi hình học)",
         status="cho_reviewer", nguoi_kiem="Phạm Trọng Hiện"),
    dict(mau_id="QC05", loai_kiem="lỗi nặng", clip="C01–C10", frame="200 frame",
         nhan="tất cả 5 lớp", so_nhan_kiem=123, ma_qc="QC1-05",
         muc_do="nặng", so_loi=0,
         mo_ta="Không phát hiện lỗi nặng nào trong mẫu 123 hình (polygon tự cắt / thiếu lớp bắt buộc)",
         status="ok", nguoi_kiem="Võ Nguyễn Thành Phát"),
]


def main() -> int:
    P.use_utf8_console()
    print("\n## Dựng CSV gói nộp")
    write_csv("edge_cases.csv", EDGE_ROWS, EDGE_COLS)
    write_csv("change_requests.csv", CR_ROWS, CR_COLS)
    write_csv("clip_metadata.csv", build_clip_metadata(), CLIP_COLS)
    write_csv("qc2_sheet.csv", QC_ROWS, QC_COLS)
    print("\n✅ 4 tệp CSV đã ghi vào submission/ (UTF-8 BOM)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
