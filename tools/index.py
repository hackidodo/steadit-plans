#!/usr/bin/env python3
"""plans/<연도>/<종류>/의 파일을 검사하고 index.json과 README의 표를 다시 만든다. 파일을 더하거나 고치거나 지운 뒤 실행한다."""
import datetime, itertools, json, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
KINDS = {"STUDY", "RUN", "WEIGHT", "CHECK"}
# 앱의 목록과 README에 나오는 분야의 순서. 여기에 없는 분야는 맨 뒤에 온다.
AREAS = ["한국사·어학", "독서", "국가기술자격", "국가전문자격", "공무원", "보건의료", "학력", "대회"]


def rank(area):
    return (AREAS.index(area) if area in AREAS else len(AREAS), area)


def check(o):
    """앱(readPlan)이 받아들이는 값인지 확인한다. 하나라도 틀리면 앱은 파일 전체를 열지 않는다."""
    def need(ok, why):
        if not ok:
            raise ValueError(why)

    def day(k, v):
        d = datetime.date.fromisoformat(v)
        need(2000 <= d.year <= 2100, f"{k}의 연도가 맞지 않습니다")
        return d

    def num(k, v, lo, hi):
        need(isinstance(v, (int, float)) and not isinstance(v, bool) and lo <= v <= hi, f"{k}은(는) {lo}~{hi}여야 합니다")

    need(o.get("steadit_plan") == 1, "steadit_plan이 1이 아닙니다")
    for k, n in (("title", 100), ("group", 40), ("area", 20), ("about", 200)):
        need(0 < len(o.get(k, "").strip()) <= n, f"{k}을(를) {n}자 이내로 적어 주세요")
    day("due", o["due"])
    c = o.get("category")
    if c:
        need(0 < len(c.get("name", "").strip()) <= 30, "카테고리 이름을 30자 이내로 적어 주세요")
        num("color", c.get("color", 0), 0, 9)
    books, items = o.get("books", []), o.get("items", [])
    need(len(books) <= 3000, "책은 3000권까지 적을 수 있습니다")
    for n, b in enumerate(books, 1):
        need(0 < len(b.get("title", "").strip()) <= 200, f"{n}번째 책의 제목을 200자 이내로 적어 주세요")
        for k, most in (("author", 100), ("press", 100), ("part", 30)):
            need(len(b.get(k, "")) <= most, f"{b['title']}: {k}이(가) {most}자를 넘습니다")
    names = [re.sub(r"[\W_]", "", b["title"]).lower() for b in books]
    need(len(names) == len(set(names)), "같은 책이 두 번 들어 있습니다")
    num("total", o.get("total", 0), 0, 100_000)
    need(isinstance(o.get("total", 0), int), "total은 정수여야 합니다")
    need(isinstance(o.get("pick", False), bool) and not (o.get("pick") and (not books or o.get("total"))), "pick은 책 목록에만 쓰고, total과 함께 쓰지 않습니다")
    need(not books or (c and c.get("icon") == "read" and o.get("unit") == "권"), "책 목록에는 독서 카테고리(icon: read)와 unit '권'이 필요합니다")
    need((0 if books else 1) <= len(items) <= 500, "할 일은 1~500개여야 합니다. 책 목록이 있으면 없어도 됩니다")
    for i in items:
        t = i.get("title", "")
        need(0 < len(t.strip()) <= 100, "할 일의 이름을 100자 이내로 적어 주세요")
        need(len(i.get("note", "")) <= 1000, f"{t}: 메모가 1000자를 넘습니다")
        need(i.get("kind") in KINDS, f"{t}: kind가 맞지 않습니다")
        a, b = day("start", i["start"]), day("end", i["end"])
        need(a <= b, f"{t}: 종료일이 시작일보다 빠릅니다")
        num("time", i.get("time"), 0, 1439)
        week = i.get("perWeek", 0)
        num("perWeek", week, 0, 7)
        if a != b and not week:
            num("days", i.get("days"), 1, 127)
        num("km", i.get("km", 0), 0, 500)
        num("minutes", i.get("minutes", 30), 0 if i["kind"] in ("CHECK", "WEIGHT") or i.get("km") else 1, 1440)
        need(not i.get("dday") or (a == b and not week), f"{t}: dday는 하루짜리 할 일에만 쓸 수 있습니다")


def main():
    plans, bad = [], 0
    for f in sorted(p for p in (ROOT / "plans").rglob("*") if p.is_file() and not p.name.startswith(".")):
        path = f.relative_to(ROOT).as_posix()
        try:
            m = re.fullmatch(r"plans/(\d{4})/[a-z0-9-]{1,40}/[a-z0-9-]{1,40}\.json", path)
            if not m:
                raise ValueError("plans/<연도>/<종류>/<이름>.json에 두고, 종류와 이름은 영문 소문자, 숫자, 하이픈으로 40자 이내여야 합니다")
            if f.stat().st_size > 1 << 20:
                raise ValueError("1MB를 넘습니다")
            o = json.loads(f.read_text("utf-8"))
            check(o)
            if o["due"][:4] != m[1]:
                raise ValueError(f"목표일이 {o['due']}이므로 plans/{o['due'][:4]}/에 두어야 합니다")
            plans.append({"path": path, "title": o["title"], "group": o["group"], "area": o["area"], "about": o["about"], "due": o["due"], "category": o.get("category")})
        except (ValueError, KeyError, TypeError, AttributeError) as e:
            bad += 1
            print(f"{path}: {e!r}" if isinstance(e, KeyError) else f"{path}: {e}", file=sys.stderr)
    if bad:
        sys.exit(f"{bad}개 파일을 고친 뒤 다시 실행해 주세요. index.json은 바꾸지 않았습니다.")
    plans.sort(key=lambda p: (rank(p["area"]), p["due"], p["path"]))
    (ROOT / "index.json").write_text(json.dumps({"steadit_index": 1, "plans": plans}, ensure_ascii=False, indent=2) + "\n", "utf-8")
    cell = lambda t: t.replace("|", "\\|").replace("\n", " ")
    row = lambda p: f"| [{cell(p['title'])}]({p['path']}) | {cell(p['about'])} | {p['due']} |"
    tables = []
    for y, l in itertools.groupby(sorted(plans, key=lambda p: p["due"][:4]), lambda p: p["due"][:4]):
        tables.append(f"### {y}년")
        l = list(l)
        for a in sorted({p["area"] for p in l}, key=rank):
            same = sorted((p for p in l if p["area"] == a), key=lambda p: (p["group"], p["due"], p["path"]))
            tables.append(f"#### {cell(a)}\n\n| 계획 | 내용 | 목표일 |\n|---|---|---|\n" + "\n".join(map(row, same)))
    tables = "\n\n".join(tables)
    r = ROOT / "README.md"
    s = r.read_text("utf-8")
    head, rest = s.split("<!-- plans -->\n", 1)
    tail = rest.split("<!-- /plans -->", 1)[1]
    r.write_text(f"{head}<!-- plans -->\n{tables}\n<!-- /plans -->{tail}", "utf-8")
    print(f"계획 {len(plans)}개를 등록했습니다.")
    old = sorted(d.name for d in (ROOT / "plans").iterdir() if d.is_dir() and d.name < str(datetime.date.today().year))
    if old:
        print(f"지난 연도의 폴더가 있습니다: {', '.join(old)}. 지우고 다시 실행하면 목록에서 빠집니다.")


if __name__ == "__main__":
    main()
