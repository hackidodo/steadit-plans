# 스테딧 계획 저장소

안드로이드 앱 스테딧에서 가져올 수 있는 시험과 대회 일정입니다. (Exam and race schedules for the Steadit Android app, in Korean.)

날짜는 각 파일의 `source`에 적은 곳에서 `checked` 날짜에 옮겨 적었습니다. 일정은 바뀔 수 있으니 접수하기 전에 공식 공지를 확인해 주세요.

## 가져오는 방법

- **앱에서 바로:** 목표 → 계획 가져오기 → 저장소에서 찾기
- **파일로 받기:** 아래 표에서 계획을 열고 오른쪽 위의 다운로드 버튼을 누른 뒤, 앱의 계획 가져오기 → '휴대폰에 있는 계획 파일 열기'로 엽니다.

추가하기 전에 필요한 일정만 고를 수 있고, 새 목표로 만들거나 기존 목표에 넣을 수 있습니다.

## 등록된 계획

<!-- plans -->
### 2027년

| 계획 | 내용 | 목표일 |
|---|---|---|
| [한국사능력검정시험 제82회](plans/2027/korean-history/round-82.json) | 심화 · 접수 1/12~1/19 · 시험 2/13 | 2027-02-13 |
| [2027 대구마라톤](plans/2027/daegu-marathon/race.json) | 대회 2/28(일) 08:00 · 풀코스, 10km, 건강달리기 · 정기 접수 마감 | 2027-02-28 |
| [2027 서울마라톤](plans/2027/seoul-marathon/race.json) | 대회 3/21(일) · 풀코스, 10km · 정기 접수 마감 | 2027-03-21 |
| [한국사능력검정시험 제83회](plans/2027/korean-history/round-83.json) | 심화·기본 · 접수 4/20~4/27 · 시험 5/23 | 2027-05-23 |
| [정보처리기사 2027년 제1회](plans/2027/engineer-information-processing/round-1.json) | 필기 접수 1/18~1/21 · 필기 2/12~3/2 · 실기 4/18 | 2027-06-11 |
| [한국사능력검정시험 제84회](plans/2027/korean-history/round-84.json) | 심화·기본 · 접수 7/6~7/13 · 시험 8/7 | 2027-08-07 |
| [정보처리기사 2027년 제2회](plans/2027/engineer-information-processing/round-2.json) | 필기 접수 4/12~4/15 · 필기 5/7~5/26 · 실기 7/10 | 2027-09-10 |
| [한국사능력검정시험 제85회](plans/2027/korean-history/round-85.json) | 심화 · 접수 9/6~9/13 · 시험 10/16 | 2027-10-16 |
| [한국사능력검정시험 제86회](plans/2027/korean-history/round-86.json) | 심화 · 접수 11/2~11/9 · 시험 11/27 | 2027-11-27 |
| [정보처리기사 2027년 제3회](plans/2027/engineer-information-processing/round-3.json) | 필기 접수 7/20~7/23 · 필기 8/13~9/1 · 실기 11/6 | 2027-12-31 |
<!-- /plans -->

## 계획을 등록하는 방법

파일은 `plans/<연도>/<종류>/<이름>.json`에 둡니다. 연도는 목표일(`due`)의 연도이고, 종류는 시험이나 대회 하나를 가리킵니다.

```text
plans/
└── 2027/
    ├── korean-history/                    한국사능력검정시험
    │   ├── round-82.json
    │   └── round-83.json
    ├── engineer-information-processing/   정보처리기사
    │   └── round-1.json
    └── seoul-marathon/                    서울마라톤
        └── race.json
```

1. 앱에서 목표를 펼치고 계획 공유 → 파일로 저장을 누릅니다. 완료 표시나 운동 기록은 파일에 들어가지 않지만, 메모는 들어가므로 공개해도 되는 내용인지 확인합니다.
2. 연도와 종류에 맞는 폴더에 넣습니다. 맞는 폴더가 없으면 새로 만듭니다. 폴더와 파일 이름에는 영문 소문자, 숫자, 하이픈만 씁니다.
3. 파일에 `about`(목록에 보일 한 줄 소개), `source`(일정의 출처), `checked`(확인한 날짜)를 추가합니다.
4. `python3 tools/index.py`를 실행합니다. 파일을 검사하고 `index.json`과 위의 표를 다시 만듭니다.
5. 바뀐 파일을 모두 커밋하고 푸시합니다. 앱의 목록에는 몇 분 안에 반영됩니다.

목표일(`due`)이 지난 계획은 앱의 목록에 나오지 않습니다.

## 해가 바뀌면

1. 새 연도의 폴더를 만들고, 매년 열리는 시험과 대회는 지난해와 같은 종류 이름으로 추가합니다. 예: `plans/2028/seoul-marathon/race.json`
2. 지난 연도의 폴더를 통째로 지웁니다. 예: `git rm -r plans/2027`. 지운 파일은 커밋 기록에서 다시 볼 수 있습니다.
3. `python3 tools/index.py`를 실행하고 커밋합니다.

## 파일 형식

하루짜리 일정은 아래처럼 적습니다. `time`은 0시부터 센 분이고(600 = 10:00), `dday`를 `true`로 두면 남은 날과 캘린더의 ⚑ 표시, 전날 20:00 알림이 추가됩니다.

```json
{
  "steadit_plan": 1,
  "title": "한국사능력검정시험 제82회",
  "due": "2027-02-13",
  "unit": "점",
  "about": "심화 · 접수 1/12~1/19 · 시험 2/13",
  "source": "https://www.historyexam.go.kr/web/info/introduce/schedule",
  "checked": "2026-12-27",
  "category": { "name": "시험", "icon": "pencil", "color": 2 },
  "items": [
    { "title": "시험: 한국사 82회", "note": "신분증", "kind": "CHECK", "start": "2027-02-13", "end": "2027-02-13", "time": 600, "dday": true }
  ]
}
```
