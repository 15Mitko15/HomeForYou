# Search benchmark

How the property search behaves with 1,000,000 listings, before and after adding indexes and capping the count.

## Result

Every search I measured now takes under 5 ms in the database. Before, they took 38 to 125 ms.

## What was slow

A search runs two queries: one fetches a page of listings, the other counts all the matches.

- **Counting was slow in every search.** An exact count has to visit every match. Without indexes, PostgreSQL read the whole table each time, using three processes.
- **Fetching a page was usually fast already.** Pages show the newest listings first, so PostgreSQL walks back through the primary key and stops after a page. That only fails when matches are rare, because then it walks the whole table.

## What I changed

1. **The count stops after 10,000 matches.** The API then says `total_is_exact: false` and the page shows "10,000+ found". Pages stop at the same limit, so deep pages can't get slow either.
2. **Three indexes for the filters:** `(neighborhood_id, price)`, `(price)` and `(area)`. A city filter uses the first one too, because a city is a list of neighborhoods.
3. **One index on `favorites (property_id)`.** Deleting a listing also deletes its favorites, and PostgreSQL scanned all of them to find the right ones.

## What I tried and left out

- **Wider indexes** that also hold the other filter column. They were 72 MB instead of 42 MB, and most searches were no faster.
- **Looking up the neighborhoods of a city first,** in a separate query. It made no real difference.

## What it costs

- Adding listings takes about 2.4 times as long, because every index has to be updated. That is about 0.04 ms per listing instead of 0.02 ms.
- Nobody can page past 10,000 results. A person would narrow the search instead, but an export would need something else, such as paging by the last seen ID.

## How it was measured

`python -m benchmarks.search`, run from `HomeForYou/server`, starts PostgreSQL 17 in Docker, loads the data, measures the old version, applies the migration and measures again. It uses the app's own queries.

- Times are the median of 7 runs in milliseconds, from `EXPLAIN ANALYZE`, after one run to warm the cache. They leave out the network and Python.
- The listings are spread unevenly, as in real life: 45% are in Sofia and 0.5% in Vidin.
- It ran on a laptop with PostgreSQL's default settings and one query at a time. Expect different numbers elsewhere. The difference between before and after matters more than the exact times.

## Numbers

<!-- Everything below is written by benchmarks/search.py. -->

| Search | Before: page | Before: count | After: page | After: count | Total |
|---|--:|--:|--:|--:|--:|
| No filter | 0.04 | 45.39 | 0.07 | 1.14 | 45.4 → **1.2** |
| Big city | 0.07 | 70.49 | 0.09 | 2.05 | 70.6 → **2.1** |
| Small city | 1.32 | 54.14 | 1.25 | 0.74 | 55.5 → **2.0** |
| Big city, price range | 0.16 | 44.51 | 0.15 | 1.65 | 44.7 → **1.8** |
| Small city, low price | 2.08 | 44.20 | 2.41 | 0.27 | 46.3 → **2.7** |
| Neighborhood, price and area | 83.82 | 41.12 | 0.50 | 0.42 | 124.9 → **0.9** |
| Low price | 1.21 | 36.42 | 0.99 | 0.33 | 37.6 → **1.3** |
| Large area | 0.73 | 38.81 | 0.73 | 0.46 | 39.5 → **1.2** |
| No match | 61.07 | 35.20 | 0.06 | 0.08 | 96.3 → **0.1** |
| Last page allowed | 1.03 | 42.27 | 2.63 | 2.05 | 43.3 → **4.7** |

| Write | Before | After |
|---|--:|--:|
| Add 1,000 listings | 16.84 | 40.83 |
| Delete one listing | 42.35 | 0.24 |

| Index | Size |
|---|--:|
| `ix_favorites_property_id` | 21 MB |
| `ix_properties_area` | 6912 kB |
| `ix_properties_neighborhood_id_price` | 21 MB |
| `ix_properties_price` | 14 MB |

### Counting the listings in a big city

Before:

```
Finalize Aggregate (actual rows=1 loops=1)
  Buffers: shared hit=10626 read=865
  ->  Gather (actual rows=3 loops=1)
        Workers Planned: 2
        Workers Launched: 2
        Buffers: shared hit=10626 read=865
        ->  Partial Aggregate (actual rows=1 loops=3)
              Buffers: shared hit=10626 read=865
              ->  Hash Join (actual rows=150046 loops=3)
                    Hash Cond: (properties.neighborhood_id = neighborhoods.id)
                    Buffers: shared hit=10626 read=865
                    ->  Parallel Seq Scan on properties (actual rows=333333 loops=3)
                          Buffers: shared hit=10499 read=865
                    ->  Hash (actual rows=6 loops=3)
                          Buckets: 1024  Batches: 1  Memory Usage: 9kB
                          Buffers: shared hit=3
                          ->  Seq Scan on neighborhoods (actual rows=6 loops=3)
                                Filter: (city_id = 1)
                                Rows Removed by Filter: 25
                                Buffers: shared hit=3
Planning:
  Buffers: shared hit=4
Planning Time: 0.241 ms
Execution Time: 70.490 ms
```

After:

```
Aggregate (actual rows=1 loops=1)
  Buffers: shared hit=32
  ->  Limit (actual rows=10001 loops=1)
        Buffers: shared hit=32
        ->  Nested Loop (actual rows=10001 loops=1)
              Buffers: shared hit=32
              ->  Seq Scan on neighborhoods (actual rows=1 loops=1)
                    Filter: (city_id = 1)
                    Buffers: shared hit=1
              ->  Index Only Scan using ix_properties_neighborhood_id_price on properties (actual rows=10001 loops=1)
                    Index Cond: (neighborhood_id = neighborhoods.id)
                    Heap Fetches: 1
                    Buffers: shared hit=31
Planning:
  Buffers: shared hit=4
Planning Time: 0.302 ms
Execution Time: 1.500 ms
```

### Finding a page of rare matches

Before:

```
Limit (actual rows=12 loops=1)
  Buffers: shared hit=19236
  ->  Gather Merge (actual rows=12 loops=1)
        Workers Planned: 2
        Workers Launched: 2
        Buffers: shared hit=19236
        ->  Parallel Index Scan Backward using properties_pkey on properties (actual rows=4 loops=3)
              Filter: ((price <= 60000) AND (area >= 60) AND (neighborhood_id = 30))
              Rows Removed by Filter: 333329
              Buffers: shared hit=19236
Planning Time: 0.069 ms
Execution Time: 83.816 ms
```

After:

```
Limit (actual rows=12 loops=1)
  Buffers: shared hit=340
  ->  Sort (actual rows=12 loops=1)
        Sort Key: id DESC
        Sort Method: quicksort  Memory: 26kB
        Buffers: shared hit=340
        ->  Bitmap Heap Scan on properties (actual rows=12 loops=1)
              Recheck Cond: ((neighborhood_id = 30) AND (price <= 60000))
              Filter: (area >= 60)
              Rows Removed by Filter: 328
              Heap Blocks: exact=337
              Buffers: shared hit=340
              ->  Bitmap Index Scan on ix_properties_neighborhood_id_price (actual rows=340 loops=1)
                    Index Cond: ((neighborhood_id = 30) AND (price <= 60000))
                    Buffers: shared hit=3
Planning:
  Buffers: shared hit=4
Planning Time: 0.146 ms
Execution Time: 0.658 ms
```
