# Pandas flashcards — apply & list operations (lines 97–131)

Use this by reading only the **Question**, writing the syntax, then checking the **Answer**.

---

## 1. literal_eval on a column

**Question:** Convert a column whose values are string representations of lists (e.g. `"['a','b']"`) into actual Python lists. Assume `literal_eval` is imported from `ast`.

**Answer:**
```python
df["column"] = df["column"].apply(literal_eval)
```

---

## 2. New column: length of value, 0 if not a list

**Question:** Create a new column that is the length of each value in `existing_column`, but use 0 when the value is not a list (e.g. NaN or scalar).

**Answer:**
```python
df["new_column"] = df["existing_column"].apply(lambda value: len(value) if isinstance(value, list) else 0)
```

---

## 3. New column: apply a custom function to a column

**Question:** Create `new_column` by applying a function `some_function` to each value in `column`.

**Answer:**
```python
df["new_column"] = df["column"].apply(some_function)
```

---

## 4. New column: length of each list in a column

**Question:** Create `count_column` as the length of each value in `list_column` (assuming every value is a list).

**Answer:**
```python
df["count_column"] = df["list_column"].apply(len)
```

---

## 5. New column: length of list or 0 if not a list

**Question:** Create `count_column` as the length of each value in `list_column`, using 0 when the value is not a list.

**Answer:**
```python
df["count_column"] = df["list_column"].apply(lambda x: len(x) if isinstance(x, list) else 0)
```

---

## 6. New column: apply a function to each row (using two columns)

**Question:** Create `result` by applying a function to each row: for every row, call `some_function(row["col1"], row["col2"])`. Use a lambda and the correct axis.

**Answer:**
```python
df["result"] = df.apply(lambda row: some_function(row["col1"], row["col2"]), axis=1)
```

---

## 7. New column: apply a function to each row (whole row)

**Question:** Create `result` by applying `some_function` to each row (the whole row is passed). Use the correct axis.

**Answer:**
```python
df["result"] = df.apply(some_function, axis=1)
```

---

## 8. Extract one key from list of dicts

**Question:** Create `matches_codes` from column `matches` (list of dicts): each cell should be a list of the `"external_code"` value from each dict in that row.

**Answer:**
```python
df["matches_codes"] = df["matches"].apply(lambda matches_list: [match["external_code"] for match in matches_list])
```

---

## 9. Row-wise set difference of two list columns

**Question:** Create column `unmatched` where each row is the set difference (elements in `list1` but not in `list2`) as a list. Use row-wise apply.

**Answer:**
```python
df["unmatched"] = df.apply(lambda row: list(set(row["list1"]) - set(row["list2"])), axis=1)
```

---

## 10. Flatten a list column into a set of all elements

**Question:** From column `list_column` (each cell is a list, or non-list), build a set `all_codes` of all elements from all lists. Skip non-list cells.

**Answer:**
```python
all_codes = set(code for code_row in df["list_column"] if isinstance(code_row, list) for code in code_row)
```

---

## 11. Flatten list column and get sorted unique values

**Question:** Using the same idea as above, build a sorted list of all unique elements from the list column (again only from list cells).

**Answer:**
```python
all_codes = set(code for code_row in df["list_column"] if isinstance(code_row, list) for code in code_row)
unique_codes = sorted(all_codes)
```

---

## 12. Nested list → list of values → Counter → DataFrame

**Question:** From column `nested_list_column` (list of dicts per row), collect all `"code_desc"` values (where present), count their frequencies with `Counter`, then build a DataFrame with columns `["item", "count"]` from `most_common()`. Assume `Counter` is imported from `collections`.

**Answer:**
```python
unmatched_counts = [entry.get("code_desc") for row in df["nested_list_column"] for entry in row if entry.get("code_desc")]
counter_result = Counter(unmatched_counts)
count_df = pd.DataFrame(counter_result.most_common(), columns=["item", "count"])
```

---

## Quick reference: apply column vs row

| Goal | Syntax |
|------|--------|
| Apply to each **value** in a column | `df["col"].apply(func)` |
| Apply to each **row** | `df.apply(func, axis=1)` |

---

*Generated from pandas_cheatsheet_common_in_my_code.py (lines 97–131)*
