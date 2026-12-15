UPDATE 회원
SET 상태 = '대출정지'
WHERE 회원번호 IN (
    SELECT 회원번호
    FROM 대출
    WHERE 반납일 IS NULL
    GROUP BY 회원번호
    HAVING COUNT(*) >= 2
);
