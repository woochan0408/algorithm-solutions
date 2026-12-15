-- ALL 로 줌: 조회·추가뿐 아니라 수정·삭제 권한까지 준다
GRANT ALL ON 학생 TO PARK, CHOI;
-- 한 사람만: CHOI 에게는 권한을 주지 않았다
GRANT SELECT, INSERT ON 학생 TO PARK;
-- 재부여까지 허용: WITH GRANT OPTION 을 붙여 다시 줄 수 있게 했다
GRANT SELECT, INSERT ON 학생 TO PARK, CHOI WITH GRANT OPTION;
-- 다른 표: 학생이 아니라 성적 표의 권한을 주었다
GRANT SELECT, INSERT ON 성적 TO PARK, CHOI;
-- ON 빠짐: 어느 표의 권한인지 적지 않아 실행되지 않는다
GRANT SELECT, INSERT TO PARK, CHOI;
