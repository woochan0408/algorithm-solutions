-- 기본값 빠짐: 열은 생기지만 이미 있던 책의 분류가 NULL 로 남는다
ALTER TABLE 도서 ADD 분류 VARCHAR(10);
-- 자료형이 다름: VARCHAR(10) 이 아니라 CHAR(10) 으로 만들었다
ALTER TABLE 도서 ADD 분류 CHAR(10) DEFAULT '일반';
-- 열 이름이 다름: 분류가 아닌 다른 이름으로 열을 만들었다
ALTER TABLE 도서 ADD 종류 VARCHAR(10) DEFAULT '일반';
