create table if not exists public.books (
    title text not null,
    price text not null,
    currency text not null,
    availability text not null,
    in_stock boolean not null,
    product_url text primary key,
    image_url text not null
);

alter table public.books
    add column if not exists currency text not null default 'GBP';
alter table public.books
    alter column currency drop default;
alter table public.books
    add column if not exists availability text not null default 'In stock';
alter table public.books
    alter column availability drop default;
alter table public.books
    add column if not exists in_stock boolean not null default true;
alter table public.books
    alter column in_stock drop default;
alter table public.books
    add column if not exists product_url text;
alter table public.books
    add column if not exists image_url text;

create unique index if not exists books_product_url_unique
    on public.books (product_url);

do $$
begin
    if exists (
        select 1
        from information_schema.columns
        where table_schema = 'public'
          and table_name = 'books'
          and column_name = 'rating'
          and is_nullable = 'NO'
    ) then
        alter table public.books alter column rating drop not null;
    end if;
end;
$$;

alter table public.books enable row level security;

revoke all on table public.books from public, anon, authenticated, service_role;
grant usage on schema public to anon, service_role;
grant select on table public.books to anon;
grant select, insert, update on table public.books to service_role;

drop policy if exists "Books are publicly readable" on public.books;
create policy "Books are publicly readable"
    on public.books
    for select
    to anon
    using (true);
