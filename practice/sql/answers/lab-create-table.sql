CREATE TABLE 수강 (
    수강번호 INT PRIMARY KEY,
    학번 INT NOT NULL,
    과목코드 CHAR(4) NOT NULL,
    학점 INT DEFAULT 3,
    성적 INT CHECK (성적 BETWEEN 0 AND 100),
    FOREIGN KEY (학번) REFERENCES 학생(학번),
    FOREIGN KEY (과목코드) REFERENCES 과목(과목코드)
);
