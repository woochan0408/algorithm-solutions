-- 기록 동기화용 표. Supabase 대시보드의 SQL Editor 에 붙여 넣어 한 번 실행한다.
-- 로그인한 사람마다 한 행. 풀이 시간·제출·모의고사·다시 풀 문제 표시를 통째로 담는다(site/template.html 의 store).
create table if not exists public.user_records (
  user_id    uuid primary key references auth.users (id) on delete cascade,
  data       jsonb not null default '{}'::jsonb,
  rev        integer not null default 1,          -- 올릴 때마다 1씩 늘린다. 다른 기기가 먼저 올렸는지 견주는 값
  updated_at timestamptz not null default now(),
  constraint user_records_size check (octet_length(data::text) < 8000000)
);

alter table public.user_records enable row level security;

-- 자기 행만 읽고 쓴다. 페이지에 들어 있는 공개 키로는 다른 사람의 행에 닿지 못한다.
drop policy if exists "own row: select" on public.user_records;
drop policy if exists "own row: insert" on public.user_records;
drop policy if exists "own row: update" on public.user_records;
create policy "own row: select" on public.user_records for select to authenticated using (auth.uid() = user_id);
create policy "own row: insert" on public.user_records for insert to authenticated with check (auth.uid() = user_id);
create policy "own row: update" on public.user_records for update to authenticated using (auth.uid() = user_id) with check (auth.uid() = user_id);

revoke all on public.user_records from anon, authenticated;
grant select, insert, update on public.user_records to authenticated;
