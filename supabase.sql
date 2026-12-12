-- Tri-County Mesh live map tables.
-- Paste this whole file into Supabase: SQL Editor -> New query -> Run.

create table if not exists nodes (
  id text primary key,            -- Meshtastic node ID, like !8fa7a4e0
  long_name text,
  short_name text,
  hw text,
  role text,
  lat double precision,
  lon double precision,
  battery int,
  snr real,
  hops_away int,
  last_heard timestamptz,
  updated_at timestamptz default now()
);

create table if not exists links (
  a text not null,
  b text not null,
  snr real,
  updated_at timestamptz default now(),
  primary key (a, b)
);

create table if not exists packets (
  id bigserial primary key,
  from_id text,
  to_id text,
  kind text,          -- packet type only; message text is never stored
  hops int,
  path text[],        -- node IDs a traceroute passed through
  snr real,
  at timestamptz default now()
);
create index if not exists packets_at on packets (at desc);

-- Anyone can READ (that's what the public map uses). Only your gateway's secret key can WRITE.
alter table nodes enable row level security;
alter table links enable row level security;
alter table packets enable row level security;
drop policy if exists "public read" on nodes;   create policy "public read" on nodes   for select using (true);
drop policy if exists "public read" on links;   create policy "public read" on links   for select using (true);
drop policy if exists "public read" on packets; create policy "public read" on packets for select using (true);

-- Keep the packets table small: delete anything older than 2 days.
-- Run this now and then, or schedule it in Supabase (Database -> Cron).
-- delete from packets where at < now() - interval '2 days';
