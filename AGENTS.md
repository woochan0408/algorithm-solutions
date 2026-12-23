# Algorithm Solution Workflow

## 저장소 구조

- `solutions/<분류>/` · `SQL/solves/` — 풀이 글(직접 쓰는 원본)
- `data/problems.json` · `data/sql.json` — **문제 목록의 원본.** 난이도·출처·날짜·메모가 여기에 있다. (다시 풀 문제 표시는 여기에 없다 — 아래 "기록 동기화")
- `scripts/add.py` — 풀이를 목록에 등록
- `scripts/build.py` — 목록 검사, `README.md` · `LIST.md` · `SQL/README.md` 생성, 찾아보기 페이지(`_site/`) 생성
- `scripts/solve.py` — 풀이 한 번의 기록(시작 시각·코드·힌트·제출)과 리뷰 글 뼈대·벨로그 최종본 받기·등록. `solve` 스킬이 쓴다. 기록은 `private/solve/`에 두고 올리지 않는다.
- `site/template.html` — 찾아보기 페이지 화면
- `practice/problems/` · `practice/worker.js` — 자작 문제와 브라우저 채점기(예전 `coding-practice` 저장소의 연습장을 합친 것). 문제 파일은 `practice/tools/build_problems.py`가 만든다.
- `practice/code/` · `practice/tools/build_code.py` — C·Java 코드 읽기 문제(출력 쓰기·빈칸 채우기)의 원본과 빌드 도구. 아래 "코드 읽기 문제"
- `practice/harness.py` — 파이썬 채점 하니스. 브라우저 채점기와 `scripts/lc_build.py`가 같은 파일을 쓴다.
- `practice/lc/` — 리트코드 연습 문제. **암호화된 파일만 있다.** 원본은 `private/lc/`(gitignore, 저장소에 올리지 않는다).
- `practice/theory-lock/` · `site/theory.js` · `site/kit/` · `scripts/theory_build.py` · `scripts/theory_lock.py` — 이론 탭(책장: 정보처리기사·CS·도커 등 책마다 개념서·문제집·모의고사). **암호화된 파일만 있다.** 원본은 `private/theory/`(gitignore). 아래 "이론 탭"
- `README.md` · `LIST.md` · `SQL/README.md` — **자동 생성 결과물. 직접 고치지 않는다.**

찾아보기 페이지: https://woochan0408.github.io/algorithm-solutions/

`main`에 올리면 GitHub Actions(`.github/workflows/deploy.yml`)가 목록을 검사하고 README를 다시 만들어 커밋한 뒤 페이지를 배포한다. 검사에서 오류가 나면 배포하지 않는다.

## 사용자가 문제 풀이용 Markdown 표 행을 보내면

예시:

```md
| 구현 | Lv.1 | <a href="https://school.programmers.co.kr/learn/courses/30/lessons/468371?language=python3" target="_blank">🚦 노란불 신호등</a> | Prog | <a href="./solutions/Implementation/노란불신호등_468371.md">풀&#8288;이</a> | 2026&#8209;07&#8209;23 |  |  |
```

### 필수 작업 순서

1. 다른 파일을 확인하거나 수정하기 전에 저장소 루트에서 `git pull --rebase origin main`을 먼저 실행한다. (Actions가 README를 커밋하므로 원격이 앞서 있는 경우가 많다.)
2. 표 행의 풀이 링크에서 저장 경로와 파일명을 추출한다.
   - 저장소 루트: `/Users/woochan0408/Desktop/코딩`
   - 다운로드 폴더: `/Users/woochan0408/Downloads`
3. 다운로드 폴더에서 풀이 링크의 파일명과 정확히 일치하는 `.md` 파일을 찾는다.
4. 대상 디렉터리가 없으면 생성하고, 다운로드한 파일을 표에 적힌 저장소 경로로 이동한다.
   - 기존 대상 파일을 확인 없이 덮어쓰지 않는다.
   - 정확히 일치하는 파일이 없거나 후보가 여러 개라 판단하기 어려우면 임의 선택하지 않고 사용자에게 알린다.
5. 표 행을 그대로 넘겨 목록에 등록한다. **README.md에 행을 직접 넣지 않는다.**

   ```bash
   python3 scripts/add.py '<사용자가 보낸 표 행 전체>'
   ```

   - 알고리즘 행(8칸)과 SQL 행(7칸)을 모두 받는다. 분류는 풀이 파일의 폴더에서 읽는다.
   - "이미 등록된 풀이"라고 나오면 중복 추가하지 않고 사용자에게 알린다.
6. `python3 scripts/build.py`를 실행해 검사와 README 갱신을 한다.
7. 다음 항목을 검증한다.
   - `scripts/build.py`가 "검사 통과"로 끝난다.
   - 새 문제가 `README.md`의 "최근 푼 문제" 표 맨 위에 있다(날짜가 가장 최근일 때).
   - `git diff --check`가 통과한다.
   - `git status --short`로 의도한 파일만 변경되었는지 확인한다(풀이 파일, `data/*.json`, 생성된 README·LIST).

### 표 행 없이 등록할 때

```bash
python3 scripts/add.py --file solutions/DP/문제이름_1234.md --title "문제 이름" --emoji 🧩 \
  --url https://boj.kr/1234 --source 백준 --tier G4 --date 2026-12-02 --comment "메모"
```

난이도는 백준 `G4`(또는 solved.ac 숫자 `12`), 프로그래머스 `Lv.2`, 그 밖은 적은 글자 그대로 저장된다. 메모를 고칠 때는 `data/*.json`의 해당 항목을 직접 고친 뒤 `scripts/build.py`를 실행한다. 표 행의 마지막 칸(다시 풀기)과 `--retry`는 더는 쓰지 않는다. 다시 풀 문제는 페이지의 풀이 화면에서 표시한다.

