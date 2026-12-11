# 반도체·공장자동화 코드 문제 아이디어 (명세)

구현은 별도 작업자가 한다. 언어는 파이썬 기준으로 적었다. 모든 데이터는 **가상의 값**이며, 실제 설비·회사의 형식과 다를 수 있다.
아래 예시 입력·출력은 참고 구현으로 검산했다. 관련 개념서 주제는 `books/semi-basics.json`의 lesson id로 표시했다.

---

## 1. HSMS 메시지 헤더 해석

- **배우는 개념**: HSMS 메시지 = 길이 4바이트 + 헤더 10바이트(세션 ID 2 · W비트+스트림 1 · 펑션 1 · PType 1 · SType 1 · System Bytes 4) + 데이터. SType 이름, W비트. (`hsms-connection`, `secs-ii`)
- **함수**: `parse_hsms(data: bytes) -> dict`
  - 반환 키: `length`, `session_id`, `w`(bool), `stream`, `function`, `ptype`, `stype`, `stype_name`, `system`, `data`(bytes)
  - `stype_name`: 0 `Data`, 1 `Select.req`, 2 `Select.rsp`, 3 `Deselect.req`, 4 `Deselect.rsp`, 5 `Linktest.req`, 6 `Linktest.rsp`, 7 `Reject.req`, 9 `Separate.req`, 그 밖 `Unknown`
- **예시**
  - 입력 `bytes.fromhex("0000000AFFFF0000000500000007")`
    → `{"length": 10, "session_id": 65535, "w": False, "stream": 0, "function": 0, "ptype": 0, "stype": 5, "stype_name": "Linktest.req", "system": 7, "data": b""}`
  - 입력 `bytes.fromhex("0000000C0000810D000000000001" + "0100")` (S1F13 W, 본문 `<L [0]>`)
    → `length 12, w True, stream 1, function 13, stype 0 ("Data"), system 1, data b"\x01\x00"`
- **경계 사례**
  - 14바이트 미만 → `ValueError`
  - 길이 필드 ≠ 실제 남은 바이트 수 → `ValueError`
  - PType ≠ 0 → `ValueError("unsupported ptype")`
  - 정의되지 않은 SType(예: 8) → 오류 없이 `stype_name = "Unknown"`
  - 스트림 바이트 0x81과 0x01 구별(W비트만 다름)

## 2. SECS-II 아이템 디코딩

- **배우는 개념**: 형식 바이트 = 형식 코드 6비트 + 길이 바이트 수 2비트, 리스트 길이는 원소 개수, 나머지는 바이트 수, 빅엔디언. (`secs-ii`)
- **함수**: `decode_item(data: bytes, offset: int = 0) -> tuple[dict, int]`
  - 반환: (`{"type": 형식 이름, "value": 값}`, 다음 offset)
  - 지원 형식(8진 코드): L 00, B 10, BOOLEAN 11, A 20, I8 30, I1 31, I2 32, I4 34, F8 40, F4 44, U8 50, U1 51, U2 52, U4 54
  - 값: L → 하위 아이템 리스트, A → str, B → int 리스트, BOOLEAN → bool 리스트, 숫자 → 숫자 리스트(배열 아이템이므로 값이 하나여도 리스트)
- **예시**
  - `010241044C4F5431B10400000003` → `({"type": "L", "value": [{"type": "A", "value": "LOT1"}, {"type": "U4", "value": [3]}]}, 14)`
  - `A5020A14` → `({"type": "U1", "value": [10, 20]}, 4)`
  - `0100` → `({"type": "L", "value": []}, 2)`
  - `910440200000` → `({"type": "F4", "value": [2.5]}, 6)`
- **경계 사례**
  - 길이 바이트 2개: `42 01 00` + 'A' 256개 → ASCII 길이 256, 다음 offset 259
  - 길이 바이트 수가 0인 형식 바이트 → `ValueError`
  - U4인데 데이터 길이가 4의 배수가 아님 → `ValueError`
  - 데이터가 중간에 끊김(선언 길이보다 짧음) → `ValueError`
  - 리스트 안의 리스트(중첩) 재귀 처리
  - (확장) 같은 구조를 다시 바이트로 만드는 `encode_item`을 짝으로 두고 왕복 테스트

## 3. 설비 이벤트 로그에서 랏별 공정 시간 계산

