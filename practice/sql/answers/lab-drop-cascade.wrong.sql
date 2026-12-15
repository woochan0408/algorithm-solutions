-- 옵션 없음: 표만 지워지고 그 표를 보던 휴면연락처 뷰가 남는다
DROP TABLE 휴면회원;
-- RESTRICT: 참조하는 뷰가 있어 삭제가 취소된다
DROP TABLE 휴면회원 RESTRICT;
-- 뷰만 삭제: 뷰만 지우고 표는 그대로 두었다
DROP VIEW 휴면연락처;
-- 다른 표를 삭제: 회원 표를 CASCADE 로 지워 회원요약 뷰까지 사라진다
DROP TABLE 회원 CASCADE;
