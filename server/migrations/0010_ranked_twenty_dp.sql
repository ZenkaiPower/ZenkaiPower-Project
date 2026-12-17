-- Extend the ranked format codes while preserving existing battle records.
DROP INDEX IF EXISTS battles_rank_format;
ALTER TABLE battles ADD COLUMN rank_format_next TEXT CHECK(rank_format_next IN ('RS','RSC','RD15','RD15C','RD20','RD20C'));
UPDATE battles SET rank_format_next=rank_format;
ALTER TABLE battles DROP COLUMN rank_format;
ALTER TABLE battles RENAME COLUMN rank_format_next TO rank_format;
CREATE INDEX battles_rank_format ON battles(rank_format,end_datetime);
ALTER TABLE battles ADD COLUMN rank_plates TEXT;