- **배우는 개념**: S6F11 공정 시작·종료 이벤트, Track-in/out, 설비 사이클 타임. (`gem-events`, `oee-metrics`)
- **함수**: `lot_process_times(events: list[dict]) -> dict`
  - 입력 항목: `{"time": "2026-12-01T09:00:00", "eqp": "WB-01", "event": "PROCESS_START" | "PROCESS_END", "lot": "LOT-A"}`
  - 반환: `{"done": [{"lot", "eqp", "start", "end", "minutes"}...], "open": [{"lot", "eqp", "start"}...], "anomalies": [문자열...]}` — `done`은 시작 시각 순
- **예시** (날짜 생략)
  - 입력: 09:00 WB-01 START LOT-A / 09:05 WB-02 START LOT-B / 09:42 WB-01 END LOT-A / 10:10 WB-02 END LOT-B / 10:15 WB-01 START LOT-C
  - 출력: `done` = LOT-A·WB-01·42.0분, LOT-B·WB-02·65.0분 / `open` = LOT-C·WB-01
- **경계 사례**
  - 입력이 시간순이 아님 → 정렬 후 처리
  - START 없는 END → `anomalies`에 기록하고 건너뜀
  - 같은 (lot, eqp)의 START가 같은 시각으로 두 번 → 중복 수신으로 보고 하나만 사용
  - 같은 (lot, eqp)의 START가 다른 시각으로 두 번 → `anomalies`에 기록, 나중 START 사용
  - 같은 랏이 다른 설비를 차례로 거침 → 설비별로 별도 기록

## 4. 설비 상태 로그를 SEMI E10 시간으로 집계

- **배우는 개념**: E10 여섯 상태(생산 PRD · 대기 SBY · 엔지니어링 ENG · 계획 정지 SDT · 고장 정지 UDT · 계획 없음 NST), 업타임·운영 시간. (`e10-states`)
- **함수**: `e10_summary(log: list[tuple[str, str]], window_start: str, window_end: str) -> dict`
  - `log`의 각 항목 `(시각, 상태)`는 "이 시각부터 이 상태"라는 뜻이다. 다음 항목 시각(또는 창 끝)까지 지속된다.
  - 반환: `{"minutes": {상태: 분}, "uptime_ratio": (PRD+SBY+ENG) ÷ (창 길이 − NST)}` (소수 넷째 자리 반올림)
- **예시**
  - 창 08:00~12:00, 로그 `[("07:30","SBY"), ("08:30","PRD"), ("10:00","UDT"), ("10:45","PRD"), ("11:30","SDT")]`
  - 출력: `minutes = {"SBY": 30, "PRD": 135, "UDT": 45, "SDT": 30}`, `uptime_ratio = 0.6875`
- **경계 사례**
  - 창보다 앞선 항목은 창 시작에서 잘라 반영(예시의 07:30 SBY)
  - 창 시작 전에 항목이 하나도 없으면 첫 항목 전까지는 `"UNKNOWN"`으로 집계
  - 여섯 상태 밖의 코드 → `ValueError`
  - 시각이 거꾸로 가는 로그 → `ValueError`
  - 창 전체가 NST → `uptime_ratio = None` (0으로 나누기 방지)

## 5. 알람 빈도 이상 감지와 알람 지속 시간

- **배우는 개념**: S5F1 알람 발생(SET)·해제(CLEAR) 쌍, 열린 알람, 반복 알람 감지(FDC의 아주 작은 모형). (`gem-events`, `fdc-rms`)
- **함수**: `alarm_report(alarms: list[dict], window_min: int, threshold: int) -> dict`
  - 입력 항목: `{"time", "eqp", "alid", "code": "SET" | "CLEAR"}`
  - 반환: `{"bursts": [{"eqp", "alid", "window_start", "count"}], "durations": {(eqp, alid): [분...]}, "open": [{"eqp", "alid", "since"}], "anomalies": [...]}`
  - 버스트: 같은 (eqp, alid)의 SET 시각 중 어떤 시작 시각 t에 대해 `t ≤ x < t + window_min`인 SET이 `threshold`개 이상이면 그 첫 t를 한 번만 보고
