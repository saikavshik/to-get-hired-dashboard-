# To Get Hired — Interactive Dashboard

Next.js app connected to `applications/db_snapshot.json` (local) or Supabase (when configured).

## Run

```bash
cd dashboard
npm install
npm run dev
```

Open http://localhost:3000

## Sync data

From repo root:

```bash
python sync/sync_to_supabase.py
```

## Supabase

1. Create project at supabase.com
2. Run `supabase/migrations/001_initial.sql`
3. Copy `.env.example` → `.env` with your keys
4. Re-run sync script
