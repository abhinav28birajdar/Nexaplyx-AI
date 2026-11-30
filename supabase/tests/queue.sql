set role authenticated;
select set_config('request.jwt.claim.sub','11111111-1111-4111-8111-111111111111',false);
insert into public.nexaplyx_devices(id,label,token_hash) values
 ('33333333-3333-4333-8333-333333333333','QA',encode(sha256(convert_to(repeat('a',64),'UTF8')),'hex'));
insert into public.nexaplyx_tasks(id,device_id,encrypted) values
 ('44444444-4444-4444-8444-444444444444','33333333-3333-4333-8333-333333333333',repeat('z',60));
select set_config('request.jwt.claim.sub','22222222-2222-4222-8222-222222222222',false);
do $$ begin
  if exists(select id from public.nexaplyx_devices) or exists(select id from public.nexaplyx_tasks)
    then raise exception 'Another account can read this queue'; end if;
  begin
    insert into public.nexaplyx_tasks(id,device_id,encrypted) values
     ('55555555-5555-4555-8555-555555555555','33333333-3333-4333-8333-333333333333',repeat('z',60));
    raise exception 'Cross-account enqueue succeeded';
  exception when foreign_key_violation then null; end;
end; $$;
reset role;
set role anon;
do $$ declare d uuid='33333333-3333-4333-8333-333333333333'; t uuid='44444444-4444-4444-8444-444444444444'; begin
  begin
    perform public.nexaplyx_worker(d,repeat('b',64));
    raise exception 'Invalid device secret accepted';
  exception when insufficient_privilege then null; end;
  if (select count(*) from public.nexaplyx_worker(d,repeat('a',64)) where task_id=t and envelope=repeat('z',60)) <> 1
    then raise exception 'Offline job missing'; end if;
  perform public.nexaplyx_worker(d,repeat('a',64),t,'accepted');
  if exists(select 1 from public.nexaplyx_worker(d,repeat('a',64))) then raise exception 'Accepted task redelivered'; end if;
end; $$;
reset role;
set role authenticated;
select set_config('request.jwt.claim.sub','11111111-1111-4111-8111-111111111111',false);
delete from public.nexaplyx_devices where id='33333333-3333-4333-8333-333333333333';
do $$ begin
  if exists(select id from public.nexaplyx_tasks) then raise exception 'Revoked queue retained'; end if;
  begin
    perform public.nexaplyx_worker('33333333-3333-4333-8333-333333333333',repeat('a',64));
    raise exception 'Revoked worker accepted';
  exception when insufficient_privilege then null; end;
end; $$;
reset role;
