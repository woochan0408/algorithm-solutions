-- 옵션 빠짐: 권한은 주었지만 KIM 이 다시 줄 수 없다
GRANT SELECT, UPDATE ON 성적 TO KIM;
-- 한 권한에만 옵션: 문장을 둘로 나누면서 UPDATE 에는 재부여를 허용하지 않았다
GRANT SELECT ON 성적 TO KIM WITH GRANT OPTION;
GRANT UPDATE ON 성적 TO KIM;
-- ALL 로 줌: 추가·삭제 권한까지 준다
GRANT ALL ON 성적 TO KIM WITH GRANT OPTION;
-- 다른 표: 성적이 아니라 학생 표의 권한을 주었다
GRANT SELECT, UPDATE ON 학생 TO KIM WITH GRANT OPTION;
