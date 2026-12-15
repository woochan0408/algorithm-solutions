-- ALL 을 회수: 남겨야 할 조회·추가 권한까지 사라진다
REVOKE ALL ON 주문 FROM PARK;
-- FROM 대신 TO: 회수할 때는 FROM 을 쓴다. TO 로 쓰면 실행되지 않는다
REVOKE UPDATE, DELETE ON 주문 TO PARK;
-- 한 권한만: 삭제 권한이 남는다
REVOKE UPDATE ON 주문 FROM PARK;
-- 다른 사용자: PARK 이 아니라 LEE 의 권한을 거뒀다
REVOKE SELECT ON 주문 FROM LEE;
