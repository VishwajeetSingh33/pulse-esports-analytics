CREATE TEMP TABLE sessions (
 viewer int, fixture text, cup text, game text, stage text, team text, device text,
 arrival int, departure int, stalled int, chats int, creative text, impression int, clicked int,
 PRIMARY KEY(fixture,viewer),
 CHECK(0<=arrival AND arrival<departure AND departure<=60),
 CHECK(clicked<=impression AND impression=(arrival<=20 AND departure>20)::int),
 CHECK(stalled=0 OR departure>32)
);
CREATE TEMP VIEW s AS SELECT *, departure-arrival AS mins, (departure=60)::int AS finished,
 (departure>32)::int AS eligible, (departure BETWEEN 33 AND 35)::int AS lost
 FROM sessions;
