-- Демонстрация на временных данных: после просмотра всё откатывается.
BEGIN;
SET search_path TO anticafe,public;
DO $$
DECLARE rid bigint; vid bigint; total bigint;
BEGIN
  INSERT INTO visit_request(arrival_at,guest_count,tariff_id)
  VALUES('2026-12-21 10:00+03',2,'capped') RETURNING request_id INTO rid;
  vid:=register_visit(rid,2,'2026-12-21 10:00+03');
  total:=finish_visit(vid,'2026-12-21 13:20+03');
  RAISE NOTICE 'Счёт: % коп.',total;
  PERFORM confirm_payment(vid,'2026-12-21 13:20+03','card',true);
END $$;
TABLE visit_request;
TABLE visit;
TABLE payment;
TABLE available_tables;
TABLE paid_revenue;
ROLLBACK;
