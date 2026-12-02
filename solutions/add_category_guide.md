# 새 분류 추가하기

1. 폴더를 만든다.

   ```bash
   mkdir -p solutions/{Category_Name}
   touch solutions/{Category_Name}/.gitkeep
   ```

2. `scripts/build.py`의 `CATEGORIES`에 한 줄을 추가한다. 순서대로 폴더 이름, 화면에 보일 이름, 묶음(탐색/그래프/자료구조/최적화/기법)이다.

   ```python
   ("Category_Name", "분류이름", "기법"),
   ```

3. `python3 scripts/build.py`를 실행한다. README의 분류 표와 찾아보기 페이지의 필터에 자동으로 나타난다.

README의 배지나 표를 손으로 고칠 필요는 없다.
