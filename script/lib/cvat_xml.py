"""Đọc/ghi tệp nhãn định dạng "CVAT for video 1.1".

Trình ghi phát ra đúng cấu trúc mà CVAT 2.x (Datumaro ``cvat_xml``) xuất ra:
``<annotations><meta/><version/><track>…<image>…<polygon|polyline|rectangle>``
nên tệp sinh ra import ngược được vào CVAT.
Trình đọc chịu được hai biến thể thường gặp (``<points>`` là phần tử con hoặc là
thuộc tính ``points="…"``) và cả định dạng "CVAT for images 1.1".

Cấu trúc trong bộ nhớ::

    Task = {
        "name": str,
        "labels": [LabelSpec],
        "tracks": [Track],
        "images": [{"id","frame","filename","width","height","shapes":[Shape]}],
    }
    Track = {"id": int, "label": str, "source": str, "shapes": {frame: Shape}}
    Shape = {
        "type": "polygon" | "polyline" | "rectangle",
        "points": [(x, y), ...],      # rectangle: 2 điểm (trên-trái, dưới-phải)
        "outside": bool, "occluded": bool, "keyframe": int,
        "attrs": {tên: giá trị str},
    }
"""

from __future__ import annotations

import copy
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path

SHAPE_TYPES = ("polygon", "polyline", "rectangle")


@dataclass
class LabelAttr:
    name: str
    default: str = ""
    input_type: str = "select"
    values: list[str] = field(default_factory=list)
    mutable: bool = True

    @property
    def vocab(self) -> list[str]:
        return self.values or ([self.default] if self.default else [])


@dataclass
class LabelSpec:
    """Một lớp nhãn trong ``<meta>``."""

    name: str
    type: str = "polygon"
    color: str = "ffffff"
    attributes: list[LabelAttr] = field(default_factory=list)


def new_task(name: str = "", labels: list | None = None) -> dict:
    return {
        "name": name,
        "labels": labels if labels is not None else default_labels(),
        "tracks": [],
        "images": [],
    }


# --------------------------------------------------------------------------- #
# Ghi tệp
# --------------------------------------------------------------------------- #
def _fmt(v: float) -> str:
    return f"{float(v):.2f}"


def write_task(task: dict, path: str | Path, *, frame_rate: float = 5.0) -> Path:
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)

    n_frames = task_num_frames(task)
    width, height = task_size(task)

    root = ET.Element("annotations")
    meta = ET.SubElement(root, "meta")

    job = ET.SubElement(meta, "job")
    ET.SubElement(job, "id").text = "0"
    ET.SubElement(job, "name").text = task.get("name") or path.stem
    ET.SubElement(job, "size").text = str(n_frames)

    task_el = ET.SubElement(meta, "task")
    ET.SubElement(task_el, "id").text = "0"
    ET.SubElement(task_el, "name").text = task.get("name") or path.stem
    ET.SubElement(task_el, "size").text = str(n_frames)
    labels_el = ET.SubElement(task_el, "labels")
    for spec in task["labels"]:
        lab = ET.SubElement(labels_el, "label")
        ET.SubElement(lab, "name").text = spec.name
        ET.SubElement(lab, "color").text = spec.color
        ET.SubElement(lab, "type").text = spec.type
        if spec.attributes:
            ats = ET.SubElement(lab, "attributes")
            for a in spec.attributes:
                ae = ET.SubElement(ats, "attribute")
                ET.SubElement(ae, "name").text = a.name
                ET.SubElement(ae, "mutable").text = "true" if a.mutable else "false"
                ET.SubElement(ae, "default_value").text = a.default
                ET.SubElement(ae, "input_type").text = a.input_type
                ET.SubElement(ae, "values").text = " ".join(a.vocab)

    video = ET.SubElement(meta, "video")
    ET.SubElement(video, "id").text = "0"
    ET.SubElement(video, "width").text = str(width)
    ET.SubElement(video, "height").text = str(height)
    ET.SubElement(video, "frame_rate").text = f"{frame_rate:g}"
    ET.SubElement(video, "frame_filter").text = ""
    size_el = ET.SubElement(video, "original_size")
    ET.SubElement(size_el, "width").text = str(width)
    ET.SubElement(size_el, "height").text = str(height)

    ET.SubElement(root, "version").text = "1.1"

    for track in sorted(task["tracks"], key=lambda t: t["id"]):
        t_el = ET.SubElement(root, "track")
        t_el.set("id", str(track["id"]))
        t_el.set("label", track["label"])
        t_el.set("source", track.get("source", "auto"))
        declared = {spec.name: spec for spec in task["labels"]}
        for fr in sorted(track["shapes"]):
            shape = track["shapes"][fr]
            im = ET.SubElement(t_el, "image")
            im.set("id", str(fr))
            im.set("frame", str(fr))
            im.set("group", "0")
            im.set("source", track.get("source", "auto"))
            im.set("outside", "1" if shape.get("outside") else "0")
            im.set("occluded", "1" if shape.get("occluded") else "0")
            im.set("keyframe", str(int(shape.get("keyframe", 1))))
            im.set("label", track["label"])
            im.set("width", str(shape.get("width", width)))
            im.set("height", str(shape.get("height", height)))
            attrs = sanitize_attrs(track["label"], shape.get("attrs", {}), task["labels"]) \
                if track["label"] in declared else {}
            shape["attrs"] = attrs
            for name, value in sorted(attrs.items()):
                a = ET.SubElement(im, "attribute")
                a.set("name", name)
                a.text = str(value)
            _write_shape(im, shape, width, height)

    _indent(root)
    ET.ElementTree(root).write(path, encoding="utf-8", xml_declaration=True)
    return path


