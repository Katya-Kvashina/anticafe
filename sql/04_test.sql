-- Запуск psql -v ON_ERROR_STOP=1 -f sql/04_test.sql после schema и seed.
BEGIN;
SET search_path TO anticafe,public;
DO $$
DECLARE rid bigint; rid2 bigint; vid bigint; total bigint; failed boolean;
BEGIN
  INSERT INTO visit_request(arrival_at,guest_count,tariff_id)
  VALUES('2026-12-21 10:00+03',2,'capped') RETURNING request_id INTO rid;
  INSERT INTO visit_request(arrival_at,guest_count,tariff_id)
  VALUES('2026-12-21 10:01+03',3,'standard') RETURNING request_id INTO rid2;
  failed:=false;
  BEGIN
     PERFORM register_visit(rid2,2,'2026-12-21 10:01+03');
  EXCEPTION WHEN raise_exception THEN failed:=true;
  END;
  IF NOT failed THEN RAISE EXCEPTION 'Test: capacity failure not detected'; END IF;
  vid:=register_visit(rid,1,'2026-12-21 10:00+03');
  failed:=false;
  BEGIN
     PERFORM register_visit(rid2,1,'2026-12-21 10:01+03');
  EXCEPTION WHEN raise_exception THEN failed:=true;
  END;
  IF NOT failed THEN RAISE EXCEPTION 'Test: double booking'; END IF;
  total:=finish_visit(vid,'2026-12-21 13:20+03');
  IF total<>120000 THEN RAISE EXCEPTION 'Test: cap %',total; END IF;
  IF confirm_payment(vid,'2026-12-21 13:20+03','card',false)<>0 THEN RAISE EXCEPTION 'Test: retry'; END IF;
  IF EXISTS(SELECT 1 FROM available_tables WHERE table_id=1) THEN RAISE EXCEPTION 'Test: prematurely freed'; END IF;
  PERFORM confirm_payment(vid,'2026-12-21 13:20+03','card',true);
  IF NOT EXISTS(SELECT 1 FROM available_tables WHERE table_id=1) THEN RAISE EXCEPTION 'Test: not freed'; END IF;
  failed:=false;
  BEGIN
     PERFORM confirm_payment(vid,'2026-12-21 13:20+03','card',true);
  EXCEPTION WHEN raise_exception THEN failed:=true;
  END;
  IF NOT failed THEN RAISE EXCEPTION 'Test: double payment'; END IF;
  PERFORM reject_request(rid2);
  RAISE NOTICE 'SQL smoke tests passed';
END $$;
ROLLBACK;
