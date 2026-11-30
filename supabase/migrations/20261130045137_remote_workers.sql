create table public.nexaplyx_devices (
    id uuid primary key,
    owner_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
    label text not null check (length(label) between 1 and 80),
    token_hash text not null check (token_hash ~ '^[0-9a-f]{64}$'),
    created_at timestamptz not null default now(), last_seen timestamptz,
    unique (id,owner_id)
);
create table public.nexaplyx_tasks (
    id uuid primary key, owner_id uuid not null default auth.uid(),
    device_id uuid not null, encrypted text not null check(octet_length(encrypted) between 40 and 12000),
    state text not null default 'queued', created_at timestamptz not null default now(),
    updated_at timestamptz not null default now(),
    foreign key (device_id,owner_id) references public.nexaplyx_devices(id,owner_id) on delete cascade
);
create index nexaplyx_devices_owner on public.nexaplyx_devices(owner_id);
create index nexaplyx_tasks_queue on public.nexaplyx_tasks(device_id,state,created_at);
create index nexaplyx_tasks_owner on public.nexaplyx_tasks(owner_id,created_at);
alter table public.nexaplyx_devices enable row level security;
alter table public.nexaplyx_tasks enable row level security;
revoke all on public.nexaplyx_devices,public.nexaplyx_tasks from public,anon,authenticated;
grant select(id,owner_id,label,created_at,last_seen), insert(id,label,token_hash), delete on public.nexaplyx_devices to authenticated;
grant select(id,owner_id,device_id,state,created_at,updated_at), insert(id,device_id,encrypted) on public.nexaplyx_tasks to authenticated;
create policy device_read on public.nexaplyx_devices for select to authenticated using (owner_id=(select auth.uid()));
create policy device_add on public.nexaplyx_devices for insert to authenticated with check (owner_id=(select auth.uid()));
create policy device_remove on public.nexaplyx_devices for delete to authenticated using (owner_id=(select auth.uid()));
create policy task_read on public.nexaplyx_tasks for select to authenticated using (owner_id=(select auth.uid()));
create policy task_add on public.nexaplyx_tasks for insert to authenticated with check (owner_id=(select auth.uid()));

-- A worker credential grants access to one device queue. It cannot query any profile or vault.
create function public.nexaplyx_worker(target uuid, credential text, report_id uuid default null, report_state text default null)
returns table(task_id uuid, envelope text) language plpgsql security definer set search_path='' as $$
declare member uuid;
begin
    if credential is null or length(credential) <> 64 then raise exception 'Invalid device' using errcode='42501'; end if;
    update public.nexaplyx_devices set last_seen=now() where id=target
        and token_hash=encode(sha256(convert_to(credential,'UTF8')),'hex')
        and (last_seen is not null or created_at>now()-interval '10 minutes')
        returning owner_id into member;
    if member is null then raise exception 'Invalid or expired device' using errcode='42501'; end if;
    if report_id is not null then
        if report_state is null or report_state not in ('accepted','running','review','needs_answer','submitting','applied','manual','failed','paused','uncertain','skipped')
          then raise exception 'Invalid state' using errcode='22023'; end if;
        update public.nexaplyx_tasks set state=report_state, updated_at=now()
          where id=report_id and device_id=target and owner_id=member;
    else
        return query select t.id,t.encrypted from public.nexaplyx_tasks t
          where t.device_id=target and t.owner_id=member and t.state='queued' order by t.created_at,t.id limit 10;
    end if;
end;
$$;
revoke all on function public.nexaplyx_worker(uuid,text,uuid,text) from public;
grant execute on function public.nexaplyx_worker(uuid,text,uuid,text) to anon,authenticated;