## 자작 문제 (페이지에서 직접 푸는 문제)

- 자작 문제는 페이지 안에서 풀고 채점한다. 백준·프로그래머스 문제는 "문제 풀러 가기"로 해당 사이트에 보낸다.
- 새 자작 문제는 `practice/tools/build_problems.py`의 `PROBLEMS`에 추가하고 `python3 practice/tools/build_problems.py`를 실행한다. `practice/problems/<id>.json`과 `index.json`이 만들어진다.
- 풀이 글이 아직 없어도 목록에 "풀이 글 없음"으로 나타난다.
- 자작 문제의 풀이 글을 등록할 때는 `--practice <id>`를 붙이거나, 등록 뒤 `data/problems.json`의 해당 항목에 `"practice": "<id>"`를 넣는다. 그래야 풀이와 문제가 한 줄로 묶인다.
- 풀이 시간·제출 기록은 브라우저(localStorage `cp:v1`)에 저장되고, 로그인하면 계정별로 동기화된다(아래 "기록 동기화"). 저장소에는 올라가지 않는다.

### 자작 문제를 풀고 정리하는 순서

1. **벨로그에 풀이 글 하나만 발행한다.** 문제 설명 글은 따로 올리지 않는다.
   - 제목: `자작 문제 <이모지> <문제 이름> 파이썬`
   - 본문 첫 줄: `> 문제: [자작 문제 <이모지> <문제 이름>](https://woochan0408.github.io/algorithm-solutions/#solve/<id>)` — 문제 링크는 연습 페이지다.
   - 본문은 `solutions/prompt.md`의 문제 리뷰 포맷(제목 줄 제외). Chrome(`--chrome`)으로 velog.io/write에서 작성·발행한다.
2. 같은 내용으로 저장소 풀이 md(`solutions/<분류>/<문제이름>_자작.md`)를 만들고 `scripts/add.py ... --source 자작 --practice <id> --url <연습 페이지 링크>`로 등록한 뒤 `scripts/build.py`를 실행한다.
3. **커밋하지 않고 기다린다.** 사용자가 벨로그에서 느낀점이나 다른 부분을 다듬은 뒤 알려 주면, 벨로그 글을 다시 읽어 저장소 md에 반영한다.
4. 반영 후 커밋·푸시까지 한다. 문제를 풀 때마다 커밋이 하나씩 남아야 한다(GitHub 잔디).

### 코드 읽기 문제 (C · Java: 출력 쓰기 · 빈칸 채우기)

정보처리기사 실기처럼 코드를 손으로 따라가 답을 쓰는 문제다. 브라우저에 C·Java 실행기가 없으므로 **페이지에서는 실행하지 않고 글자로 채점**하고, 대신 빌드할 때 실제로 컴파일·실행해 정답을 확인한다.

- 문제 하나가 `practice/code/<id>.md`다(id는 `c-…` 또는 `java-…`, 파일 이름과 같다). 머리말 `- id` · `- lang`(c|java) · `- kind`(trace 출력 쓰기 | blank 빈칸 채우기) · `- level`(1~3) · `- topic`, 구획 `## 문제 설명` · `## 코드` · `## 출력` · (`## 빈칸` · `## 오답`) · `## 해설`. 형식은 `practice/tools/build_code.py` 머리말에 있다.
- 빈칸은 코드 안에 주석 한 쌍으로 표시한다: `sum += /*①*/arr[i]/*①*/;`. 원본이 그대로 컴파일되고, 페이지에서는 그 자리가 빈칸 상자로 보인다. `## 빈칸`에는 `① 정답 | 같은 뜻의 다른 답`, `## 오답`에는 넣으면 컴파일이 안 되거나 출력이 달라지는 답을 적는다.
- 빌드: `uv run --no-project --with-requirements requirements.txt python practice/tools/build_code.py`(clang · javac 필요). 코드를 돌린 출력이 `## 출력`과 같은지, 빈칸의 다른 답을 넣어도 같은 출력인지, 오답은 걸러지는지 검사한 뒤 `practice/problems/<id>.json`과 `index.json`의 항목(`kind` · `lang`이 붙는다)을 쓴다. 검사만 하려면 `python3 practice/tools/build_code.py --check [id…]`. `build_problems.py`는 `kind`가 있는 색인 항목을 그대로 둔다.
- 채점(`site/template.html`의 `codeGo`): 출력 쓰기는 줄마다 견준다(앞뒤 공백과 겹친 공백은 정리, 줄 수가 다르면 틀림. 정답은 보여 주지 않고 어느 줄이 다른지만 알린다). 빈칸 채우기는 빈칸마다 공백과 끝의 `;`를 지우고 인정 답과 견준다. 답은 한 줄에 하나씩, `①`을 앞에 붙여도 된다. 해설은 "해설" 버튼(두 번 누름)과 정답 화면에서 연다.
- 목록에서는 알고리즘 탭의 분류 `C 코드 읽기` · `Java 코드 읽기`로 묶인다(README의 분류에는 넣지 않는다). Java 코드는 `public class Main` 하나에 담고, 정의되지 않은 동작·주소 값처럼 실행마다 달라지는 출력은 쓰지 않는다.

### 자작 SQL 문제

