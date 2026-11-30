create schema nexaplyx_private;
revoke all on schema nexaplyx_private from public, anon, authenticated;
grant usage on schema nexaplyx_private to anon, authenticated;

-- Only the validated entry points run with the migration owner's privileges.
-- PostgREST exposes the invoker wrappers in public. Keep the private schema unexposed.
alter function public.nexaplyx_save_workspace(bigint,uuid,text) set schema nexaplyx_private;
alter function public.nexaplyx_worker(uuid,text,uuid,text) set schema nexaplyx_private;

create function public.nexaplyx_save_workspace(expected_revision bigint,mutation uuid,encrypted text)
returns bigint language sql security invoker set search_path='' as $$
    select nexaplyx_private.nexaplyx_save_workspace(expected_revision,mutation,encrypted);
$$;
revoke all on function public.nexaplyx_save_workspace(bigint,uuid,text) from public,anon,authenticated;
grant execute on function public.nexaplyx_save_workspace(bigint,uuid,text) to authenticated;
create function public.nexaplyx_worker(target uuid,credential text,report_id uuid default null,report_state text default null)
returns table(task_id uuid,envelope text) language sql security invoker set search_path='' as $$
    select w.task_id,w.envelope from nexaplyx_private.nexaplyx_worker(target,credential,report_id,report_state) w;
$$;
revoke all on function public.nexaplyx_worker(uuid,text,uuid,text) from public,anon,authenticated;
grant execute on function public.nexaplyx_worker(uuid,text,uuid,text) to anon,authenticated;
create index nexaplyx_tasks_device_owner on public.nexaplyx_tasks(device_id,owner_id);
