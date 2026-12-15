-- 권한까지 회수: GRANT OPTION FOR 없이 회수해 KIM 자신의 조회·추가 권한까지 사라진다
REVOKE SELECT, INSERT ON 게시글 FROM KIM CASCADE;
-- CASCADE 빠짐: KIM 이 LEE 에게 준 권한이 있어 에러가 난다
REVOKE GRANT OPTION FOR SELECT, INSERT ON 게시글 FROM KIM;
-- 조회만: 추가 권한은 여전히 다시 줄 수 있다
REVOKE GRANT OPTION FOR SELECT ON 게시글 FROM KIM CASCADE;
-- LEE 의 권한만 회수: LEE 의 권한은 사라지지만 KIM 은 여전히 권한을 나눠 줄 수 있다
REVOKE SELECT ON 게시글 FROM LEE;
