-- Historical ranked battles used the normal 1 VS 1 queue.
ALTER TABLE battles ADD COLUMN rank_format TEXT CHECK(rank_format IN ('RS','RSC','RD15','RD15C'));
UPDATE battles SET rank_format='RS' WHERE ranked=1;
CREATE INDEX IF NOT EXISTS battles_rank_format ON battles(rank_format,end_datetime);
