-- Tri-County Mesh: alerts + storm check-ins.
-- Paste this whole file into Supabase: SQL Editor -> New query -> Run.
-- BEFORE you run it: change the email on the last line to the email you use to sign in to NodeBook.

-- Who is allowed to post alerts (just you, for now)
create table if not exists mesh_admins (
  user_id uuid primary key references auth.users(id) on delete cascade
);
alter table mesh_admins enable row level security;
drop policy if exists "see own admin row" on mesh_admins;
create policy "see own admin row" on mesh_admins for select using (auth.uid() = user_id);

-- Alerts: flood warnings, road closures, outages, shelters...
create table if not exists mesh_alerts (
  id bigserial primary key,
  kind text not null default 'General',
  level text not null default 'Info' check (level in ('Info','Watch','Urgent')),
  title text not null check (char_length(title) between 1 and 120),
  details text check (char_length(details) <= 2000),
  towns text[] default '{}',
  link text check (link is null or link like 'https://%'),
  expires_at timestamptz,
  created_at timestamptz default now()
);
alter table mesh_alerts enable row level security;
drop policy if exists "public read" on mesh_alerts;
create policy "public read" on mesh_alerts for select using (true);
drop policy if exists "admins write" on mesh_alerts;
create policy "admins write" on mesh_alerts for all
  using (exists (select 1 from mesh_admins a where a.user_id = auth.uid()))
  with check (exists (select 1 from mesh_admins a where a.user_id = auth.uid()));

-- Storm check-ins: anyone can check in, everyone can see them
create table if not exists mesh_checkins (
  id bigserial primary key,
  handle text not null check (char_length(handle) between 1 and 39),
  town text not null check (char_length(town) between 1 and 60),
  status text not null check (status in ('OK','Need help')),
  note text check (char_length(note) <= 120),
  created_at timestamptz default now()
);
alter table mesh_checkins enable row level security;
drop policy if exists "public read" on mesh_checkins;
create policy "public read" on mesh_checkins for select using (true);
drop policy if exists "anyone can check in" on mesh_checkins;
create policy "anyone can check in" on mesh_checkins for insert with check (true);
drop policy if exists "admins remove" on mesh_checkins;
create policy "admins remove" on mesh_checkins for delete
  using (exists (select 1 from mesh_admins a where a.user_id = auth.uid()));

-- Make yourself the admin. CHANGE THIS EMAIL to your NodeBook sign-in email:
insert into mesh_admins (user_id)
select id from auth.users where email = 'YOUR-EMAIL@example.com'
on conflict do nothing;
