create schema if not exists handbook_private;
revoke all on schema handbook_private from public;
create table if not exists handbook_private.api_access (
    project text primary key,
    secret_hash text not null
);
create table if not exists handbook_private.predictions (
    id bigint generated always as identity primary key,
    project text not null references handbook_private.api_access(project),
    session_hash text not null,
    inputs jsonb not null,
    prediction jsonb not null,
    created_at timestamptz not null default now()
);
alter table handbook_private.api_access enable row level security;
alter table handbook_private.predictions enable row level security;
create index if not exists predictions_session on handbook_private.predictions(project, session_hash, id desc);
create or replace function handbook_private.prediction_history(
    p_project text, p_secret_hash text, p_session_hash text, p_inputs jsonb, p_prediction jsonb
) returns jsonb
language plpgsql security definer set search_path = ''
as $$
begin
    if not exists (select 1 from handbook_private.api_access where project = p_project and secret_hash = p_secret_hash) then
        raise insufficient_privilege using message = 'Invalid service credential';
    end if;
    if p_session_hash is null or p_session_hash !~ '^[a-f0-9]{64}$' then
        raise invalid_parameter_value using message = 'Invalid session';
    end if;
    if p_prediction is not null then
        if p_inputs is null or pg_column_size(p_inputs) > 2048 or pg_column_size(p_prediction) > 2048 then
            raise invalid_parameter_value using message = 'Invalid prediction';
        end if;
        perform pg_advisory_xact_lock(hashtextextended(p_project || p_session_hash, 0));
        insert into handbook_private.predictions(project, session_hash, inputs, prediction)
        values(p_project, p_session_hash, p_inputs, p_prediction);
        delete from handbook_private.predictions
        where project = p_project and session_hash = p_session_hash
          and id in (select id from handbook_private.predictions where project = p_project and session_hash = p_session_hash order by id desc offset 20);
    end if;
    return (
        select coalesce(jsonb_agg(to_jsonb(recent) order by recent.id desc), '[]'::jsonb)
        from (
            select id, inputs, prediction, created_at from handbook_private.predictions
            where project = p_project and session_hash = p_session_hash
            order by id desc limit 20
        ) as recent
    );
end;
$$;
revoke execute on function handbook_private.prediction_history(text,text,text,jsonb,jsonb) from public;
grant usage on schema handbook_private to anon;
grant execute on function handbook_private.prediction_history(text,text,text,jsonb,jsonb) to anon;
create or replace function public.handbook_prediction_history(
    p_project text, p_secret_hash text, p_session_hash text, p_inputs jsonb default null, p_prediction jsonb default null
) returns jsonb language sql security invoker set search_path = ''
as $$
    select handbook_private.prediction_history(p_project,p_secret_hash,p_session_hash,p_inputs,p_prediction);
$$;
revoke execute on function public.handbook_prediction_history(text,text,text,jsonb,jsonb) from public;
grant execute on function public.handbook_prediction_history(text,text,text,jsonb,jsonb) to anon;
