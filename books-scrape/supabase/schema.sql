create table if not exists public.books (
    title text not null,
    price text not null,
    currency text not null,
    availability text not null,
    in_stock boolean not null,
    rating smallint not null check (rating between 1 and 5),
    product_url text primary key,
    image_url text not null
);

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
