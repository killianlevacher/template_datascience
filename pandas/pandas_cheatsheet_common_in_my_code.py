# PANDAS CHEATSHEET - Based on Your Common Usage Patterns
import pandas as pd
import numpy as np
from ast import literal_eval
from collections import Counter




# =============================================================================
# Killian to add
# =============================================================================
df.groupby('col1').agg({'col2': 'sum', 'col3': ['mean', 'max']}) # This computes the sum of col2 and the mean and max of col3 for each group in col1.
code_disb = train_data['gold_cm_codes'].explode().value_counts() # 
data[data['ColumnName'].isin(['HP','DS','PGN'])] # filters only rows where ColumnName is HP, DS or PGN

pd.set_option('display.max_colwidth', None) # seeing the whole text of a cell
pd.set_option('display.max_colwidth', 10) # Reverse - To only show the start of the cell text

#TODO deconstruct this - basically it's doing a df.loc[3,"columnA"] but instead of 3 it's getting indices with the apply function and instead of just one column it's showing a few
evidence.loc[evidence['Perf_CM_outputs_with_suki_codes_in_text'].apply(lambda x: 'Z23' in x),['Suki_Codes', 'Suki_Descriptions', 'Perf_CM_outputs_with_suki_codes_in_text']]
#TODO various ways of creating dataframes




# =============================================================================
# frequently used pandas methods that operate on DataFrame columns 
# =============================================================================
.apply(func): Apply a function to each element in the column.
.map(func): Map values using a function or dictionary.
.explode(): Transform list-like column elements into separate rows.
.str.<method>: String operations (e.g., .str.lower(), .str.contains(), .str.replace()).
.astype(type): Convert column type (e.g., .astype(int), .astype(str)).
.fillna(value): Fill missing values.
.isna() / .notna(): Check for missing values.
.unique(): Get unique values.
.nunique(): Count unique values.
.value_counts(): Frequency of each value.
.replace(old, new): Replace values.
.dropna(): Remove missing values.
.clip(lower, upper): Limit values to a range.
.round(decimals): Round numeric values.
.sort_values(): Sort column values.
.cumsum(), .cumprod(), .cummax(), .cummin(): Cumulative operations.



######## Example .map DataFrame
df = pd.DataFrame({
    'code': ['A', 'B', 'C', 'A', 'B']
})

# Mapping dictionary
code_to_description = {
    'A': 'Apple',
    'B': 'Banana',
    'C': 'Cherry'
}

# Use .map to create a new column with descriptions
df['description'] = df['code'].map(code_to_description)

# =============================================================================
# DATA LOADING & BASIC OPERATIONS
# =============================================================================

# Read CSV from S3 or local
df = pd.read_csv("s3://bucket/path/file.csv")
df = pd.read_csv("local_file.csv")

# Read/Write Parquet
df = pd.read_parquet("file.parquet")
df.to_parquet("output.parquet")

# Basic info
df.shape
df.columns

df.head(10)

def some_function():
    pass
# =============================================================================
# COLUMN OPERATIONS & TRANSFORMATIONS
# =============================================================================

code_indices = evidence[
        evidence['Suki_Codes'].apply(lambda x: code in x) &
        ~evidence['Perf_CM_outputs_with_suki_codes_in_text'].apply(lambda x: code in x)
    ].index.tolist()

# Apply literal_eval to string representations of lists
df["column"] = df["column"].apply(literal_eval)

# Apply custom functions TO A VALUE
df["new_column"] = df["existing_column"].apply(lambda value: len(value) if isinstance(value, list) else 0)
df["new_column"] = df["column"].apply(some_function)
df["count_column"] = df["list_column"].apply(len)
##  operations on list columns
df["count_column"] = df["list_column"].apply(len)
df["count_column"] = df["list_column"].apply(lambda x: len(x) if isinstance(x, list) else 0)


# Apply function TO A ROW - with axis=1 (row-wise operations) - NOTICE AXIS=1 at the end 
#### DIFFERENCE IS you don't have df[COL].app you only use df.apply
df["result"] = df.apply(lambda row: some_function(row["col1"], row["col2"]), axis=1)
df["result"] = df.apply(some_function, axis=1)



