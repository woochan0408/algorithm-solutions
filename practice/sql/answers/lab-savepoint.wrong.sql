-- COMMIT 빠짐: 확정하지 않아 마지막 ROLLBACK 이 이체와 계좌 개설까지 모두 취소한다
UPDATE 계좌 SET 잔액 = 잔액 - 50000 WHERE 계좌번호 = 'A-100';
UPDATE 계좌 SET 잔액 = 잔액 + 50000 WHERE 계좌번호 = 'B-200';
SAVEPOINT SP1;
DELETE FROM 계좌 WHERE 잔액 < 100000;
ROLLBACK TO SP1;
INSERT INTO 계좌 (계좌번호, 예금주, 잔액) VALUES ('D-400', '오세린', 10000);
ROLLBACK;
-- 저장점으로 돌아가지 않음: 저장점만 만들고 돌아가지 않아 DELETE 가 그대로 확정된다
UPDATE 계좌 SET 잔액 = 잔액 - 50000 WHERE 계좌번호 = 'A-100';
UPDATE 계좌 SET 잔액 = 잔액 + 50000 WHERE 계좌번호 = 'B-200';
SAVEPOINT SP1;
DELETE FROM 계좌 WHERE 잔액 < 100000;
INSERT INTO 계좌 (계좌번호, 예금주, 잔액) VALUES ('D-400', '오세린', 10000);
COMMIT;
ROLLBACK;
-- 저장점을 DELETE 뒤에: 저장점이 DELETE 뒤에 있어 돌아가도 DELETE 가 취소되지 않는다
UPDATE 계좌 SET 잔액 = 잔액 - 50000 WHERE 계좌번호 = 'A-100';
UPDATE 계좌 SET 잔액 = 잔액 + 50000 WHERE 계좌번호 = 'B-200';
DELETE FROM 계좌 WHERE 잔액 < 100000;
SAVEPOINT SP1;
ROLLBACK TO SP1;
INSERT INTO 계좌 (계좌번호, 예금주, 잔액) VALUES ('D-400', '오세린', 10000);
COMMIT;
ROLLBACK;
-- (나)에서 전체 ROLLBACK: 저장점이 아니라 처음으로 되돌려 이체까지 취소된다
UPDATE 계좌 SET 잔액 = 잔액 - 50000 WHERE 계좌번호 = 'A-100';
UPDATE 계좌 SET 잔액 = 잔액 + 50000 WHERE 계좌번호 = 'B-200';
SAVEPOINT SP1;
DELETE FROM 계좌 WHERE 잔액 < 100000;
ROLLBACK;
INSERT INTO 계좌 (계좌번호, 예금주, 잔액) VALUES ('D-400', '오세린', 10000);
COMMIT;
ROLLBACK;
-- (가)에서 COMMIT: 이체는 확정되지만 DELETE 를 되돌릴 저장점이 없다
UPDATE 계좌 SET 잔액 = 잔액 - 50000 WHERE 계좌번호 = 'A-100';
UPDATE 계좌 SET 잔액 = 잔액 + 50000 WHERE 계좌번호 = 'B-200';
COMMIT;
DELETE FROM 계좌 WHERE 잔액 < 100000;
INSERT INTO 계좌 (계좌번호, 예금주, 잔액) VALUES ('D-400', '오세린', 10000);
COMMIT;
ROLLBACK;