- **예시** (window_min=10, threshold=3)
  - 입력: WB-01/1001 SET 09:00, CLEAR 09:02, SET 09:04, CLEAR 09:05, SET 09:08, CLEAR 09:15 / WB-02/2001 SET 09:01
  - 출력: `bursts` = WB-01/1001, 09:00, 3회 / `durations[("WB-01",1001)] = [2, 1, 7]` / `open` = WB-02/2001 since 09:01
- **경계 사례**
  - SET 없는 CLEAR → `anomalies`에 기록하고 무시
  - 이미 열린 알람에 SET이 또 옴(중복 보고) → 횟수에 세지 않음
  - 창 경계: 정확히 `t + window_min` 시각의 SET은 같은 창에 넣지 않음
  - 입력이 시간순이 아님 → 정렬 후 처리

## 6. OEE 계산과 입력 검증

- **배우는 개념**: OEE = 가용성 × 성능 × 품질, 각 요소의 분모. (`oee-metrics`)
- **함수**: `oee(planned_min, downtime_min, ideal_ct_min, total_count, good_count) -> dict`
  - 반환: `{"availability", "performance", "quality", "oee"}` (소수 넷째 자리 반올림)
- **예시**
  - `oee(500, 50, 0.5, 810, 729)` → `{"availability": 0.9, "performance": 0.9, "quality": 0.9, "oee": 0.729}`
  - `oee(480, 0, 1.0, 400, 400)` → `{"availability": 1.0, "performance": 0.8333, "quality": 1.0, "oee": 0.8333}`
- **경계 사례**
  - `downtime_min > planned_min` 또는 음수 입력 → `ValueError`
  - 실제 가동 시간 0(전부 정지) → 성능을 계산하지 않고 `performance = 0.0`, `oee = 0.0`
  - 성능 > 1 → 이상 사이클 타임이 잘못된 것이므로 `ValueError`
  - `good_count > total_count` → `ValueError`
  - `total_count = 0` → `quality = 0.0`, `oee = 0.0`

## 7. 랏 계보로 역추적·순추적

- **배우는 개념**: 웨이퍼 → 스트립 → 유닛, 자재 랏 투입, 역추적(불량 → 원인)·순추적(원인 → 영향 범위). (`lot-tracking`)
- **함수**
  - `trace_back(edges: list[tuple[str, str]], node: str) -> list[str]` — 모든 조상(정렬)
  - `trace_forward(edges, node: str, prefix: str = "U-") -> list[str]` — 후손 중 `prefix`로 시작하는 것(정렬)
  - `edges`의 각 항목은 `(부모, 자식)`
- **예시**
  - edges: W-01→S-01, W-01→S-02, W-02→S-02, EPX-7→S-01, EPX-7→S-03, W-03→S-03, S-01→U-001, S-01→U-002, S-02→U-003, S-03→U-004 (EPX-7은 가상의 접착제 자재 랏)
  - `trace_back(edges, "U-003")` → `["S-02", "W-01", "W-02"]`
  - `trace_forward(edges, "EPX-7")` → `["U-001", "U-002", "U-004"]`
- **경계 사례**
  - 없는 노드 → `[]`
  - 한 스트립에 여러 웨이퍼의 다이가 섞임(S-02) → 조상 모두 반환
  - 잘못된 데이터로 순환이 있어도 무한 반복하지 않음(방문 집합)
  - 같은 간선 중복 → 결과에 중복 없음

## 8. HSMS 연결 상태와 T6·T7 타임아웃 시뮬레이션

- **배우는 개념**: NOT_CONNECTED → NOT_SELECTED → SELECTED, T7(선택 대기), T6(링크테스트 응답 대기). (`hsms-connection`, `hsms-timeouts`)
- **함수**: `simulate(events: list[tuple[int, str]], t6: int = 5, t7: int = 10) -> list[tuple[int, str, str]]`
  - 이벤트: `connect`, `select_rsp`, `linktest_sent`, `linktest_rsp`, `tick`(시간만 흐름)
  - 반환: 상태가 바뀔 때마다 `(시각, 새 상태, 이유)`. 타임아웃은 다음 이벤트를 처리하기 전에 검사하고, 바뀐 시각은 **기한 시각**(예: 보낸 시각 + T6)으로 적는다.