def _clamp_points(pts: list, width: int, height: int) -> list:
    """Khép hình vào trong khung hình (Road v2.0 mục 2.3: "Khép polygon trong khung hình").

    Điểm sinh ra từ xấp xỉ đa giác, nhiễu mô phỏng hoặc trung bình hình học có thể
    vượt 1–3 px ra ngoài mép; CVAT nhận nhưng ảnh dựng lại sẽ bị cắt lệch.
    """
    if width <= 0 or height <= 0:
        return list(pts)
    right, bottom = float(width - 1), float(height - 1)
    return [(min(max(float(x), 0.0), right), min(max(float(y), 0.0), bottom)) for x, y in pts]


def _write_shape(parent: ET.Element, shape: dict, width: int = 0, height: int = 0) -> None:
    stype = shape["type"]
    pts = _clamp_points(shape["points"], width, height)
    if stype not in SHAPE_TYPES:
        raise ValueError(f"kiểu hình không hỗ trợ: {stype}")
    el = ET.SubElement(parent, stype)
    if stype == "rectangle":
        (x1, y1), (x2, y2) = pts
        x2, y2 = max(x2, x1 + 1.0), max(y2, y1 + 1.0)
        for name, value in (("xtl", x1), ("ytl", y1), ("xbr", x2), ("ybr", y2)):
            ET.SubElement(el, name).text = _fmt(value)
    else:
        ET.SubElement(el, "points").text = " ".join(f"{_fmt(x)},{_fmt(y)}" for x, y in pts)


def _indent(elem: ET.Element, level: int = 0) -> None:
    pad = "\n" + "  " * level
    if len(elem):
        if not elem.text or not elem.text.strip():
            elem.text = pad + "  "
        for child in elem:
            _indent(child, level + 1)
        if not child.tail or not child.tail.strip():
            child.tail = pad
    if level and (not elem.tail or not elem.tail.strip()):
        elem.tail = pad


# --------------------------------------------------------------------------- #
# Đọc tệp
# --------------------------------------------------------------------------- #
def read_task(path: str | Path) -> dict:
    root = ET.parse(Path(path)).getroot()
    task = new_task()

    specs = []
    for lab in root.findall("./meta/task/labels/label") + root.findall("./meta/job/labels/label"):
        attrs = []
        for a in lab.findall("attributes/attribute"):
            attrs.append(
                LabelAttr(
                    name=a.findtext("name", ""),
                    default=a.findtext("default_value", ""),
                    input_type=a.findtext("input_type", "select"),
                    values=(a.findtext("values", "") or "").split(),
                    mutable=a.findtext("mutable", "true") == "true",
                )
            )
        specs.append(
            LabelSpec(lab.findtext("name", ""), lab.findtext("type", "polygon"),
                      lab.findtext("color", "ffffff"), attrs)
        )
    if specs:
        task["labels"] = specs

    task["name"] = (
        root.findtext("./meta/task/name")
        or root.findtext("./meta/job/name")
        or Path(path).stem
    )

    for el in root.findall("track") + root.findall("trackbox"):
        track = {"id": int(el.get("id", "0")), "label": el.get("label", ""),
                 "source": el.get("source", "manual"), "shapes": {}}
        top_attrs = {a.get("name") or (a.text or ""): (a.text or "")
                     for a in el.findall("attribute")}
        for im in el.findall("image"):
            shape = _read_shape(im)
            if shape is None:
                continue
            shape["outside"] = im.get("outside", "0") == "1"
            shape["occluded"] = im.get("occluded", "0") == "1"
            shape["keyframe"] = int(im.get("keyframe", "1"))
            shape["attrs"] = dict(top_attrs)
            shape["attrs"].update(
                {a.get("name") or (a.text or ""): (a.text or "") for a in im.findall("attribute")}
            )
            track["shapes"][int(im.get("frame", im.get("id", "0")))] = shape
        task["tracks"].append(track)

    # Định dạng "CVAT for images 1.1": <image> ở gốc, hình vẽ nằm trong <tag>.
    for im in root.findall("image"):
        shapes = []
        for stype in SHAPE_TYPES:
            for _ in im.findall(stype):
                s = _read_shape(im, force=stype)
                if not s:
                    continue
                s["label"] = im.get("label", "")
                s["outside"] = False
                s["occluded"] = im.get("occluded", "0") == "1"
                s["keyframe"] = 1
                s["attrs"] = {}
                shapes.append(s)
        task["images"].append(
            {"id": int(im.get("id", "0")), "frame": int(im.get("frame", im.get("id", "0"))),
             "filename": im.get("filename", ""),
             "width": int(im.get("width", "0") or 0), "height": int(im.get("height", "0") or 0),
             "shapes": shapes}
        )
    return task


