-- To Get Hired platform schema (Supabase / PostgreSQL)

create table if not exists jobs (
  id bigint primary key,
  role text not null,
  company text not null,
  location_tier text,
  region text,
  job_type text,
  salary_display text,
  salary_min_inr int,
  apply_url text,
  source text default 'career_page',
  ats_platform text,
  posted_at timestamptz,
  profile_version text,
  folder_slug text unique,
  notes text,
  is_top_pick boolean default false,
  created_at timestamptz default now(),
  updated_at timestamptz default now()
);

create table if not exists applications (
  id uuid primary key default gen_random_uuid(),
  job_id bigint references jobs(id) unique,
  status text default 'ready',
  cv_coverage numeric,
  scrape_status text,
  applied_at timestamptz,
  last_error text,
  updated_at timestamptz default now()
);

create table if not exists screening_answers (
  id uuid primary key default gen_random_uuid(),
  job_id bigint references jobs(id),
  question text not null,
  answer text not null,
  sort_order int default 0
);

create table if not exists artifacts (
  id uuid primary key default gen_random_uuid(),
  job_id bigint references jobs(id),
  artifact_type text,
  local_path text,
  storage_path text,
  updated_at timestamptz default now()
);

create table if not exists apply_runs (
  id uuid primary key default gen_random_uuid(),
  job_id bigint references jobs(id),
  status text,
  ats_platform text,
  steps_log jsonb,
  screenshot_path text,
  started_at timestamptz default now(),
  finished_at timestamptz
);

create index if not exists idx_jobs_source on jobs(source);
create index if not exists idx_applications_status on applications(status);
