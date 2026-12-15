-- 열 이름을 바꾸지 않음: 뷰의 열 이름이 사번·이름·급여로 남아 번호·성명·연봉으로 조회할 수 없다
CREATE VIEW 개발부사원 AS SELECT 사번, 이름, 급여 FROM 사원 WHERE 부서 = '개발';
-- WHERE 빠짐: 모든 부서의 사원이 뷰에 보인다
CREATE VIEW 개발부사원 (번호, 성명, 연봉) AS SELECT 사번, 이름, 급여 FROM 사원;
-- 표로 복사: 뷰가 아니라 데이터를 복사한 새 표를 만들었다. 원래 표가 바뀌어도 따라 바뀌지 않는다
CREATE TABLE 개발부사원 AS SELECT 사번 AS 번호, 이름 AS 성명, 급여 AS 연봉 FROM 사원 WHERE 부서 = '개발';
-- 다른 부서: 개발이 아닌 부서의 사원을 골랐다
CREATE VIEW 개발부사원 (번호, 성명, 연봉) AS SELECT 사번, 이름, 급여 FROM 사원 WHERE 부서 <> '개발';