def _read_shape(parent: ET.Element, force: str | None = None) -> dict | None:
    for stype in ([force] if force else SHAPE_TYPES):
        el = parent.find(stype)
        if el is None:
            continue
        if stype == "rectangle":
            def num(tag: str) -> float:
                txt = el.findtext(tag)
                return float(txt) if txt else float(el.get(tag, "0"))
            pts = [(num("xtl"), num("ytl")), (num("xbr"), num("ybr"))]
        else:
            raw = el.findtext("points") or el.get("points") or ""
            pts = []
            for pair in raw.split():
                x, _, y = pair.partition(",")
                pts.append((float(x), float(y)))
        if not pts:
            return None
        return {"type": stype, "points": pts}
    return None


# --------------------------------------------------------------------------- #
# Nội suy theo frame (mô phỏng cách CVAT nội suy shape giữa hai keyframe)
# --------------------------------------------------------------------------- #
def expand_track(track: dict, last_frame: int | None = None) -> dict:
    """Trả về ``{frame: Shape}`` cho mọi frame mà track hiện diện."""
    keys = sorted(track["shapes"])
    if not keys:
        return {}
    if last_frame is None:
        last_frame = keys[-1]
    out: dict[int, dict] = {}
    for i, k in enumerate(keys):
        s0 = track["shapes"][k]
        if s0.get("outside"):
            continue
        k_next = keys[i + 1] if i + 1 < len(keys) else None
        end = k_next if k_next is not None else last_frame + 1
        s1 = track["shapes"].get(k_next) if k_next is not None else None
        if s1 is not None and s1.get("outside"):
            s1 = None
        span = max(1, end - k)
        for f in range(k, end):
            out[f] = _lerp(s0, s1, (f - k) / span) if s1 is not None else dict(s0)
    return out


def _same_geom(a: dict, b: dict) -> bool:
    return a["type"] == b["type"] and len(a["points"]) == len(b["points"])


def _lerp(a: dict, b: dict, t: float) -> dict:
    if not _same_geom(a, b):
        return dict(a)
    out = dict(a)
    out["points"] = [
        (round(ax + (bx - ax) * t, 2), round(ay + (by - ay) * t, 2))
        for (ax, ay), (bx, by) in zip(a["points"], b["points"])
    ]
    out["keyframe"] = 0  # frame do CVAT nội suy, không phải điểm đặt tay
    return out


def task_last_frame(task: dict) -> int:
    fr = [img["frame"] for img in task["images"]]
    for track in task["tracks"]:
        fr.extend(track["shapes"])
    return max(fr) if fr else 0


def task_num_frames(task: dict) -> int:
    return task_last_frame(task) + 1


def task_size(task: dict) -> tuple[int, int]:
    for img in task["images"]:
        if img.get("width") and img.get("height"):
            return int(img["width"]), int(img["height"])
    for track in task["tracks"]:
        for shape in track["shapes"].values():
            if shape.get("width") and shape.get("height"):
                return int(shape["width"]), int(shape["height"])
    return 1280, 720


def per_frame_shapes(task: dict) -> dict:
    """``{frame: [Shape]}`` gồm cả track (đã nội suy) và nhãn tĩnh kiểu images."""
    last = task_last_frame(task)
    out: dict[int, list] = {}
    for track in task["tracks"]:
        for fr, shape in expand_track(track, last).items():
            s = dict(shape)
            s["label"] = track["label"]
            s["track_id"] = track["id"]
            out.setdefault(fr, []).append(s)
    for img in task["images"]:
        for shape in img.get("shapes", []):
            out.setdefault(img["frame"], []).append(dict(shape))
    return out