- 문제 글(벨로그에 올린 것과 같은 형식의 Markdown)을 `practice/sql/<이름>.md`로 넣고 `practice/sql/index.json`에 `id`(반드시 `sql-`로 시작)·`title`·`emoji`·`src`·`date`·`url`을 한 줄 추가한다.
- 문제 글에는 `## ✅ 예시 결과` 표와 `## 💻 실습 코드`의 ```` ```sql ```` 블록(CREATE·INSERT)이 있어야 한다. 실습 코드로 표를 만들고, 제출한 쿼리의 결과를 예시 결과 표와 비교해 채점한다(행 순서 포함, 숫자는 값으로 비교).
- 실행은 브라우저 안의 SQLite(sql.js)에서 한다. `practice/sqlcompat.js`가 MySQL과의 차이를 메운다: `/`는 소수 나눗셈, `DIV`, `DATE_FORMAT`·`YEAR`·`MONTH`·`DATEDIFF`·`TIMESTAMPDIFF`·`DATE_ADD(…, INTERVAL n 단위)`·`IF`·`LEFT`·`RIGHT`·`CONCAT`·`GREATEST`·`LEAST`·`REGEXP`·`REGEXP_LIKE(값, 식, 'c')` 등. `DELETE p1 FROM 표 p1 JOIN …`과 `(SELECT …) UNION (SELECT …)`도 SQLite 문법으로 바꿔 실행한다. 지원하지 않는 것: `날짜 + INTERVAL 1 DAY` 꼴, `FIELD()`, 사용자 변수.
- 제목이 `## 기대 출력`, `## SQL 작성용 CREATE & INSERT`인 글도 읽는다. 기대 결과는 제목 바로 아래 첫 표만 쓴다.
- 문제 글의 정렬 규칙이 두 가지로 읽혀 예시 표의 두 행 순서가 바뀌어도 정답이어야 하면 `index.json`에 `"altSwap": [[행, 행]]`(0부터 센 행 번호)을 적는다.
- 풀이 글을 등록할 때는 `data/sql.json`의 해당 항목에 `"practice": "sql-…"`를 넣는다.

### SQL 실습 문제 (SELECT가 아닌 문장: DML · DDL · DCL · TCL)

