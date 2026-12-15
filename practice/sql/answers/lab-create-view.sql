CREATE VIEW 개발부사원 (번호, 성명, 연봉) AS
SELECT 사번, 이름, 급여
FROM 사원
WHERE 부서 = '개발';