# =============================================================================
# LIST OPERATIONS IN DATAFRAMES
# =============================================================================

# Extract specific elements from lists in apply functions
df["matches_codes"] = df["matches"].apply(lambda matches_list: [match["external_code"] for match in matches_list])
df["matches_codes"] = df["matches"].apply(lambda matches_list: [match["optum_code"] for match in matches_list])

# Set operations on list columns
df["unmatched"] = df.apply(lambda row: list(set(row["list1"]) - set(row["list2"])), axis=1)

# Flatten lists and count occurrences
all_codes = set(code for code_row in df["list_column"] if isinstance(code_row, list) for code in code_row)
unique_codes = sorted(all_codes)

# Using Counter for frequency analysis
from collections import Counter
unmatched_counts = [entry.get("code_desc") for row in df["nested_list_column"] for entry in row if entry.get("code_desc")]
counter_result = Counter(unmatched_counts)
count_df = pd.DataFrame(counter_result.most_common(), columns=["item", "count"])

# =============================================================================
# ASSIGNING VALUES
# =============================================================================

# This assigns the same value to ALL rows in the column
df["key1"] = "value1"

# =============================================================================
# DATAFRAME CREATION & MANIPULATION
# =============================================================================

# Specify values for each COLUMN - NOTICE Dictionary {columnName: [value1, value2, etc]} not Array
df = pd.DataFrame({
    "a": [4, 5, 6],
    "b": [7, 8, 9],
    "c": [10, 11, 12]
}, index=[1, 2, 3])

# Specify values for each ROW - NOTICE ARRAY of Arrays Not Dictionary
df = pd.DataFrame([
    [4, 7, 10],
    [5, 8, 11],
    [6, 9, 12]
], index=[1, 2, 3], columns=['a', 'b', 'c'])
    

# Create DataFrame from a LIST of Tuples
data = [('accuracy', 0.95), ('precision', 0.87)]
df = pd.DataFrame(data, columns=["Metric", "Value"])
## Example if using a dictionary you can convert it to a LIST of Tuples using list(dictionary.items())
metrics = {}
metrics["key1"] = "value1"
metrics["key2"] = "value2"
df_metrics = pd.DataFrame(list(metrics.items()), columns=["Metric", "Value"])



# Create DataFrame from Counter
some_list = ["apple", "banana", "apple", "orange", "banana", "banana"]
counter_obj = Counter(some_list)
df_from_counter = pd.DataFrame(counter_obj.items(), columns=["item", "count"]).sort_values("count", ascending=False).reset_index(drop=True)

# Concatenate DataFrames
df_combined = pd.concat([df1, df2], ignore_index=True)

# =============================================================================
# SORTING
# =============================================================================
# returns a new sorted DataFrame but leaves the original unchanged.
df.sort_values("count", ascending=False)
# assigns it to the original DataFrame
df = df.sort_values("count", ascending=False)
# Reset indexes by dropping the old index and creating a new one
df = df.sort_values("count", ascending=False).reset_index(drop=True)
# Resets indexes by keeping the old index as a column
df = df.sort_values("count", ascending=False).reset_index()

# =============================================================================
# MERGING & JOINING
# =============================================================================

# Merge DataFrames based on a common column
merged_df = df1.merge(df2, on="common_column", how="left")
# adds a lsuffix to overlapping column names on the left and  and rsuffix to those on the right
merged_df = df1.merge(df2, on="common_column", how="left", lsuffix="_train", rsuffix="_test")

# Join (index-based)
merged = df1.join(df2, lsuffix="_train", rsuffix="_test")

# =============================================================================
# FILTERING & SELECTION
# =============================================================================

# Boolean indexing with list operations
df_filtered = df.loc[df["list_column"].apply(lambda x: "Z23" in x)]
df_filtered = df[df["list_column"].apply(lambda x: "Z23" in x)]

# Multiple column selection
df_subset = df[["col1", "col2", "col3", "col4"]].head(5)

# Conditional selection
mask = df["column"].notna()
df_filtered = df[mask]

# =============================================================================
# COLUMN NAMING & RENAMING
# =============================================================================

