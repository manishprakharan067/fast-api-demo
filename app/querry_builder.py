# | Feature                     | Supported | Example                              |
# | --------------------------- | --------- | ------------------------------------ |
# | Filtering                   | ✅         | `?career=web`                        |
# | Comparison operators        | ✅         | `?price[gte]=100`                    |
# | Multiple operators          | ✅         | `gt`, `gte`, `lt`, `lte`, `in`       |
# | Field selection             | ✅         | `?select=name,price`                 |
# | Sorting                     | ✅         | `?sort=price,-rating`                |
# | Pagination                  | ✅         | `?page=2&limit=10`                   |
# | Next/Previous page metadata | ✅         | `pagination.next`, `pagination.prev` |
# | Population (joins)          | ✅         | `populate()`                         |
# | Generic/reusable            | ✅         | Works with any Mongoose model        |