# --------------------------------------------------------------------------- #
# Cấu hình lớp nhãn — lấy từ CVAT project của lớp, không tự bịa tên thuộc tính
# --------------------------------------------------------------------------- #
#: Tệp cấu hình nhãn xuất từ CVAT project (nguồn sự thật của lớp).
SUBMISSION_LABELS = Path(__file__).resolve().parents[2] / "submission" / "cvat_labels.json"

CORE_CLASSES = ("drivable", "lane", "road_curb", "traffic_light", "traffic_sign")

#: Bản dựng sẵn, khớp 1-1 với ``submission/cvat_labels.json``, dùng khi thiếu tệp.
_BUILTIN = [
    LabelSpec("drivable", "polygon", "ac73ed",
              [LabelAttr("area_type", "direct", "select", ["direct", "alternative"], False)]),
    LabelSpec("lane", "polyline", "36ddf5", [
        LabelAttr("position", "L1", "select", ["L1", "R1", "L2", "R2", "other"], False),
        LabelAttr("style", "solid", "select", ["solid", "dashed"], False),
        LabelAttr("color", "white", "select", ["white", "yellow", "other"], False),
        LabelAttr("kind", "single", "select", ["single", "double"], False),
    ]),
    LabelSpec("road_curb", "polyline", "ffcc51", []),
    LabelSpec("traffic_light", "rectangle", "9ce969",
              [LabelAttr("color", "unknown", "select",
                         ["unknown", "red", "yellow", "green", "off"], True)]),
    LabelSpec("traffic_sign", "rectangle", "ff78a8",
              [LabelAttr("group", "other", "select",
                         ["other", "prohibitory", "mandatory", "warning",
                          "information", "supplementary"], False)]),
]

COLORS = {spec.name: spec.color for spec in _BUILTIN}

_LABELS_CACHE: list | None = None


def builtin_labels() -> list[LabelSpec]:
    return [copy.deepcopy(spec) for spec in _BUILTIN]


def load_labels(path: str | Path | None = None) -> list[LabelSpec]:
    """Đọc ``cvat_labels.json`` (mục Labels của CVAT project) thành ``LabelSpec``."""
    p = Path(path) if path else SUBMISSION_LABELS
    if not p.exists():
        return builtin_labels()
    data = json.loads(p.read_text(encoding="utf-8-sig"))
    specs = []
    for item in data:
        attrs = [
            LabelAttr(
                name=a["name"],
                default=a.get("default_value", ""),
                input_type=a.get("input_type", "select"),
                values=list(a.get("values") or []),
                mutable=bool(a.get("mutable", False)),
            )
            for a in item.get("attributes", [])
        ]
        specs.append(LabelSpec(item["name"], item["type"],
                               str(item.get("color", "ffffff")).lstrip("#"), attrs))
    return specs


def default_labels() -> list[LabelSpec]:
    """Cấu hình đang dùng: tệp CVAT project nếu có, ngược lại bản dựng sẵn."""
    global _LABELS_CACHE
    if _LABELS_CACHE is None:
        _LABELS_CACHE = load_labels()
    return [copy.deepcopy(spec) for spec in _LABELS_CACHE]


def attr_vocab(labels: list | None = None) -> dict:
    """``{nhãn: {thuộc tính: [giá trị]}}`` — bỏ ``occluded`` vì là cờ có sẵn của CVAT."""
    labels = labels or default_labels()
    return {
        spec.name: {a.name: a.vocab for a in spec.attributes if a.name != "occluded"}
        for spec in labels
    }


def sanitize_attrs(label: str, attrs: dict, labels: list | None = None) -> dict:
    """Giữ lại thuộc tính đã khai báo và có giá trị trong từ vựng; bỏ phần còn lại.

    Bộ phát hiện dùng vài trường nội bộ (``side`` của bó vỉa để ghớp track,
    ``truncated``…) không tồn tại trong CVAT project. Lọc ở đây để tệp ghi ra
    luôn import được, thay vì âm thầm sinh thuộc tính lạ.
    """
    specs = {spec.name: spec for spec in (labels or default_labels())}
    spec = specs.get(label)
    if spec is None:
        return {}
    allowed = {a.name: (a.vocab or [a.default]) for a in spec.attributes}
    out: dict = {}
    for name, vocab in allowed.items():
        value = (attrs or {}).get(name)
        if value in vocab:
            out[name] = value
        elif vocab:
            out[name] = vocab[0]
    return out
