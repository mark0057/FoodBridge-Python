-- FoodBridge database setup (Supabase -> SQL Editor -> paste and Run).
-- Safe to run more than once. It keeps your existing `donations` rows and
-- only adds the columns the Python app needs.

-- ============================================================ profiles
-- auth.users can't be read by the app, so every user also gets a row here.
create table if not exists public.profiles (
  id uuid primary key references auth.users (id) on delete cascade,
  name text,
  email text,
  role text not null default 'donor',
  phone text,
  address text,
  availability text,
  created_at timestamptz not null default now()
);

alter table public.profiles enable row level security;

drop policy if exists "Signed-in users can read profiles" on public.profiles;
create policy "Signed-in users can read profiles"
  on public.profiles for select to authenticated using (true);

drop policy if exists "Users can update their own profile" on public.profiles;
create policy "Users can update their own profile"
  on public.profiles for update to authenticated
  using (auth.uid() = id) with check (auth.uid() = id);

-- users may edit their contact details, but not their role
revoke update on public.profiles from authenticated;
grant update (name, phone, address, availability) on public.profiles to authenticated;

create or replace function public.handle_new_user()
returns trigger language plpgsql security definer set search_path = public as $$
begin
  insert into public.profiles (id, name, email, role, phone, address, availability)
  values (
    new.id,
    new.raw_user_meta_data ->> 'name',
    new.email,
    coalesce(new.raw_user_meta_data ->> 'role', 'donor'),
    new.raw_user_meta_data ->> 'phone',
    new.raw_user_meta_data ->> 'address',
    new.raw_user_meta_data ->> 'availability'
  )
  on conflict (id) do nothing;
  return new;
end;
$$;

drop trigger if exists on_auth_user_created on auth.users;
create trigger on_auth_user_created
  after insert on auth.users
  for each row execute function public.handle_new_user();

-- copy users who registered before this script was run
insert into public.profiles (id, name, email, role, phone, address, availability)
select id,
       raw_user_meta_data ->> 'name',
       email,
       coalesce(raw_user_meta_data ->> 'role', 'donor'),
       raw_user_meta_data ->> 'phone',
       raw_user_meta_data ->> 'address',
       raw_user_meta_data ->> 'availability'
from auth.users
on conflict (id) do nothing;

-- ============================================================ donations
create table if not exists public.donations (
  id bigint generated always as identity primary key,
  donor_id uuid not null references auth.users (id) on delete cascade default auth.uid(),
  created_at timestamptz not null default now()
);

alter table public.donations add column if not exists food_name text;
alter table public.donations add column if not exists food_type text;
alter table public.donations add column if not exists quantity integer;
alter table public.donations add column if not exists prepared_at text;
alter table public.donations add column if not exists best_before text;
alter table public.donations add column if not exists storage_info text;
alter table public.donations add column if not exists pickup_address text;
alter table public.donations add column if not exists contact_phone text;
alter table public.donations add column if not exists notes text;
alter table public.donations add column if not exists status text not null default 'pending';
alter table public.donations add column if not exists ngo_id uuid references auth.users (id);
alter table public.donations add column if not exists preferred_ngo_id uuid references auth.users (id);
alter table public.donations add column if not exists volunteer_id uuid references auth.users (id);
alter table public.donations add column if not exists pickup_time text;
alter table public.donations add column if not exists updated_at timestamptz not null default now();

create or replace function public.touch_updated_at()
returns trigger language plpgsql as $$
begin
  new.updated_at = now();
  return new;
end;
$$;

drop trigger if exists donations_touch_updated_at on public.donations;
create trigger donations_touch_updated_at
  before update on public.donations
  for each row execute function public.touch_updated_at();

create or replace function public.is_ngo()
returns boolean language sql stable security definer set search_path = public as $$
  select exists (select 1 from public.profiles where id = auth.uid() and role = 'ngo');
$$;

alter table public.donations enable row level security;

drop policy if exists "Read own or relevant donations" on public.donations;
create policy "Read own or relevant donations"
  on public.donations for select to authenticated
  using (donor_id = auth.uid() or volunteer_id = auth.uid() or public.is_ngo());

drop policy if exists "Donors create their own donations" on public.donations;
create policy "Donors create their own donations"
  on public.donations for insert to authenticated
  with check (donor_id = auth.uid());

drop policy if exists "Donors edit their pending donations" on public.donations;
create policy "Donors edit their pending donations"
  on public.donations for update to authenticated
  using (donor_id = auth.uid() and status = 'pending')
  with check (donor_id = auth.uid() and status = 'pending');

drop policy if exists "NGOs manage donations" on public.donations;
create policy "NGOs manage donations"
  on public.donations for update to authenticated
  using (public.is_ngo() and (status = 'pending' or ngo_id = auth.uid()))
  with check (public.is_ngo() and ngo_id = auth.uid());

drop policy if exists "Volunteers update assigned pickups" on public.donations;
create policy "Volunteers update assigned pickups"
  on public.donations for update to authenticated
  using (volunteer_id = auth.uid())
  with check (volunteer_id = auth.uid());

-- ============================================================ analytics & matching
-- These run with owner rights so everyone sees community totals,
-- but they only return numbers, never other users' donation details.
create or replace function public.impact_stats()
returns json language sql stable security definer set search_path = public as $$
  select json_build_object(
    'total_donations', (select count(*) from donations),
    'completed_donations', (select count(*) from donations where status = 'delivered'),
    'meals_rescued', (select coalesce(sum(quantity), 0) from donations where status = 'delivered'),
    'by_status', (select coalesce(json_object_agg(status, n), '{}'::json)
                  from (select status, count(*) n from donations group by status) s),
    'members', (select coalesce(json_object_agg(role, n), '{}'::json)
                from (select role, count(*) n from profiles group by role) r)
  );
$$;

create or replace function public.ngo_directory()
returns table (id uuid, name text, address text, phone text, active_count bigint, completed_count bigint)
language sql stable security definer set search_path = public as $$
  select p.id, p.name, p.address, p.phone,
         count(d.id) filter (where d.status in ('accepted', 'assigned', 'picked_up')),
         count(d.id) filter (where d.status = 'delivered')
  from profiles p
  left join donations d on d.ngo_id = p.id
  where p.role = 'ngo'
  group by p.id;
$$;

grant execute on function public.impact_stats() to authenticated;
grant execute on function public.ngo_directory() to authenticated;

-- ============================================================ chatbot history
create table if not exists public.chat_messages (
  id bigint generated always as identity primary key,
  user_id uuid not null references auth.users (id) on delete cascade default auth.uid(),
  sender text not null check (sender in ('user', 'bot')),
  message text not null,
  created_at timestamptz not null default now()
);

alter table public.chat_messages enable row level security;

drop policy if exists "Users manage their own chat" on public.chat_messages;
create policy "Users manage their own chat"
  on public.chat_messages for all to authenticated
  using (user_id = auth.uid()) with check (user_id = auth.uid());

-- ============================================================ profile photos
insert into storage.buckets (id, name, public)
values ('profile-photos', 'profile-photos', true)
on conflict (id) do nothing;

drop policy if exists "Users upload their own avatar" on storage.objects;
create policy "Users upload their own avatar"
  on storage.objects for insert to authenticated
  with check (bucket_id = 'profile-photos' and (storage.foldername(name))[1] = auth.uid()::text);

drop policy if exists "Users replace their own avatar" on storage.objects;
create policy "Users replace their own avatar"
  on storage.objects for update to authenticated
  using (bucket_id = 'profile-photos' and (storage.foldername(name))[1] = auth.uid()::text);
