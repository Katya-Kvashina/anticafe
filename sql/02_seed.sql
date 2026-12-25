BEGIN;
SET search_path TO anticafe,public;
INSERT INTO cafe_table VALUES (1,4),(2,2),(3,6),(4,4),(5,2),(6,6);
INSERT INTO tariff VALUES ('standard','Стандартный',300,NULL),('capped','Стоп-чек',400,60000);
COMMIT;
