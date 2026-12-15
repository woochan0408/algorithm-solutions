-- CASCADE 빠짐: KIM 이 LEE 에게 다시 준 권한이 있어 회수되지 않고 에러가 난다
REVOKE SELECT ON 급여 FROM KIM;
-- 재부여 권한만 회수: GRANT OPTION FOR 를 붙여 KIM 자신의 조회 권한이 남는다
REVOKE GRANT OPTION FOR SELECT ON 급여 FROM KIM CASCADE;
-- LEE 부터 회수: LEE 와 CHOI 만 회수되고 KIM 의 권한이 남는다
REVOKE SELECT ON 급여 FROM LEE CASCADE;
-- RESTRICT: 이어진 권한이 있으면 회수를 취소하는 옵션이라 에러가 난다
REVOKE SELECT ON 급여 FROM KIM RESTRICT;