# Rename columns
# Single column
df.rename(columns={"old_name": "new_name"}, inplace=True)
# Multiple columns
df.rename(columns={"old_name1": "new_name1", "old_name2": "new_name2", "old_name3": "new_name3"}, inplace=True)
df.columns = [col.replace("_x", "").replace("old", "new") for col in df.columns]

# =============================================================================
# AGGREGATION & GROUPING
# =============================================================================

# Basic aggregations
df["column"].mean()
df["column"].sum()
df["column"].apply(len)

# Division operations
df["percentage"] = df["numerator"].div(df["denominator"]).fillna(0)

# =============================================================================
# MATHEMATICAL OPERATIONS
# =============================================================================

# Element-wise operations
df["percentage"] = (df["count"] / df["total"]) * 100
df["difference"] = df["col1"].fillna(0) - df["col2"].fillna(0)

# Formatting numeric columns
df["Value"] = df["Value"].apply(lambda x: f"{x:.2f}".rstrip("0").rstrip(".") if isinstance(x, float) else x)

# =============================================================================
# DISPLAY OPTIONS
# =============================================================================

# Set display options for better viewing
pd.set_option("display.max_colwidth", 60)
pd.set_option("display.width", None)
pd.set_option("display.max_rows", None)

# Reset display options
pd.reset_option("display.max_colwidth")

# Display in Jupyter
from IPython.display import display
display(df)

# =============================================================================
# COMMON PATTERNS FROM YOUR CODE
# =============================================================================

# 1. PROCESSING NESTED DATA STRUCTURES
def create_matcher_input(row, code_col, desc_col, doc_id_col):
    """Common pattern: Process rows to create structured data"""
    entries = []
    doc_id = row[doc_id_col]
    max_len = max(len(row[code_col]), len(row[desc_col]))
    
    for i in range(max_len):
        code = row[code_col][i] if i < len(row[code_col]) else ""
        description = row[desc_col][i] if i < len(row[desc_col]) else ""
        if code or description:
            entries.append({"refid": doc_id, "code": code, "description": description})
    return entries

# Apply complex function to create new columns
df["formatted_input"] = df.apply(
    lambda row: create_matcher_input(row, code_col="codes", desc_col="descriptions", doc_id_col="doc_id"),
    axis=1
)

# 2. SAFE OPERATIONS WITH LISTS
def safe_len(x):
    """Safe length calculation for potentially None values"""
    return len(x) if isinstance(x, list) else 0

df["safe_count"] = df["list_column"].apply(safe_len)

# 3. SET OPERATIONS AND COMPARISONS
def match_lists(list1, list2):
    """Compare two lists as sets"""
    if isinstance(list1, list) and isinstance(list2, list):
        return set(list1) == set(list2)
    return False

df["lists_match"] = df.apply(lambda row: match_lists(row["list1"], row["list2"]), axis=1)

# 4. NESTED LIST PROCESSING
# Extract values from nested dictionaries in lists
values = [entry.get("field") for row in df["nested_column"] for entry in row if entry.get("field")]

# 5. CONDITIONAL AGGREGATIONS
def summarise_metrics(df, unique_codes1, unique_codes2):
    """Common pattern: Create summary statistics"""
    metrics = {}
    metrics["Total codes unmatched - Sum"] = df["unmatched_count"].sum()
    metrics["Total codes unmatched - Mean"] = df["unmatched_count"].mean()
    metrics["Total unique codes type 1"] = len(unique_codes1)
    metrics["Total unique codes type 2"] = len(unique_codes2)
    
    return pd.DataFrame(list(metrics.items()), columns=["Metric", "Value"])

# =============================================================================
# MEMORY & PERFORMANCE TIPS
# =============================================================================

# Check memory usage
df.memory_usage(deep=True)

# Use categorical for repeated strings
df["category_col"] = df["string_col"].astype("category")

# Process in chunks for large files
for chunk in pd.read_csv("large_file.csv", chunksize=1000):
    # Process chunk
    pass

# =============================================================================
# DEBUGGING & INSPECTION
# =============================================================================

# Check data types
df.dtypes

# Check for nulls
df.isnull().sum()

# Unique values
df["column"].nunique()
df["column"].unique()

# Value counts
df["column"].value_counts()

# Sample random rows
df.sample(5)

# Describe numerical columns
df.describe()