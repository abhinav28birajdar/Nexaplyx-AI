-- Only authenticated owners can read their encrypted workspace. All writes use a revision check.
create table public.nexaplyx_workspaces (
    owner_id uuid primary key references auth.users(id) on delete cascade,
    revision bigint not null check (revision > 0),
    change_id uuid not null,
    envelope text not null check (octet_length(envelope) between 64 and 1400000),
    updated_at timestamptz not null default now()
);
alter table public.nexaplyx_workspaces enable row level security;
revoke all on public.nexaplyx_workspaces from public, anon, authenticated;
grant select on public.nexaplyx_workspaces to authenticated;
create policy own_workspace on public.nexaplyx_workspaces for select to authenticated
using (owner_id = (select auth.uid()));

create function public.nexaplyx_save_workspace(expected_revision bigint, mutation uuid, encrypted text)
returns bigint language plpgsql security definer set search_path = '' as $$
declare
    account uuid := auth.uid();
    saved bigint;
begin
    if account is null or expected_revision is null or expected_revision < 0 or mutation is null
       or encrypted is null or octet_length(encrypted) not between 64 and 1400000 then
        raise exception 'Invalid workspace update' using errcode = '22023';
    end if;
    if expected_revision = 0 then
        insert into public.nexaplyx_workspaces(owner_id,revision,change_id,envelope)
            values(account,1,mutation,encrypted) on conflict(owner_id) do nothing returning revision into saved;
    else
        update public.nexaplyx_workspaces set revision=revision+1, change_id=mutation, envelope=encrypted, updated_at=now()
            where owner_id=account and revision=expected_revision and change_id<>mutation returning revision into saved;
    end if;
    if saved is null then
        select revision into saved from public.nexaplyx_workspaces
          where owner_id=account and change_id=mutation and envelope=encrypted and revision=expected_revision+1;
    end if;
    if saved is null then raise exception 'Workspace revision conflict' using errcode = '40001'; end if;
    return saved;
end;
$$;
revoke all on function public.nexaplyx_save_workspace(bigint, uuid, text) from public, anon;
grant execute on function public.nexaplyx_save_workspace(bigint, uuid, text) to authenticated;