- **예시**
  - `[(0,"connect"), (2,"select_rsp"), (30,"linktest_sent"), (31,"linktest_rsp"), (60,"linktest_sent"), (66,"tick")]`
    → `[(0,"NOT_SELECTED","connect"), (2,"SELECTED","select"), (65,"NOT_CONNECTED","T6")]`
  - `[(0,"connect"), (12,"tick")]` → `[(0,"NOT_SELECTED","connect"), (10,"NOT_CONNECTED","T7")]`
- **경계 사례**
  - T7이 지난 뒤 온 `select_rsp` → 무시(이미 끊김)
  - 대기 중인 링크테스트가 없는데 온 `linktest_rsp` → 무시
  - NOT_CONNECTED에서 `connect` 외 이벤트 → 무시
  - (확장) 끊긴 뒤 `t5`(기본 10초) 안에 온 `connect`를 "T5 위반"으로 표시

## 9. 스풀·재전송으로 들어온 이벤트 중복 제거

- **배우는 개념**: 적어도 한 번 전달, 멱등 처리, 수신 시각이 아닌 발생 시각 기준 기록, 스풀링. (`comm-failure`)
- **함수**: `dedupe_events(received: list[dict]) -> dict`
  - 입력 항목: `{"eqp", "ceid", "lot", "event_time", "recv_time", "qty"}` (qty는 없을 수 있음)
  - 고유 키: `(eqp, ceid, lot, event_time)`
  - 반환: `{"events": 발생 시각 순 고유 이벤트, "duplicates": 개수, "conflicts": [같은 키인데 값이 다른 항목], "qty_by_lot": PROCESS_END 기준 랏별 수량}`
- **예시**
  - 입력
    1. WB-01 · PROCESS_END · LOT-A · 발생 09:42 · 수신 09:42 · 240
    2. WB-01 · PROCESS_END · LOT-B · 발생 10:30 · 수신 11:05 · 238 (스풀)
    3. WB-01 · PROCESS_END · LOT-A · 발생 09:42 · 수신 11:05 · 240 (중복)
    4. WB-01 · PROCESS_START · LOT-C · 발생 10:40 · 수신 11:05
  - 출력: `events` = LOT-A END(09:42), LOT-B END(10:30), LOT-C START(10:40) / `duplicates` = 1 / `conflicts` = [] / `qty_by_lot` = `{"LOT-A": 240, "LOT-B": 238}`
- **경계 사례**
  - 같은 키인데 qty가 다름 → 처음 것을 유지하고 `conflicts`에 기록
  - 수신 순서와 발생 순서가 다름 → 결과는 발생 시각 순
  - 같은 랏의 같은 이벤트가 다른 발생 시각으로 두 번(재작업 등) → 중복이 아니라 두 건
  - 빈 입력 → 모두 빈 값

## 10. SPC 관리도 신호 찾기

- **배우는 개념**: 관리 한계 ±3σ, 한계 밖 점, 중심선 한쪽 연속 점(런). 관리 한계와 규격 한계의 구별. (`reliability-spc`)
- **함수**: `spc_signals(values: list[float], cl: float, sigma: float, run: int = 7) -> list[dict]`
  - 규칙 `out`: `|값 − cl| > 3σ` (한계와 같으면 신호 아님)
  - 규칙 `run`: 중심선 같은 쪽 연속 `run`개에 처음 도달한 인덱스에서 한 번 보고. 중심선과 같은 값은 런을 끊는다. 런이 끊긴 뒤 다시 `run`개가 되면 다시 보고.
  - 반환: `[{"index", "rule"}]` (인덱스 순, 같은 인덱스면 rule 이름 순)
- **예시**
  - `values = [50, 51, 49, 52, 48, 50.5, 50.2, 50.8, 51.1, 50.9, 51.4, 51.7, 57, 50]`, `cl = 50`, `sigma = 2`
  - 출력: `[{"index": 11, "rule": "run"}, {"index": 12, "rule": "out"}]` (한계 44~56, 인덱스 5~11이 7연속 위쪽, 57은 한계 밖)
- **경계 사례**
  - `sigma <= 0` → `ValueError`
  - 빈 리스트 → `[]`
  - 정확히 56.0 → `out` 아님
  - 한계 밖 점이 런을 이어 가는 경우 두 신호를 모두 보고
  - (확장) X̄ 관리도: 개별 σ와 표본 크기 n을 받아 σ/√n으로 한계를 계산
