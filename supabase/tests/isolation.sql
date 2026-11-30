set role authenticated;
select set_config('request.jwt.claim.sub','11111111-1111-4111-8111-111111111111',false);
do $$
begin
    if public.nexaplyx_save_workspace(0,'00000000-0000-4000-8000-000000000001',repeat('a',96)) <> 1
        then raise exception 'First revision missing'; end if;
    if public.nexaplyx_save_workspace(0,'00000000-0000-4000-8000-000000000001',repeat('a',96)) <> 1
        then raise exception 'Retry created a second revision'; end if;
    begin
        perform public.nexaplyx_save_workspace(0,'00000000-0000-4000-8000-000000000002',repeat('b',96));
        raise exception 'Stale revision accepted';
    exception when serialization_failure then null; end;
end; $$;
select set_config('request.jwt.claim.sub','22222222-2222-4222-8222-222222222222',false);
do $$
begin
    if exists (select 1 from public.nexaplyx_workspaces) then raise exception 'Read another account'; end if;
    perform public.nexaplyx_save_workspace(0,'00000000-0000-4000-8000-000000000002',repeat('b',96));
    begin
        update public.nexaplyx_workspaces set revision=6;
        raise exception 'Direct workspace write accepted';
    exception when insufficient_privilege then null; end;
end; $$;
reset role;
set role anon;
do $$
begin
    begin
        perform public.nexaplyx_save_workspace(0,'00000000-0000-4000-8000-000000000002',repeat('c',96));
        raise exception 'Anonymous account wrote a workspace';
    exception when insufficient_privilege then null; end;
end; $$;
reset role;
