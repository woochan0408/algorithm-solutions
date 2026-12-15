-- 사용자에게 직접 줌: 역할을 만들지 않고 두 사람에게 권한을 직접 주었다
GRANT SELECT, UPDATE ON 도서 TO YOON, SEO;
-- 역할을 만들지 않음: CREATE ROLE 없이 역할에 권한을 주었다. 없는 역할을 사용자에게 줄 수 없어 에러가 난다
GRANT SELECT, UPDATE ON 도서 TO LIBRARIAN;
GRANT LIBRARIAN TO YOON, SEO;
-- 역할을 주지 않음: 역할에 권한은 묶었지만 사용자에게 역할을 주지 않았다
CREATE ROLE LIBRARIAN;
GRANT SELECT, UPDATE ON 도서 TO LIBRARIAN;
-- 역할에 권한이 없음: 역할을 만들어 사용자에게 주었지만 역할에 권한을 묶지 않았다
CREATE ROLE LIBRARIAN;
GRANT LIBRARIAN TO YOON, SEO;