- 문제 글에 `## ✅ 실행 후 결과`(예시 결과 대신) · `## 💻 실습 코드` · `## 🔎 확인 쿼리`(```` ```sql ```` 블록, SELECT 하나)를 둔다. 페이지는 **제출한 문장 뒤에 확인 쿼리를 이어 실행**해 그 결과를 "실행 후 결과" 표와 견준다("실행" 버튼도 확인 쿼리의 결과를 보여 준다). 결과 표는 한 행 이상이어야 한다(비어 있으면 아무 문장이나 통과한다). `index.json`의 `template`이 시작 코드, `kw`의 첫 값이 `DML`·`DDL`·`DCL`·`TCL`, `domain`은 `정처기 실습`, 파일 이름은 `lab-…`이다.
- 권한·트랜잭션은 `practice/sqlcompat.js`가 흉내 낸다(SQLite에는 사용자와 권한이 없다). 이런 문장이 하나라도 있을 때만 문장을 하나씩 나눠 실행하고, 없으면 예전처럼 통째로 실행한다.
  - `GRANT` · `REVOKE`는 표 `_grants(grantor, grantee, priv, obj, col, opt)`에, `CREATE ROLE` · `CREATE USER`는 `_roles` · `_users`에 적는다. 이름은 영문 대문자로 저장한다(`kim` → `KIM`). 확인 쿼리는 이 표를 조회한다.
  - 처음 접속한 사용자는 `ADMIN`이고 `CONNECT kim;`으로 바꾼다. 관리자(`ADMIN` · `DBA` · `ROOT` · `SYSTEM` · `SYS`)가 아니면 `WITH GRANT OPTION`으로 받은 권한만 다시 줄 수 있다. `ALL`은 SELECT · INSERT · UPDATE · DELETE 네 줄로 풀린다. `UPDATE(성적)`처럼 열 권한은 `col`에, 역할 부여는 `priv = 'ROLE'`, 시스템 권한은 `obj = ''`로 적힌다. `SHOW GRANTS [FOR 사용자]`도 된다.
  - `REVOKE`는 그 사용자가 남에게 다시 준 권한이 있으면 `CASCADE` 없이는 오류다(`CASCADE`면 사슬을 따라 함께 회수). `REVOKE GRANT OPTION FOR …`는 권한은 남기고 다시 줄 권한만 뺀다. 이 약속은 문제 글의 조건에 적어 준다.
  - `COMMIT` · `ROLLBACK` · `SAVEPOINT` · `ROLLBACK TO`: 이런 문장이 있으면 첫 문장부터 트랜잭션이 열린 것으로 친다(자동 커밋 꺼짐). `DROP TABLE|VIEW … CASCADE|RESTRICT`: RESTRICT는 참조하는 뷰·외래 키가 있으면 오류, CASCADE는 참조하는 뷰까지 지운다. `CREATE OR REPLACE VIEW`, `AUTO_INCREMENT`, `TRUNCATE TABLE`, `ALTER TABLE 표 ADD (열 정의)`도 받는다. 뷰의 `WITH CHECK OPTION`은 받기만 하고 검사하지 않는다.
  - 받지 못하는 것: `ALTER TABLE … MODIFY / ADD CONSTRAINT`, `CREATE DOMAIN`, `INSERT … VALUES (…, DEFAULT, …)`.
  - 채점은 확인 쿼리의 결과만 본다. 글의 조건("문장 하나로" 등)을 어긴 답도 결과가 같으면 통과한다.
- 정답·오답은 다른 자작 SQL과 같이 `practice/sql/answers/`에 두고 `node scripts/sql_verify.mjs`로 검사한다. 실습 문제의 오답은 실행 오류가 나도 걸러진 것으로 친다.

## 이론 탭 (단답·서술·코드 결과 문제와 개념서)

코딩 문제가 아닌 공부(자격증·CS·면접)를 책으로 읽고 문제로 풀고 채점한다. 첫 화면은 책장이고, 책 안은 `개념서 · 문제집 · 모의고사` 세 칸이다. 책 하나가 `private/theory/<책 id>/` 폴더 하나다(**저장소에 올리지 않는다**). `python3 scripts/theory_lock.py`가 검사한 뒤 암호화해 `practice/theory-lock/`에 쓰고, 페이지에는 그것만 올라간다. 책·쪽·문제를 쓰는 약속은 `private/theory/BOOKS.md`(책장과 새 문제 유형) · `AUTHORING.md`(쪽) · `QUESTIONS.md`(문제)에 있다.

- `subject.json` — 책 이름·단원·모의고사 형식(`exam`: `label`·`count`·`minutes`·`pass`·`mix`(유형별 문항 수)), 선택으로 `cover`(표지 색)·`order`(책장 순서)·`draft`(참이면 만드는 중인 책: 표지만 "준비 중"으로 실린다. `THEORY_DRAFTS=1`로 빌드하면 미리 본다).
- `questions*.json` · `extra*.json` — 문제 배열(정보처리기사의 Java·C 문제는 `extra-code.json`). `retired.json`의 `ids`는 파일에는 남기고 페이지에만 싣지 않는 문제다.
- `overrides/<단원>.json` — `{문제 id: {explanation, wrong_tip, mnemonic, hints, rubric, accepted}}`. 해설을 고쳐 쓴 것. 문제 id·문제 글·정답은 바꾸지 않고 여기에 덮어쓴다(`accepted`는 더하기만 한다).
- `toc.json` · `lessons/<쪽 id>.html` — 개념서. 쪽 하나가 `site/kit/`의 틀을 쓰는 혼자 열리는 HTML이고, 페이지에서는 iframe으로 뜬다. 쪽의 `stars`가 중요도다(개념서의 `단계순 | 중요도순`). 검사는 `python3 private/theory/check_lesson.py <책 id> [쪽 id…]`. 예전 방식 개념서(`books/`, 화면은 `site/theory-books.js`)는 지금 쓰는 책이 없다(제조 IT 책도 새 방식으로 다시 만들었다. 원본 `private/theory/semi/books/`는 참고용으로만 남아 있다).
- 문제 필드: `id`, `unit`, `type`, `prompt`(마크다운), `answer`, `accepted`(단답·계산·코드 결과에서 인정할 답), `rubric`(서술·면접의 채점 기준 문장), `hints`, `explanation`(마크다운), `wrong_tip`("틀렸다면 이렇게"), `mnemonic`, `difficulty`(1~3), `importance`(1~3), `lesson`(개념서 쪽 id).
- 문제별 빈출 표시 `hot`(1~3): 쪽의 별(`stars` → 문제의 `importance`)이 쪽끼리의 중요도라면, `hot`은 **한 쪽 안에서** 어느 문제가 시험·면접에 더 자주 나오는가다. `private/theory/<책 id>/hot.json`에 `{문제 id: 1|2|3}`으로 두고(없으면 2), 내 문제 묶음은 `private/theory-src/<책 id>/bank/hot.json`에 둔다. 매기고 검사하는 도구는 `python3 scripts/theory_hot.py dump|check|merge <책 id>`(한 쪽의 문제가 4개 이상이면 3은 20~50%, 1은 하나 이상). 새 문제를 더하면 그 쪽의 값을 다시 매긴다.
- 개념서의 **확인 문제**는 그 쪽의 문제를 다 내지 않고 뽑아서 섞어 낸다(`site/theory.js`의 `lqPick`). 개수는 쪽의 별과 문제 수로 정한다(`lqN`: 별 3개 이상 8개·문제가 16개 넘으면 10개, 2개 6~7개, 그 밖은 5개). 틀렸거나 복습할 문제 → 안 푼 문제(빈출 `hot`이 높은 것부터, 유형이 번갈아 나오게) 순으로 채우고 맞힌 문제는 한두 개만 섞는다. 문제가 더 있으면 옆의 "전체 n" 버튼으로 모두 풀 수 있고, 묶음을 다 풀면 "이 개념 더 풀기"가 나온다. 쪽이 끝난 것으로 치는 기준(읽고 그 쪽의 문제를 모두 맞힘)은 그대로다.
- **보는 사람**: 이론 탭은 개인 학습용이라 `site/template.html`의 `TH_OWNER` 아이디로 로그인했을 때만 탭과 `#th` 주소가 열린다(`thOk()`). 자료는 암호화되어 있고(`private/theory/password.txt`에서 만든 열쇠, 프리미엄과 다른 비밀번호), 열쇠는 DB의 `theory_key`에 두어 주인(`premium_users`의 `admin`)에게만 준다(`theory_access()`). 주인이 이론 탭에서 비밀번호를 한 번 입력하면 열쇠가 DB에 올라가고, 그 뒤로는 로그인만으로 열린다. 비밀번호를 바꿔 다시 빌드하면 한 번 더 입력한다. **`private/theory/`와 그 내용을 커밋하거나 채팅에 옮겨 적지 않는다.** `practice/theory-lock/index.json`(책 제목·설명·쪽 수)만 평문이다.
- 유형(`type`): `short` 단답 · `calc` 계산 · `output` 코드·SQL 결과 · `essay` 서술 · `interview` 면접 · `mcq` 객관식(`choices`, `correct` — 배열이면 여러 개 고르기) · `task` 실습 과제·손코딩(모범 답과 견줘 스스로 또는 GPT가 `rubric`으로 채점) · `code` 구현·실습(`practice`가 가리키는 자작 문제를 풀이 화면에서 풀고, 통과한 제출이 있으면 맞힌 것으로 본다. 파이썬 구현, C·Java 코드 읽기, SQL 실습(`sql-…`) 모두 된다).
- **개념서 쪽의 실습 칸**: 쪽에 `code` 유형 문제가 달려 있으면 쪽 아래에 "실습" 칸이 생기고(위쪽 막대의 `실습 n` 버튼으로 내려간다) 거기서 바로 풀이 화면으로 넘어간다. 풀이 화면의 "← 개념서"가 그 쪽으로 돌아온다. 정보처리기사 책의 실습 연결은 `private/theory/ipe/extra-lab.json`에 있다.
- 채점: 단답·계산·코드 결과는 `accepted`와 견준다(단답은 공백·문장부호·대소문자 무시, 코드 결과는 줄 안의 공백만 정리, 계산은 숫자로 비교). 목록에 없는 단답과 서술·면접·실습 과제는 제출하면 코딩 전용 Cloudflare Worker(`grading/worker.mjs`)가 Supabase 로그인과 `theory_access()` 권한을 확인한 뒤 Luna Fast로 채점한다. `OPENAI_API_KEY`는 Worker Secret에만 등록하고 브라우저·저장소·기록 동기화에는 넣지 않는다. 실패한 답은 오답으로 기록하지 않고 다시 채점할 수 있다. 일반 문제의 미완료 답은 해당 탭의 sessionStorage에, 모의고사 답은 시험 기록에 남긴다. 판정은 언제든 직접 바꿀 수 있다.
- 채점 서버 검사는 `node --test grading/worker.test.mjs`, 배포는 `wrangler deploy --config grading/wrangler.jsonc`로 한다. GitHub Pages 배포에는 Worker가 포함되지 않는다.
- 기록은 `cp:v1`의 `th`(문제별 최근 결과·복습 단계·다음 복습일) · `thExams`(이론 모의고사) · `thL`(쪽을 읽은 때) · `thLast`(책마다 마지막으로 보던 쪽과 위치 — "이어서 보기")에 있고 로그인하면 함께 동기화된다. 정렬 선택(`th:view`)은 그 브라우저에만 둔다. 간격 복습은 맞히면 1·3·7·14·30·60일로 늘고, 틀리면 내일 다시 나온다.
- 이론 모의고사는 코딩테스트 모의고사(프리미엄 탭)와 별개다. 과목을 고르고, 과목에 `exam`이 있으면 그 형식(정보처리기사: 20문제·150분)으로 뽑는다. 뽑는 방식은 `추천`(기본) · `안 푼 문제만` · `틀린 문제·복습할 문제만` 가운데 고른다(`site/theory.js`의 `exPick`). 추천은 안 푼 문제를 절반쯤, 틀렸거나 복습할 때가 된 문제를 35%, 틀렸다가 맞힌 지 얼마 안 된 문제 10%, 맞힌 문제 5%로 섞는다(`EX_SHARE`, 어느 상태가 모자라면 다른 상태로 채운다). 어느 방식이든 빈출 3·2·1을 4:2:1의 무게로 뽑고(`IMP_W`. 빈출은 쪽의 별과 문제의 `hot`을 합친 값 `impOf`), 한 단원에 몰리지 않게 단원마다 무게 합에 비례한 몫을 나눠 뽑는다(`takeBalanced`).
- 검사: `python3 scripts/theory_build.py`(문제 형식), `python3 scripts/theory_verify.py private/theory/ipe/extra-code.json`(코드 문제를 실제로 컴파일·실행해 정답과 견준다). 암호화는 `python3 scripts/theory_lock.py`(markdown-it 필요: `pip install -r requirements.txt`). `scripts/build.py --site`는 `practice/theory-lock/`을 `_site/thl/`로 옮기기만 한다. 로컬에서 볼 때는 `THEORY_LOCK_OUT=_site/thl THEORY_LOCK_PASS=<시험용 비밀번호 파일>`로 따로 잠근다(주인으로 로그인한 채 시험용 비밀번호를 넣지 않는다 — DB의 열쇠가 바뀐다. 이미 연 기기의 열쇠를 DB에 올려 두는 동작은 localhost에서는 하지 않는다).
- 암기법은 ①두문자어+전체 뜻 ②연상 단어 ③영어 약어의 정식 명칭만 쓴다. 이미 쓰던 암기법(`폭프나반`, `요설구테유` 등)은 그대로 쓰고, 억지 두문자를 새로 만들지 않는다. 계산은 `공식 + 기호 뜻·단위 + 적용 조건`.
- 기출 문제·덤프와 남의 교안 문장을 그대로 옮기지 않는다(같은 개념·형식의 새 문제, 새 글로). 내 컴퓨터의 경로를 문제나 개념서에 넣지 않는다. 실제 서비스의 내부 구조·수치도 넣지 않되, `jar`(내 프로젝트 책)는 `private/theory/BOOKS.md`에 적은 범위("면접에서 말해도 되는 수준", 키·주소·포트·사용자 데이터·내부 수치 제외)까지 담는다.
- **내 문제 묶음**: 저장소에 올리지 않을 문제(예: 산 문제집)는 `python3 scripts/theory_bank.py <책 id> <문제 JSON>`으로 잠긴 파일(`private/theory-bank/<책 id>.bank`)을 만들고, 주인이 이론 탭의 톱니 → "내 문제 올리기"에서 그 파일을 고른다. DB의 `theory_bank`(주인만 읽고 쓴다, `supabase/schema.sql`)에 책마다 하나씩 올라가고, 책을 열 때 문제집·모의고사에 함께 나온다(단원은 묶음의 `units`). 잠금 비밀번호를 바꾸면 다시 만들어 올린다. 묶음의 원본과 변환 도구는 `private/theory-src/`에 둔다.
- `scripts/theory_import_ipe.py`는 예전 정보처리기사 학습 프로젝트에서 문제를 옮길 때 한 번 쓴 도구다. 지금은 `private/theory/ipe/`가 원본이다.
- 새 책을 다 만들면 `subject.json`의 `draft`를 지우고 `scripts/theory_lock.py`를 다시 돌린 뒤 `practice/theory-lock/`을 커밋한다.

### 자작 SQL 문제의 난이도와 검증

- `practice/sql/index.json`의 `lv`(1~5, 프로그래머스 감각)·`kw`(문법 키워드)·`domain`이 SQL 탭의 필터가 된다.
- 정답·오답 쿼리는 `practice/sql/answers/<이름>.sql`·`<이름>.wrong.sql`에 둔다(페이지에는 실리지 않는다). `node scripts/sql_verify.mjs [id…]`가 페이지와 같은 엔진으로 정답이 예시 결과와 같고 오답이 다른지 검사한다.

## 기록 동기화 (로그인)

- 문제 목록·풀이 글은 저장소에, **개인 기록은 브라우저와 DB에** 있다. 개인 기록: 문제별 초안·타이머·도움 받음, 제출, 모의고사, 다시 풀 문제 표시.
- 원본은 localStorage `cp:v1`이다. 아이디·비밀번호로 로그인하면 Supabase(프로젝트 `algorithm-solutions`)의 `user_records`(사람마다 한 행, `supabase/schema.sql`)와 맞춘다. 로그인하지 않으면 그 브라우저에만 남는다.
- 로그인은 아이디·비밀번호뿐이다(GitHub 로그인 없음). Supabase는 이메일로 계정을 구분하므로 페이지가 `아이디@SYNC.domain` 꼴로 바꿔 넘긴다. 메일은 보내지 않는다 — 대시보드의 Authentication → Sign In / Providers → Email에서 "Confirm email"을 꺼 둔다. 비밀번호를 잊은 사람은 스스로 찾을 수 없고 대시보드에서 재설정해 준다.
- 로그인하지 않아도 모든 기능을 쓸 수 있다. 로그인은 기록을 기기끼리 맞추려는 사람만 한다.
- 설정은 `site/template.html`의 `SYNC`(`url`, `key`, `domain`). `url`·`key`가 비어 있으면 로그인 버튼이 나오지 않는다. `key`는 공개용(anon/publishable) 키만 넣는다. 관리자(service_role) 키는 저장소에 넣지 않는다.
- 기기끼리 엇갈리면 합친다(`mergeStore`): 제출·모의고사는 양쪽 것을 모두 남기고, 초안·타이머·도움 받음·다시 풀 문제는 항목마다 더 최근에 바꾼 쪽(`m`)을 따른다. 끈 표시와 지운 모의고사(`exDel`)도 시각과 함께 남긴다.
- 기록을 지울 때: 합치기만 하므로 한 기기에서 지워도 다른 기기의 기록이 되살아난다. 그래서 `store.cut`(`{th: 시각, p: {문제 id: 시각}}`)에 초기화 시각을 적는다. 그 시각까지의 이론 기록(풀이·읽은 쪽·보던 자리·이론 모의고사)과 그 문제의 제출·초안·타이머는 어느 기기에서 올라와도 버리고(`cutApply`, `Theory.cut`), 그 뒤에 생긴 기록은 남는다. 화면에 버튼은 없고, 주인이 로그인한 브라우저의 콘솔에서 `store.cut`을 적은 뒤 `cutApply(store); saveStore(); syncNow(true)`를 실행한다.
- 다시 풀 문제는 풀이 화면의 "다시 풀 문제" 버튼으로 켜고 끈다. 키는 풀이 파일 경로다. README·LIST에는 나오지 않는다.
- 문제 화면의 "개발자 풀이"는 저장소에 올린 풀이 글을 연다(누가 로그인하든 주인의 풀이).

## 리트코드 연습 (페이지의 "프리미엄" 탭)

기업별 빈도 목록의 문제를 한국어로 옮겨 페이지에서 풀고 채점한다. 개인 학습용이라 문제 글·테스트·기업 목록은 공개 저장소에 평문으로 올리지 않는다.

- 원본: `private/lc/` — `lists.json`(기업별 목록), `problems/p<번호 4자리>.py`(문제 하나), `password.txt`(페이지 비밀번호). **이 폴더와 그 내용을 커밋하거나 채팅에 옮겨 적지 않는다.**
- 빌드: `python3 scripts/lc_build.py` → 검증 후 `practice/lc/`에 암호화해 쓴다. 번호를 붙이면 그 문제만 다시 검증한다(`python3 scripts/lc_build.py 15 146`).
- 제작 중 검증: `python3 scripts/lc_build.py --check 15 146`은 검증만 하고 목록·암호화 파일을 건드리지 않는다(여러 개를 동시에 돌려도 된다). `--built-only <번호…>`는 고른 문제와 이미 빌드한 문제만 다루고, 아직 빌드한 적 없는 다른 파일은 건너뛴다(만드는 중인 파일이 섞여 있을 때).
- 변형 검사: `python3 scripts/lc_mutate.py [번호…]`(제작 중에는 `--check`를 붙인다). 정답 풀이를 한 군데씩 망가뜨려 테스트가 걸러내는지 본다. 살아남은 변형이 "고쳐도 결과가 같은 것"이 아니면 `hidden()`에 그 경계를 찌르는 입력을 넣는다.
- 프리미엄 목록의 마지막 정렬은 해당 브라우저의 `lc:sort`에 둔다. 저장값이 없으면 여러 기업에 나온 순으로 연다.
- 목록의 기간: `lists.json`의 `rank`는 3개월, `rank6`은 6개월, `rank1`은 30일 목록의 순위다. 페이지의 기간 선택(30일·3개월·6개월)이 이 값을 쓴다.
- 빈도·기업 태그: `python3 scripts/lc_meta.py <브라우저 출력 파일…>`이 Chrome에서 읽은 값을 `lists.json`에 합친다. 기업 목록 화면은 **빈도순으로 정렬되어 있지 않으므로**(기본 정렬은 문제 번호순) 순위는 반드시 화면의 빈도 값으로 계산한다. 문제마다 `freq`(기간·기업별 빈도 값, 순위 변화, 급상승, 새로 들어옴), `tags`(문제를 낸 기업 수: 최근 3개월·3~6개월·그 이전), `sim`(비슷한 문제)이 들어간다. 그 밖에 `tc`(기간별 출제 횟수 합), `gf`(전체 기업 기준 빈도), `plans`(공식 학습 묶음), `lvl`(리트코드가 붙인 수준)이 있고, SQL 문제의 원문·스키마는 `private/lc/raw/sql/`에 받아 둔다.
- 모의고사(페이지의 "모의고사" 버튼): 시간을 넣으면 `site/template.html`의 `exPick`이 문제 묶음을 뽑는다. 중요도(`lcImportance`: 3개월 빈도 33% · 30일 15% · 6개월 10% · 전체 기업 빈도 15% · 출제 횟수 17% · 공식 묶음 5% · 급상승 5%)와 내 주제별 실패율, 예상 풀이 시간(난이도·정답률·내 속도)을 쓴다. 기록은 브라우저 localStorage `cp:v1`의 `exams`에 남고, "기록 내보내기"로 글로 복사할 수 있다.
- 문제 본문은 `private/lc/raw/p<번호>.txt`에 받아 둔 것을 쓴다(Chrome에서 읽어 온 원문). 지수 표기는 글로 읽어 오면 `2^n - 1`처럼 풀려 있을 수 있으니 제한사항을 옮길 때 확인한다.
- **볼 수 있는 사람**: DB의 `premium_users` 표에 있는 아이디로 로그인한 사람만 본다. 그 밖에는 목록도 보이지 않는다. 문제 파일은 지금처럼 암호화해 저장소에 올리고, 그것을 푸는 열쇠만 DB(`premium_key`)에 두어 허용된 아이디에게만 준다(`premium_access()`).
- **권한 주기·빼기**: Supabase 대시보드 → Table Editor → `premium_users`에서 아이디(`username`)를 한 줄 추가하거나 지운다. 그 사람이 가입한 뒤에만 넣을 수 있다. `admin`이 참인 줄은 주인이다.
- **비밀번호로 권한 받기**: 로그인한 사람이 프리미엄 탭에서 프리미엄 비밀번호(`password.txt`)를 입력하면 스스로 허용 목록에 오른다(`premium_claim`, `note`가 "비밀번호로 등록"). 비밀번호를 아는 사람은 누구나 권한을 얻으므로, 막으려면 비밀번호를 바꿔 다시 빌드한다.
- **열쇠**: 주인이 로그인한 브라우저에서 프리미엄을 열면 열쇠가 DB에 올라간다. `password.txt`를 바꿔 다시 빌드하면 열쇠가 달라지므로, 주인이 프리미엄 탭에 나오는 칸에 새 비밀번호를 한 번 입력한다. 권한을 뺀 사람이 예전 열쇠를 빼내 두었을 수 있으면 이렇게 열쇠를 바꾼다.
- 프리미엄 문제의 풀이 글은 `--source 리트코드 --url https://leetcode.com/problems/<slug>/description/ --tier Medium --practice lc-<번호>`로 등록한다. 그러면 문제 화면의 "개발자 풀이"가 그 글을 연다.
- 문제를 같이 풀고 정리하는 흐름(힌트 규칙·벨로그·등록·커밋)은 `solve` 스킬(`~/.agents/skills/solve`)에 있다.

### 문제 파일 형식

`ID`, `TITLE`(한국어 제목), `TOPICS`, `PARAMS`, `TEMPLATE`, `DESCRIPTION`, `EDITORIAL`, `SOLUTION`, `EXAMPLES`, `hidden(rng)`가 필수이고, `JUDGE`, `BRUTE`, `WRONG`, `small(rng)`는 선택이다. 기존 파일(`p0001.py`, 클래스 설계는 `p0146.py`, 연결 리스트는 `p0002.py`, 제자리 수정은 `p0026.py`, 정답이 여러 개면 `p0005.py`)을 본으로 삼는다.

- `DESCRIPTION`은 프로그래머스 형식(`문제 설명` · `제한사항` · `입출력 예 설명`). 입출력 예 표는 페이지가 `EXAMPLES`로 만든다. 번역은 직역하지 않고 자연스러운 한국어로 쓰되, 제약 조건과 예시는 원문과 같아야 한다.
- `EXAMPLES`는 리트코드 문제에 적힌 예시와 답 그대로 넣는다. 빌드가 정답 풀이로 이 예시를 다시 풀어 번역·풀이가 원문과 어긋나지 않았는지 확인한다.
- `BRUTE`(뻔하지만 느린 풀이)와 `small(rng)`(작은 무작위 입력)을 함께 써서 정답 풀이와 대조한다. 특별한 이유가 없으면 항상 넣는다.
- `WRONG = [(이름, 코드), …]`에는 흔한 오답 풀이를 두세 개 넣는다. 테스트가 하나라도 걸러내지 못하면 빌드가 실패한다. 오답은 빨리 끝나야 한다(최대 입력에서 끝나지 않는 풀이는 넣지 않는다).
- 입력과 답의 정수는 절댓값 2^53 미만이어야 한다. 브라우저(JS)에서 그보다 큰 정수는 값이 깨져 정답 풀이도 오답 처리된다. 빌드가 검사한다. 큰 중간값을 시험하려면 답만 작게 만든다.
- 압축한 문제 파일은 400KB 이하로 둔다(넘으면 ⚠). 최대 크기 입력은 반복 패턴처럼 압축이 잘 되는 모양으로 넣되, 느린 풀이가 실제로 느려지는 입력이어야 한다.
- `hidden(rng)`에는 경계값, 흔한 오답을 잡는 입력, 제한사항의 최대 크기 입력을 넣는다. 느린 풀이가 통과하지 못해야 하는 문제는 최대 크기 입력으로 걸러낸다.
- `EDITORIAL`은 직접 쓴 한국어 해설(핵심 아이디어 · 풀이 순서 · 복잡도). 리트코드 공식 해설을 옮겨 적지 않는다.
- 채점 방식(`JUDGE`)은 `practice/harness.py` 머리말에 있다: 순서 무관 비교, 실수 오차, 검사 함수, 제자리 수정, 클래스 설계, `ListNode`·`TreeNode` 변환.
- 브라우저의 파이썬은 서너 배 느리고 제출 전체 제한이 30초다. 빌드 출력의 걸린 시간이 4초를 넘으면 테스트를 줄인다.

### SQL 문제 (프리미엄 탭에서 푸는 SQL)

- 문제 파일에 `KIND = "sql"`을 두면 SQL 문제로 빌드한다. 본보기는 `p0175.py`. 항목: `SETUP`(리트코드 예시의 표), `EXPECTED`(예시의 답), `ORDERED`(행 순서 비교 여부), `TESTS`(숨은 데이터 3개 이상), `SOLUTION`(MySQL 쿼리), `WRONG`(오답 쿼리 2개 이상), 선택 `AFTER`(DELETE·UPDATE 문제에서 결과를 확인할 SELECT).
- 빌드는 `scripts/lc_sqlrun.mjs`로 브라우저와 같은 엔진(sql.js + `practice/sqlcompat.js`)을 돌린다. sql.js는 `private/lc/sqltool`에 설치한다: `(cd private/lc/sqltool && npm install sql.js@1.10.3)`.
- 원문과 스키마는 `private/lc/raw/sql/p<번호>.txt`. 함수 본문을 채우는 문제(177)처럼 엔진이 지원하지 않는 문제는 만들지 않는다.
- 모의고사는 SQL 문제를 뽑지 않는다.

### 문제를 추가하는 순서

1. 사용자가 로그인해 둔 Chrome에서 문제 페이지를 열어 본문을 읽는다(기업별 목록과 일부 문제는 프리미엄 전용이라 로그인이 필요하다). 리트코드 API를 직접 호출하지 않는다.
2. `private/lc/lists.json`에서 여러 기업에 겹치는 순(4곳 → 3곳 → 2곳 → 1곳), 같은 겹침이면 빈도 순위가 높은 순으로 고른다. SQL·JS·Shell 문제는 `scripts/lc_build.py`의 `OTHER`에 있고 만들지 않는다.
3. 문제 파일을 쓰고 `python3 scripts/lc_build.py`를 실행한다. 모든 문제가 오류 없이 끝나야 한다.
4. `python3 scripts/build.py --site` 후 `_site`를 로컬 서버로 띄워 브라우저에서 정답 풀이를 제출해 본다.
5. 커밋에는 `practice/lc/`와 도구·화면 변경만 들어간다. `git status --short`에 `private/`가 보이면 안 된다.

기업 목록을 갱신할 때는 Chrome에서 목록을 다시 읽어 `lists.json`을 바꾸고 `fetched` 날짜를 고친다. 목록에서 빠진 문제도 이미 만든 것은 지우지 않는다.

## 새 분류를 추가할 때

`solutions/add_category_guide.md`를 따른다.

## 작업 완료 후 명령어

- 커밋이나 푸시는 사용자가 명시적으로 요청한 경우에만 직접 실행한다.
- 직접 실행하지 않은 경우, 답변 마지막에 사용자가 실행할 수 있는 한 줄 명령어를 반드시 제공한다.
- 모든 저장소 및 파일 위치는 절대경로로 적는다.
- 형식:

```bash
git -C "/Users/woochan0408/Desktop/코딩" add -A "/Users/woochan0408/Desktop/코딩/data" "/Users/woochan0408/Desktop/코딩/README.md" "/Users/woochan0408/Desktop/코딩/LIST.md" "/Users/woochan0408/Desktop/코딩/SQL/README.md" "/Users/woochan0408/Desktop/코딩/<풀이 파일 경로>" && git -C "/Users/woochan0408/Desktop/코딩" commit -m "docs: <문제명> 풀이 추가" && git -C "/Users/woochan0408/Desktop/코딩" push origin main
```

## 푸시 요청을 받은 경우

1. 변경 범위와 현재 브랜치 상태를 확인한다.
2. 원격 변경이 있으면 로컬 변경을 보존하면서 `git pull --rebase origin main`으로 정리한다.
3. 의도한 파일만 스테이징하고 커밋한다.
4. `git push origin main`을 실행한다.
5. 마지막으로 로컬 `main`과 `origin/main`이 동기화되었는지 확인한다.
6. 배포 결과는 `gh run list --workflow deploy.yml --limit 1`로 확인할 수 있다.
