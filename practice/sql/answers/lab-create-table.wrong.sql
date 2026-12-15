-- 외래 키 빠짐: 학번과 과목코드가 다른 표를 참조한다는 선언이 없다
CREATE TABLE 수강 (수강번호 INT PRIMARY KEY, 학번 INT NOT NULL, 과목코드 CHAR(4) NOT NULL, 학점 INT DEFAULT 3, 성적 INT CHECK (성적 BETWEEN 0 AND 100));
-- NOT NULL 빠짐: 학번과 과목코드에 값이 없어도 들어간다
CREATE TABLE 수강 (수강번호 INT PRIMARY KEY, 학번 INT, 과목코드 CHAR(4), 학점 INT DEFAULT 3, 성적 INT CHECK (성적 BETWEEN 0 AND 100), FOREIGN KEY (학번) REFERENCES 학생(학번), FOREIGN KEY (과목코드) REFERENCES 과목(과목코드));
-- 기본값과 범위 검사 빠짐: 학점의 기본값과 성적의 범위 조건을 넣지 않았다
CREATE TABLE 수강 (수강번호 INT PRIMARY KEY, 학번 INT NOT NULL, 과목코드 CHAR(4) NOT NULL, 학점 INT, 성적 INT, FOREIGN KEY (학번) REFERENCES 학생(학번), FOREIGN KEY (과목코드) REFERENCES 과목(과목코드));
-- 기본 키 빠짐: 수강번호를 기본 키로 정하지 않았다
CREATE TABLE 수강 (수강번호 INT, 학번 INT NOT NULL, 과목코드 CHAR(4) NOT NULL, 학점 INT DEFAULT 3, 성적 INT CHECK (성적 BETWEEN 0 AND 100), FOREIGN KEY (학번) REFERENCES 학생(학번), FOREIGN KEY (과목코드) REFERENCES 과목(과목코드));
