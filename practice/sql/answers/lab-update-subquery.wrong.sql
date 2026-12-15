-- = NULL 로 비교: NULL 은 = 로 비교할 수 없어 서브쿼리가 아무 행도 돌려주지 않는다
UPDATE 회원 SET 상태 = '대출정지' WHERE 회원번호 IN (SELECT 회원번호 FROM 대출 WHERE 반납일 = NULL GROUP BY 회원번호 HAVING COUNT(*) >= 2);
-- 반납 여부를 안 봄: 반납한 대출까지 세어 대출이 2건 이상인 회원을 모두 정지한다
UPDATE 회원 SET 상태 = '대출정지' WHERE 회원번호 IN (SELECT 회원번호 FROM 대출 GROUP BY 회원번호 HAVING COUNT(*) >= 2);
-- 2권 초과: > 2 로 써서 정확히 2권인 회원이 빠진다
UPDATE 회원 SET 상태 = '대출정지' WHERE 회원번호 IN (SELECT 회원번호 FROM 대출 WHERE 반납일 IS NULL GROUP BY 회원번호 HAVING COUNT(*) > 2);
