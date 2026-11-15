# https://accesson.kr/ksppa/assets/pdf/14556/journal-19-1-109.pdf
"""
한국심리학회지(2005) 「한국어 감정단어의 목록 작성과 차원 탐색」 부록1 파서.

논문 PDF의 부록1(16~19p)에 있는 434개 감정단어 표를 CSV로 변환한다.
표 형식 (한 줄에 좌/우 2개 단어):
    단어  원형성  친숙성  쾌-불쾌  활성화    단어  원형성  친숙성  쾌-불쾌  활성화
대표단어 87개는 단어 뒤에 '*' 표시가 붙어있다.

원점수는 1~7 척도. valence/arousal은 (raw-4)/3 으로 -1~+1 정규화.

사용:
    pdftotext -layout -f 16 -l 19 ksppa.pdf appendix.txt
    python parse_paper.py appendix.txt emotions.csv
"""
import csv
import re
import sys

# 단어(한글, 끝에 선택적 *) + 4개 실수
CELL = re.compile(r"([가-힣]+)(\*?)\s+(\d\.\d{2})\s+(\d\.\d{2})\s+(\d\.\d{2})\s+(\d\.\d{2})")


def normalize(raw: float) -> float:
    """1~7 원점수 → -1~+1 (4점=중립)."""
    return round((raw - 4) / 3, 4)


def categorize(valence: float) -> str:
    if valence > 0.05:
        return "긍정"
    if valence < -0.05:
        return "부정"
    return "중립"


def parse(txt_path: str) -> list[dict]:
    rows = []
    with open(txt_path, encoding="utf-8") as f:
        for line in f:
            for m in CELL.finditer(line):
                name, star, proto, fam, val_raw, aro_raw = m.groups()
                val_raw, aro_raw = float(val_raw), float(aro_raw)
                valence, arousal = normalize(val_raw), normalize(aro_raw)
                rows.append({
                    "name": name,
                    "is_representative": bool(star),
                    "prototypicality": float(proto),
                    "familiarity": float(fam),
                    "valence_raw": val_raw,
                    "arousal_raw": aro_raw,
                    "valence": valence,
                    "arousal": arousal,
                    "category": categorize(valence),
                    "source": "KSPPA_2005",
                })
    return rows


def main():
    txt_path, csv_path = sys.argv[1], sys.argv[2]
    rows = parse(txt_path)

    # id 부여 (등장 순서)
    for i, r in enumerate(rows, 1):
        r["id"] = f"E{i:03d}"

    fields = ["id", "name", "is_representative", "prototypicality", "familiarity",
              "valence_raw", "arousal_raw", "valence", "arousal", "category", "source"]
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    reps = sum(r["is_representative"] for r in rows)
    print(f"추출된 단어 수: {len(rows)} (대표단어 {reps}개)")
    print(f"긍정 {sum(r['category']=='긍정' for r in rows)} / "
          f"부정 {sum(r['category']=='부정' for r in rows)} / "
          f"중립 {sum(r['category']=='중립' for r in rows)}")
    print(f"저장: {csv_path}")


if __name__ == "__main__":
    main()
