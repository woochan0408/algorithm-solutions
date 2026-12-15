-- UNIQUE 빠짐: 인덱스는 생기지만 같은 이메일이 또 들어갈 수 있다
CREATE INDEX IDX_EMAIL ON 회원(이메일);
-- 다른 열에 만듦: 이메일이 아니라 이름 열에 만들었다
CREATE UNIQUE INDEX IDX_EMAIL ON 회원(이름);
-- 이름이 다름: 인덱스 이름을 다르게 붙였다
CREATE UNIQUE INDEX EMAIL_IDX ON 회원(이메일);
