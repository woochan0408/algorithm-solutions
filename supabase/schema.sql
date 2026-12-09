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

-- ---------- 프리미엄 권한 ----------
-- 프리미엄 문제 파일은 저장소에 암호화되어 있고(practice/lc), 그것을 푸는 열쇠만 여기에 둔다.
-- premium_users 에 있는 아이디로 로그인한 사람에게만 열쇠를 준다. 두 표 모두 페이지에서는 직접 읽고 쓸 수 없고(권한 없음),
-- 대시보드의 Table Editor 에서 주인이 고친다. 아이디는 그 사람이 가입한 뒤에 넣는다(가입 전에는 넣을 수 없게 막아 둔다).
create table if not exists public.premium_users (
  username text primary key,                 -- 로그인 아이디
  admin    boolean not null default false,   -- 주인: 열쇠를 올릴 수 있다
  note     text,
  added_at timestamptz not null default now()
);
create table if not exists public.premium_key (
  id         integer primary key default 1 check (id = 1),
  key        text not null,                  -- AES 키(base64). 주인의 브라우저가 올린다
  updated_at timestamptz not null default now()
);
alter table public.premium_users enable row level security;
alter table public.premium_key   enable row level security;
revoke all on public.premium_users, public.premium_key from anon, authenticated;

-- 지금 로그인한 사람의 아이디 (아이디·비밀번호로 가입한 계정만)
create or replace function public.current_username() returns text
language sql stable security definer set search_path = '' as $$
  select split_part(u.email, '@', 1) from auth.users u
  where u.id = auth.uid() and u.email like '%@woochan0408.github.io'
$$;

create or replace function public.premium_access() returns json
language sql stable security definer set search_path = '' as $$
  select json_build_object(
    'allowed', p.username is not null,
    'admin',   coalesce(p.admin, false),
    'key',     case when p.username is not null then (select k.key from public.premium_key k where k.id = 1) end)
  from (select public.current_username() as name) me
  left join public.premium_users p on p.username = me.name
$$;

create or replace function public.premium_set_key(k text) returns void
language plpgsql security definer set search_path = '' as $$
begin
  if not exists (select 1 from public.premium_users p where p.username = public.current_username() and p.admin) then
    raise exception 'not allowed';
  end if;
  insert into public.premium_key (id, key) values (1, k)
  on conflict (id) do update set key = excluded.key, updated_at = now();
end $$;

create or replace function public.premium_users_check() returns trigger
language plpgsql security definer set search_path = '' as $$
begin
  new.username := lower(trim(new.username));
  if not exists (select 1 from auth.users u where u.email = new.username || '@woochan0408.github.io') then
    raise exception '가입하지 않은 아이디입니다: %', new.username;
  end if;
  return new;
end $$;
drop trigger if exists premium_users_check on public.premium_users;
create trigger premium_users_check before insert or update on public.premium_users
  for each row execute function public.premium_users_check();

revoke execute on function public.current_username(), public.premium_access(), public.premium_set_key(text), public.premium_users_check() from public, anon, authenticated;
grant execute on function public.premium_access(), public.premium_set_key(text) to authenticated;
